"""Registro local revisado de operaciones cripto, separado de saldos bancarios."""
from datetime import datetime,timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
from decimal import localcontext

from .book import _hash
from .intake import Inbox
from .ledger import _sum

_COMMON={'account','kind','occurred_at','status','verified'}
_FIELDS={
    'spot_buy':{'order_id','trade_id','base_asset','quote_asset','quantity','quote_amount','fee_amount','fee_asset'},
    'spot_sell':{'order_id','trade_id','base_asset','quote_asset','quantity','quote_amount','fee_amount','fee_asset'},
    'deposit':{'transaction_id','event_id','txid','network','asset','principal_amount','amount_sent','amount_received','amount_basis','fee_treatment','fee_amount','fee_asset','fee_payer','fee_account','fee_reference','transfer_reference'},
    'withdrawal':{'transaction_id','event_id','txid','network','asset','principal_amount','amount_sent','amount_received','amount_basis','fee_treatment','fee_amount','fee_asset','fee_payer','fee_account','fee_reference','transfer_reference'},
    'yield':{'transaction_id','asset','amount','fee_amount','fee_asset'},
    'derivative':{'order_id','trade_id','pair','contracts','contracts_unit','settlement_asset','realized_pnl','unrealized_pnl','funding','fee_amount','fee_asset'},
    'bot_summary':{'bot_id','profit_amount','asset'},
}
_EVM_NETWORKS=frozenset({
    'ethereum','ethereum mainnet','eth','erc20','polygon','polygon pos','polygon mainnet','matic',
    'arbitrum','arbitrum one','arbitrum one (arb)','optimism','optimism mainnet','op mainnet',
    'base','base mainnet','bsc','bnb smart chain','binance smart chain','bep20',
    'avalanche c-chain','avax c-chain','avalanche c chain','fantom','fantom opera','ftm',
    'gnosis','gnosis chain','xdai','celo','linea','scroll','zksync era','zksync era mainnet',
    'mantle','blast','opbnb','cronos','moonbeam','moonriver','harmony','aurora','metis',
    'polygon zkevm','kava evm','mode','taiko','sei evm','world chain','ink'
})


def _txid_key(network,txid):
    """Normaliza solo hashes EVM conocidos para compararlos; conserva la evidencia aparte."""
    if txid is None:return None
    if network in _EVM_NETWORKS:
        return txid[2:].casefold() if txid[:2].casefold()=='0x' else txid.casefold()
    return txid


def _text(value,label,limit=120):
    if not isinstance(value,str) or not value.strip() or len(value)>limit or any(ord(c)<32 for c in value):raise ValueError(label+' requerido o inválido.')
    return value.strip()


def _asset(value):
    value=_text(value,'Activo',20).upper()
    if not re.fullmatch(r'[A-Z][A-Z0-9._-]{0,19}',value):raise ValueError('Activo/unidad inválido.')
    return value


def _amount(value,*,signed=False,positive=False):
    if not isinstance(value,str) or not re.fullmatch(r'-?[0-9]+(?:\.[0-9]+)?' if signed else r'[0-9]+(?:\.[0-9]+)?',value):raise ValueError('Importe decimal explícito requerido; ausencia no es cero.')
    v=Decimal(value)
    if len(v.as_tuple().digits)>36 or v.as_tuple().exponent < -30 or (positive and v<=0):raise ValueError('Importe fuera de rango o precisión.')
    return _number(v)


def _decimal_difference(left,right):
    with localcontext() as ctx:
        ctx.prec=150
        return left-right


def _number(value):
    if not value:return '0'
    text=format(value,'f')
    return text.rstrip('0').rstrip('.') if '.' in text else text


def _canonical(platform,r):
    if not isinstance(r,dict) or r.get('kind') not in _FIELDS:raise ValueError('Selecciona un tipo cripto admitido.')
    kind=r['kind']
    if platform=='wallet' and kind not in ('deposit','withdrawal'):raise ValueError('Wallet solo admite depósitos/retiros acreditados por el usuario.')
    if set(r)!=_COMMON|_FIELDS[kind]:raise ValueError('Campos cripto incompletos o desconocidos.')
    if r['verified'] is not True:raise ValueError('Verifica los datos con la captura antes de preparar.')
    account=' '.join(_text(r['account'],'Cuenta o subcuenta').casefold().split())
    local=_text(r['occurred_at'],'Fecha/hora con zona',50)
    if re.search(r'\d{2}:\d{2}:\d{2}[.,]\d{7}',local):raise ValueError('Precisión temporal superior a microsegundos; no se trunca automáticamente.')
    try:when=datetime.fromisoformat(local.replace('Z','+00:00'))
    except ValueError as exc:raise ValueError('Fecha/hora ISO inválida.') from exc
    if when.tzinfo is None or when.utcoffset() is None:raise ValueError('La fecha requiere un desplazamiento horario explícito; no se supone la zona del usuario.')
    occurred=when.astimezone(timezone.utc).isoformat()
    expected='snapshot' if kind=='bot_summary' else 'paid' if kind=='yield' else 'completed' if kind in ('deposit','withdrawal') else 'executed'
    if r['status']!=expected:raise ValueError('Estado incompatible: se exige ejecución, pago o fotografía de resumen explícitos.')
    data=dict(platform=platform,account=account,kind=kind,occurred_at=occurred,status=expected)
    effects=[]
    def effect(asset,amount,component,account=None):
        value=dict(asset=asset,amount=_number(amount),component=component)
        if account is not None and account!=data['account']:value['account']=account
        effects.append(value)
    if kind.startswith('spot_'):
        for k in ('order_id','trade_id'):data[k]=_text(r[k],k)
        for k in ('base_asset','quote_asset'):data[k]=_asset(r[k])
        if data['base_asset']==data['quote_asset']:raise ValueError('Activos base y cotizado deben ser distintos.')
        for k in ('quantity','quote_amount'):data[k]=_amount(r[k],positive=True)
        buy=kind=='spot_buy';q=Decimal(data['quantity']);quote=Decimal(data['quote_amount'])
        effect(data['base_asset'],q if buy else q.copy_negate(),'base')
        effect(data['quote_asset'],quote.copy_negate() if buy else quote,'quote')
        identity=('spot',data['order_id'],data['trade_id'])
    elif kind in ('deposit','withdrawal'):
        data.update(transaction_id=_text(r['transaction_id'],'ID del evento'),event_id=_text(r['event_id'],'ID específico del evento'),
            txid=_text(r['txid'],'TXID',200) if r['txid'] is not None else None,
            network=' '.join(_text(r['network'],'Red',50).casefold().split()),asset=_asset(r['asset']),
            principal_amount=_amount(r['principal_amount'],positive=True),amount_sent=_amount(r['amount_sent'],positive=True) if r['amount_sent'] is not None else None,
            amount_received=_amount(r['amount_received'],positive=True) if r['amount_received'] is not None else None,amount_basis=r['amount_basis'],fee_treatment=r['fee_treatment'],
            fee_payer=r['fee_payer'],fee_account=' '.join(_text(r['fee_account'],'Cuenta de cargo',120).casefold().split()) if r['fee_account'] is not None else None,
            fee_reference=_text(r['fee_reference'],'Referencia del cargo',120) if r['fee_reference'] is not None else None,
            transfer_reference=_text(r['transfer_reference'],'Referencia interna',120) if r['transfer_reference'] is not None else None)
        if data['amount_basis'] not in ('net','gross'):raise ValueError('Indica si el principal acreditado/enviado es neto o bruto.')
        if data['amount_sent'] is not None and data['amount_received'] is None or data['amount_received'] is not None and data['amount_sent'] is None:
            raise ValueError('Importes enviado y recibido deben acreditarse ambos, o permanecer ambos desconocidos.')
        if data['fee_payer'] not in (None,'sender','recipient','platform','third_party','unknown'):
            raise ValueError('Identifica quién soporta la comisión: remitente, destinatario, plataforma, tercero o desconocido.')
        expected_principal=data['amount_sent'] if kind=='withdrawal' else data['amount_received']
        if expected_principal is not None and Decimal(data['principal_amount'])!=Decimal(expected_principal):raise ValueError('Principal reportado no coincide con importe enviado/recibido acreditado.')
        if data['fee_treatment'] not in ('separate','included','unknown'):raise ValueError('Indica si la comisión es un cargo separado, está incluida en el principal o es desconocida.')
        if data['txid'] is not None:
            if data['network'] in _EVM_NETWORKS:
                if not re.fullmatch(r'(?:0x)?[A-Fa-f0-9]{64}',data['txid']):raise ValueError('En redes EVM el TXID debe ser un hash de 32 bytes hexadecimal, con o sin prefijo 0x.')
            elif not re.fullmatch(r'[A-Fa-f0-9]{16,200}',data['txid']):
                raise ValueError('TXID debe conservarse como hash hexadecimal; el formato 0x solo se admite en redes EVM.')
        if platform=='wallet' and data['txid'] is None and not data['transfer_reference']:raise ValueError('Wallet requiere TXID o referencia interna acreditada; selección manual obligatoria.')
        amount=Decimal(data['principal_amount']);effect(data['asset'],amount if kind=='deposit' else amount.copy_negate(),'transfer_principal')
        identity=(kind,data['network'],data['transaction_id'],data['event_id'])
    elif kind=='yield':
        data.update(transaction_id=_text(r['transaction_id'],'ID de pago'),asset=_asset(r['asset']),amount=_amount(r['amount'],positive=True))
        effect(data['asset'],Decimal(data['amount']),'yield');identity=('yield',data['transaction_id'])
    elif kind=='derivative':
        for k in ('order_id','trade_id','pair'):data[k]=_text(r[k],k)
        data.update(contracts=_amount(r['contracts'],positive=True),contracts_unit=_asset(r['contracts_unit']))
        data['settlement_asset']=_asset(r['settlement_asset']) if r['settlement_asset'] is not None else None
        for k in ('realized_pnl','unrealized_pnl','funding'):
            data[k]=_amount(r[k],signed=True) if r[k] is not None else None
            if data[k] is not None and data['settlement_asset'] is None:raise ValueError('PnL/funding requieren activo de liquidación explícito.')
        identity=('derivative',data['order_id'],data['trade_id'])
    else:
        data['bot_id']=_text(r['bot_id'],'ID del bot');data['asset']=_asset(r['asset']) if r['asset'] is not None else None
        data['profit_amount']=_amount(r['profit_amount'],signed=True) if r['profit_amount'] is not None else None
        if data['profit_amount'] is not None and data['asset'] is None:raise ValueError('Beneficio de bot requiere unidad explícita.')
        identity=('bot_summary',data['bot_id'],occurred)
    if kind!='bot_summary':
        data['fee_amount']=_amount(r['fee_amount']) if r['fee_amount'] is not None else None
        data['fee_asset']=_asset(r['fee_asset']) if r['fee_asset'] is not None else None
        if (data['fee_amount'] is None)!=(data['fee_asset'] is None):raise ValueError('Comisión y su activo deben acreditarse juntos, o quedar ambos desconocidos.')
        if kind in ('deposit','withdrawal') and (data['fee_treatment']=='unknown' or (data['fee_treatment']=='included' and (data['fee_amount'] is None or Decimal(data['fee_amount'])!=0))):
            explained=(data['amount_sent'] is not None and data['amount_received'] is not None and data['fee_asset']==data['asset']
                and data['fee_payer'] in ('sender','recipient','platform')
                and _decimal_difference(Decimal(data['amount_sent']),Decimal(data['amount_received']))==Decimal(data['fee_amount']))
            if not explained or data['fee_treatment']!='included' or data['fee_payer']!='sender':raise ValueError('El tratamiento desconocido o incluido no se infiere; la comisión debe explicar exactamente los importes enviados/recibidos con activo y pagador acreditados; deja pendiente.')
        positive_fee=data['fee_amount'] is not None and Decimal(data['fee_amount'])>0
        cross_asset_transfer_fee=kind in ('deposit','withdrawal') and positive_fee and data['fee_asset']!=data['asset']
        if positive_fee and kind in ('deposit','withdrawal') and data['fee_payer'] not in ('sender','recipient','platform','third_party'):
            raise ValueError('Comisión positiva requiere identificar quién la soporta.')
        if positive_fee and kind in ('deposit','withdrawal') and data['fee_payer']=='third_party' and not cross_asset_transfer_fee:
            raise ValueError('Una comisión de tercero solo se conserva para activo distinto con referencia explícita; deja pendiente.')
        if kind in ('deposit','withdrawal') and (data.get('fee_account') is not None or data.get('fee_reference') is not None) and not cross_asset_transfer_fee:
            raise ValueError('La cuenta y referencia de cargo solo aplican a una comisión separada en otro activo; tratamiento incluido o desconocido queda pendiente.')
        external_cross_asset_fee=False
        if cross_asset_transfer_fee:
            expected_payers=('sender',) if kind=='withdrawal' else ('recipient',)
            if data['fee_treatment']!='separate':raise ValueError('Una comisión en otro activo no puede explicar ni descontarse del principal transferido.')
            if data['amount_sent'] is not None and data['amount_received'] is not None and Decimal(data['amount_sent'])!=Decimal(data['amount_received']):raise ValueError('Una comisión en otro activo no explica diferencias entre importes enviados/recibidos; deja pendiente el principal.')
            external_cross_asset_fee=data['fee_payer'] in ('platform','third_party')
            if external_cross_asset_fee:
                if data['fee_account'] is not None:raise ValueError('Una comisión pagada por plataforma o tercero no admite cuenta de cargo propia.')
                if not data['fee_reference']:raise ValueError('Una comisión pagada por plataforma o tercero requiere referencia explícita para conservar su evidencia.')
            else:
                if data['fee_payer'] not in expected_payers:raise ValueError('El pagador declarado no corresponde a la pata; deja la comisión pendiente.')
                if not data['fee_account'] or not data['fee_reference']:raise ValueError('Una comisión en otro activo requiere cuenta propia de cargo y referencia explícitas.')
        if positive_fee and kind!='derivative' and not (kind in ('deposit','withdrawal') and data['fee_treatment']=='included'):
            fee_on_account=(kind not in ('deposit','withdrawal') or (kind=='withdrawal' and data['fee_payer']=='sender') or (kind=='deposit' and data['fee_payer']=='recipient') or (cross_asset_transfer_fee and not external_cross_asset_fee))
            if fee_on_account:effect(data['fee_asset'],Decimal(data['fee_amount']).copy_negate(),'fee',data.get('fee_account'))
    identifier=_hash([platform,account,*identity])
    return identifier,data,effects


class CryptoBook:
    def __init__(self,inbox_path):
        self.path=Path(inbox_path);self.path.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(self.path.with_name(self.path.name+'.crypto.sqlite3'),isolation_level=None,timeout=5)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS crypto_operations(id TEXT PRIMARY KEY,canonical_json TEXT NOT NULL,effects_json TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS crypto_transfers(id TEXT PRIMARY KEY,outgoing_id TEXT NOT NULL UNIQUE REFERENCES crypto_operations(id),incoming_id TEXT NOT NULL UNIQUE REFERENCES crypto_operations(id),plan_json TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS crypto_transfer_groups(id TEXT PRIMARY KEY,plan_json TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS crypto_transfer_group_legs(group_id TEXT NOT NULL REFERENCES crypto_transfer_groups(id),operation_id TEXT NOT NULL UNIQUE REFERENCES crypto_operations(id),role TEXT NOT NULL CHECK(role IN ('withdrawal','deposit')),position INTEGER NOT NULL,PRIMARY KEY(group_id,role,position));
            CREATE TABLE IF NOT EXISTS crypto_evidence(document_id TEXT PRIMARY KEY,operation_id TEXT NOT NULL REFERENCES crypto_operations(id),source_revision INTEGER NOT NULL,review_json TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        ''')
    def close(self):self.db.close()
    def __enter__(self):return self
    def __exit__(self,*args):self.close()
    def _state(self):return _hash(dict(transfers=self.db.execute('SELECT * FROM crypto_transfers ORDER BY id').fetchall(),transfer_groups=self.db.execute('SELECT * FROM crypto_transfer_groups ORDER BY id').fetchall(),transfer_group_legs=self.db.execute('SELECT * FROM crypto_transfer_group_legs ORDER BY group_id,role,position').fetchall(),operations=self.db.execute('SELECT * FROM crypto_operations ORDER BY id').fetchall(),evidence=self.db.execute('SELECT * FROM crypto_evidence ORDER BY document_id').fetchall()))
    def _existing(self,identifier):
        row=self.db.execute('SELECT operation_id,source_revision FROM crypto_evidence WHERE document_id=?',(identifier,)).fetchone()
        return dict(status='confirmed',can_confirm=False,document_id=identifier,operation_id=row[0],revision=row[1],duplicate=True,issues=[]) if row else None
    def _plan(self,doc,review):
        p=dict(document_id=doc['id'],revision=doc['revision'],status='blocked',can_confirm=False,issues=[],candidates=[],review=review,
            warnings=['La captura no acredita saldo ni historia completa. Revisión obligatoria; una orden no equivale a una ejecución.',
                'Spot y pagos documentados generan variaciones por activo, no saldo actual, ganancia realizada, conversión MXN ni ISR anual.',
                'Futuros y resúmenes de bot se conservan como observaciones: sus PnL/funding no se suman al efectivo ni al resultado spot. Comisión ausente permanece desconocida.'])
        result=doc['result'];platform=result.get('institution');view=result['views'].get('investments',{})
        if platform not in ('bingx','pionex','wallet') or result.get('format')!='image' or view.get('status')!='extracted' or view.get('mode')!='ocr':
            p['issues'].append('Se requiere captura BingX/Pionex o wallet identificada, con lectura OCR disponible.');return p
        p['platform']=platform;p['candidates']=view.get('data',{}).get('fields',[]);p['ocr_issues']=view.get('issues',[])
        if platform=='wallet' and result.get('source_confirmation')!='user_wallet_review':p['issues'].append('La captura wallet no fue identificada expresamente por el usuario.');return p
        if review is None:p['issues'].append('Completa y acredita los datos de la operación.');return p
        try:identifier,data,effects=_canonical(platform,review)
        except (ValueError,TypeError,OverflowError) as error:p['issues'].append(str(error));return p
        p.update(operation_id=identifier,operation=data,effects=effects)
        fee_reference=data.get('fee_reference')
        if fee_reference and data.get('fee_amount') is not None and Decimal(data['fee_amount'])>0:
            for other_id,canonical_json in self.db.execute('SELECT id,canonical_json FROM crypto_operations WHERE id<>?',(identifier,)):
                other=json.loads(canonical_json)
                if str(other.get('fee_reference') or '').casefold()==fee_reference.casefold():
                    p['issues'].append('La referencia de comisión ya está asociada a otra operación; no se duplica el cargo.')
                    return p
        prior=self.db.execute('SELECT canonical_json FROM crypto_operations WHERE id=?',(identifier,)).fetchone()
        if prior:
            prior_data=json.loads(prior[0])
            comparable_data=dict(data)
            if data['kind'] in ('deposit','withdrawal'):
                for field in ('fee_account','fee_reference'):
                    prior_data.setdefault(field,None)
                    comparable_data.setdefault(field,None)
            if prior_data!=comparable_data:p['issues'].append('La misma identidad de ejecución/pago ya tiene datos distintos; no se sobrescribe ni se duplica.');return p
        p.update(duplicate_operation=bool(prior),state_hash=self._state(),status='ready',can_confirm=True)
        p['plan_hash']=_hash(p);return p
    def preview(self,identifier,*,review=None,revision=None):
        with Inbox(self.path) as inbox:
            doc=inbox.get(identifier)
            if revision is not None and (type(revision) is not int or revision!=doc['revision']):raise ValueError('Versión documental desactualizada.')
            return self._existing(identifier) or self._plan(doc,review)
    def confirm(self,identifier,*,revision,review,plan_hash):
        with Inbox(self.path) as inbox:
            inbox.db.execute('BEGIN IMMEDIATE');self.db.execute('BEGIN IMMEDIATE')
            try:
                existing=self._existing(identifier)
                if existing:return existing
                doc=inbox.get(identifier)
                if type(revision) is not int or revision!=doc['revision']:raise ValueError('Versión documental desactualizada.')
                p=self._plan(doc,review)
                if not p['can_confirm'] or p['plan_hash']!=plan_hash:raise ValueError('El plan cambió o contiene pendientes; no se registró nada.')
                if not p['duplicate_operation']:self.db.execute('INSERT INTO crypto_operations VALUES(?,?,?)',(p['operation_id'],json.dumps(p['operation'],sort_keys=True),json.dumps(p['effects'])))
                self._save_evidence(identifier,p['operation_id'],revision,review)
                self.db.commit();return p|dict(status='confirmed',can_confirm=False,duplicate=False)
            finally:
                if self.db.in_transaction:self.db.rollback()
                inbox.db.rollback()
    def _save_evidence(self,identifier,operation,revision,review):
        self.db.execute('INSERT INTO crypto_evidence(document_id,operation_id,source_revision,review_json) VALUES(?,?,?,?)',(identifier,operation,revision,json.dumps(review,ensure_ascii=False)))
    def _save_transfer(self,transfer_id,outgoing_id,incoming_id,plan,outgoing_date,incoming_date):
        record=dict(plan=plan,outgoing_date=outgoing_date,incoming_date=incoming_date)
        self.db.execute('INSERT INTO crypto_transfers VALUES(?,?,?,?)',(transfer_id,outgoing_id,incoming_id,json.dumps(record,sort_keys=True)))
    def _save_transfer_group(self,group_id,plan):
        self.db.execute('INSERT INTO crypto_transfer_groups(id,plan_json) VALUES(?,?)',(group_id,json.dumps(plan,sort_keys=True)))
        for role,ids in (('withdrawal',plan['outgoing_ids']),('deposit',plan['incoming_ids'])):
            self.db.executemany('INSERT INTO crypto_transfer_group_legs(group_id,operation_id,role,position) VALUES(?,?,?,?)',((group_id,ident,role,index) for index,ident in enumerate(ids)))
    def _transfer_linked(self,identifier):
        return bool(self.db.execute('SELECT 1 FROM crypto_transfers WHERE outgoing_id=? OR incoming_id=? UNION ALL SELECT 1 FROM crypto_transfer_group_legs WHERE operation_id=? LIMIT 1',(identifier,identifier,identifier)).fetchone())
    def _transfer_candidates(self):
        ops=[(i,d) for i,c in self.db.execute('SELECT id,canonical_json FROM crypto_operations') for d in [json.loads(c)] if d.get('kind') in ('deposit','withdrawal')]
        outgoing=[(i,d) for i,d in ops if d['kind']=='withdrawal' and not self._transfer_linked(i)]
        incoming=[(i,d) for i,d in ops if d['kind']=='deposit' and not self._transfer_linked(i)]
        candidates=[]
        for oid,o in outgoing:
            for iid,i in incoming:
                if (o['platform'],o['account'])==(i['platform'],i['account']):continue
                if (o['asset'],o['network'])==(i['asset'],i['network']) and self._explained_group_fee([o],[i]) is not None and (o['amount_basis']==i['amount_basis'] or (o.get('amount_sent') is not None and self._explained_group_fee([o],[i]) not in (None,Decimal(0)))) and o['txid'] is not None and i['txid'] is not None and _txid_key(o['network'],o['txid'])==_txid_key(i['network'],i['txid']):
                    candidates.append(dict(outgoing_id=oid,incoming_id=iid,asset=o['asset'],network=o['network'],principal=o['principal_amount'],amount_basis=o['amount_basis'],txid=o['txid'],outgoing_account=o['platform']+':'+o['account'],incoming_account=i['platform']+':'+i['account']))
        return candidates
    @staticmethod
    def _exact_sum(values):
        values=list(values)
        with localcontext() as ctx:
            ctx.prec=max(100,len(values)*70+10)
            return sum(values,Decimal(0))

    @staticmethod
    def _leg_amount(data,role):
        key='amount_sent' if role=='withdrawal' else 'amount_received'
        return Decimal(data[key]) if data.get(key) is not None else Decimal(data['principal_amount'])

    @staticmethod
    def _explained_group_fee(out_rows,in_rows):
        with localcontext() as ctx:
            ctx.prec=max(100,(len(out_rows)+len(in_rows))*70+10)
            outgoing=sum((CryptoBook._leg_amount(d,'withdrawal') for d in out_rows),Decimal(0))
            incoming=sum((CryptoBook._leg_amount(d,'deposit') for d in in_rows),Decimal(0))
        if outgoing==incoming:return Decimal(0)
        if not all(d.get('amount_sent') is not None and d.get('amount_received') is not None for d in out_rows+in_rows):return None
        with localcontext() as ctx:
            ctx.prec=150
            delta=outgoing-incoming
        if delta<=0:return None
        fees=[Decimal(d['fee_amount']) for d in out_rows if d.get('fee_treatment')=='included' and d.get('fee_payer')=='sender' and d.get('fee_amount') is not None and d.get('fee_asset')==d.get('asset')]
        return delta if CryptoBook._exact_sum(fees)==delta else None

    def transfer_suggestions(self):
        candidates=self._transfer_candidates()
        outgoing_counts={}
        incoming_counts={}
        for candidate in candidates:
            outgoing_counts[candidate['outgoing_id']]=outgoing_counts.get(candidate['outgoing_id'],0)+1
            incoming_counts[candidate['incoming_id']]=incoming_counts.get(candidate['incoming_id'],0)+1
        return [candidate for candidate in candidates if outgoing_counts[candidate['outgoing_id']]==1 and incoming_counts[candidate['incoming_id']]==1]
    def pending_transfer_details(self):
        operations=[(i,d) for i,c in self.db.execute('SELECT id,canonical_json FROM crypto_operations') for d in [json.loads(c)] if d.get('kind') in ('deposit','withdrawal')]
        linked={ident for row in self.db.execute('SELECT outgoing_id,incoming_id FROM crypto_transfers') for ident in row}
        linked.update(row[0] for row in self.db.execute('SELECT operation_id FROM crypto_transfer_group_legs'))
        candidates=self._transfer_candidates();degrees={}
        for candidate in candidates:
            for ident in (candidate['outgoing_id'],candidate['incoming_id']):degrees[ident]=degrees.get(ident,0)+1
        ambiguous={ident for candidate in candidates if degrees[candidate['outgoing_id']]>1 or degrees[candidate['incoming_id']]>1 for ident in (candidate['outgoing_id'],candidate['incoming_id'])}
        details=[]
        for identifier,data in operations:
            if identifier in linked:continue
            if data['txid'] is None:
                reason='Sin TXID: falta una referencia interna compartida o evidencia explícita seleccionada para conciliar.'
            elif identifier in ambiguous:
                reason='Varios candidatos comparten TXID/principal; falta evidencia para distinguir las patas. No se enlaza automáticamente.'
            else:
                reason='No hay contraparte con TXID, activo, red, principal y base bruto/neto exactos; requiere evidencia adicional.'
            details.append(dict(operation_id=identifier,platform=data['platform'],account=data['account'],kind=data['kind'],event_id=data.get('event_id'),reason=reason))
        return details
    def transfer_plan(self,outgoing_id,incoming_id,*,ownership_confirmed=False):
        issues=[];rows=[]
        for ident,kind in ((outgoing_id,'withdrawal'),(incoming_id,'deposit')):
            row=self.db.execute('SELECT canonical_json,effects_json FROM crypto_operations WHERE id=?',(ident,)).fetchone()
            if not row:issues.append('Falta una operación confirmada.');continue
            d=json.loads(row[0]);rows.append((ident,d,json.loads(row[1])))
            if d['kind']!=kind:issues.append('Dirección de patas incompatible.')
            if self._transfer_linked(ident):issues.append('Una pata ya fue conciliada y no se puede reutilizar.')
        if len(rows)==2:
            a,b=rows[0][1],rows[1][1]
            if (a['platform'],a['account'])==(b['platform'],b['account']):issues.append('El origen y destino deben ser cuentas distintas.')
            for k in ('asset','network'):
                if a[k]!=b[k]:issues.append('No coincide '+k+'; no se infiere red, puente, comisión ni conversión.')
            if a.get('amount_sent') is None and a['principal_amount']!=b['principal_amount']:issues.append('No coincide principal exacto; la diferencia requiere envío/recepción y fee evidenciados.')
            if a['amount_basis']!=b['amount_basis'] and (a.get('amount_sent') is None or self._explained_group_fee([a],[b]) in (None,Decimal(0))):issues.append('La diferencia bruto/neto no está explicada exactamente por una comisión evidenciada.')
            if a['amount_basis']==b['amount_basis'] and a['principal_amount']!=b['principal_amount'] and (a.get('amount_sent') is None or self._explained_group_fee([a],[b]) in (None,Decimal(0))):issues.append('No coincide principal exacto y la diferencia no está explicada por una comisión evidenciada.')
            if a['txid'] is not None or b['txid'] is not None:
                if a['txid'] is None or b['txid'] is None or _txid_key(a['network'],a['txid'])!=_txid_key(b['network'],b['txid']):issues.append('No coincide txid; falta una referencia/evidencia interna compartida.')
            elif not a.get('transfer_reference') or a.get('transfer_reference')!=b.get('transfer_reference'):
                issues.append('Sin TXID: se requiere la misma referencia interna explícita en ambas patas.')
            matches=self._transfer_candidates()
            selected=next((candidate for candidate in matches if candidate['outgoing_id']==outgoing_id and candidate['incoming_id']==incoming_id),None)
            if selected and (sum(candidate['outgoing_id']==outgoing_id for candidate in matches)!=1 or sum(candidate['incoming_id']==incoming_id for candidate in matches)!=1):
                issues.append('Coincidencia ambigua: hay varias patas compatibles con el mismo TXID/principal; requiere evidencia adicional.')
        if ownership_confirmed is not True:issues.append('Acredita expresamente que controlas ambas cuentas.')
        reconciled_fee=self._explained_group_fee([a],[b]) if len(rows)==2 else None
        plan=dict(outgoing_id=outgoing_id,incoming_id=incoming_id,ownership_confirmed=ownership_confirmed,reconciled_fee=_number(reconciled_fee) if reconciled_fee is not None else None,issues=issues,can_confirm=not issues,state_hash=self._state())
        if plan['can_confirm']:plan['plan_hash']=_hash(plan)
        return plan
    def confirm_transfer(self,outgoing_id,incoming_id,*,ownership_confirmed,plan_hash):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            prior=self.db.execute('SELECT id FROM crypto_transfers WHERE outgoing_id=? AND incoming_id=?',(outgoing_id,incoming_id)).fetchone()
            if prior:return dict(status='confirmed',transfer_id=prior[0],duplicate=True)
            p=self.transfer_plan(outgoing_id,incoming_id,ownership_confirmed=ownership_confirmed)
            if not p['can_confirm'] or p['plan_hash']!=plan_hash:raise ValueError('El plan de traspaso cripto cambió o tiene pendientes.')
            outgoing=json.loads(self.db.execute('SELECT canonical_json FROM crypto_operations WHERE id=?',(outgoing_id,)).fetchone()[0])
            incoming=json.loads(self.db.execute('SELECT canonical_json FROM crypto_operations WHERE id=?',(incoming_id,)).fetchone()[0])
            transfer_id=_hash(['crypto-transfer',outgoing_id,incoming_id]);self._save_transfer(transfer_id,outgoing_id,incoming_id,p,outgoing['occurred_at'],incoming['occurred_at'])
            self.db.commit();return dict(status='confirmed',transfer_id=transfer_id)
        finally:
            if self.db.in_transaction:self.db.rollback()
    def transfer_group_plan(self,outgoing_ids,incoming_ids,*,ownership_confirmed=False):
        issues=[]
        def selection(ids,label):
            if not isinstance(ids,list):issues.append('Selecciona explícitamente las patas de '+label+'.');return []
            clean=[]
            for ident in ids:
                if not isinstance(ident,str) or not ident.strip():issues.append('La selección contiene un identificador inválido.');continue
                clean.append(ident)
            if len(clean)!=len(set(clean)):issues.append('Una misma pata aparece repetida en la selección.')
            return sorted(set(clean))
        out_ids=selection(outgoing_ids,'retiro');in_ids=selection(incoming_ids,'depósito')
        if set(out_ids)&set(in_ids):issues.append('Una operación no puede ser retiro y depósito en la misma selección.')
        if not ((len(out_ids)==1 and len(in_ids)>=2) or (len(in_ids)==1 and len(out_ids)>=2)):
            issues.append('Selecciona exactamente una pata en un lado y dos o más patas en el otro.')
        if ownership_confirmed is not True:issues.append('Confirma expresamente que controlas todas las cuentas seleccionadas.')
        rows=[]
        for ids,expected in ((out_ids,'withdrawal'),(in_ids,'deposit')):
            for ident in ids:
                row=self.db.execute('SELECT canonical_json,effects_json FROM crypto_operations WHERE id=?',(ident,)).fetchone()
                if not row:issues.append('Una pata seleccionada no existe o no está confirmada.');continue
                data=json.loads(row[0]);effects=json.loads(row[1]);rows.append((ident,expected,data,effects))
                if data['kind']!=expected:issues.append('Tipo de pata incompatible con la dirección seleccionada.')
                if self._transfer_linked(ident):issues.append('Una pata seleccionada ya fue conciliada y no se puede reutilizar.')
                if data.get('txid') is None and not data.get('transfer_reference'):issues.append('Sin TXID: la pata requiere referencia interna explícita acreditada en ambas partes.')
        if rows:
            if any(row[2].get('txid') is None for row in rows):
                refs={row[2].get('transfer_reference') for row in rows}
                if None in refs or len(refs)!=1:issues.append('Sin TXID: todas las patas requieren la misma referencia interna explícita y selección manual.')
            assets={row[2]['asset'] for row in rows};networks={row[2]['network'] for row in rows};bases={row[2]['amount_basis'] for row in rows}
            if len(assets)!=1:issues.append('Las patas deben usar el mismo activo; no se convierte automáticamente.')
            if len(networks)!=1:issues.append('Las patas deben usar la misma red; puentes y cambios de red siguen pendientes.')
            if len(bases)!=1 and (any(r[2].get('amount_sent') is None for r in rows) or self._explained_group_fee([r[2] for r in rows if r[1]=='withdrawal'],[r[2] for r in rows if r[1]=='deposit']) in (None,Decimal(0))):
                issues.append('Las patas deben declarar la misma base neto/bruto; diferencias requieren fee acreditada.')
            out_accounts={(row[2]['platform'],row[2]['account']) for row in rows if row[1]=='withdrawal'}
            in_accounts={(row[2]['platform'],row[2]['account']) for row in rows if row[1]=='deposit'}
            if out_accounts & in_accounts:issues.append('La cuenta origen y destino deben ser distintas.')
            try:
                outgoing_total=self._exact_sum(self._leg_amount(row[2],'withdrawal') for row in rows if row[1]=='withdrawal')
                incoming_total=self._exact_sum(self._leg_amount(row[2],'deposit') for row in rows if row[1]=='deposit')
            except (KeyError,TypeError,ValueError):
                outgoing_total=incoming_total=None;issues.append('No se pudo calcular el total exacto de las patas.')
            if outgoing_total is not None and incoming_total is not None and outgoing_total!=incoming_total:
                explained=self._explained_group_fee([r[2] for r in rows if r[1]=='withdrawal'],[r[2] for r in rows if r[1]=='deposit'])
                if explained is None:issues.append('La diferencia entre enviado y recibido no coincide exactamente con fees evidenciadas; permanece pendiente.')
        else:outgoing_total=incoming_total=None
        reconciled_fee=self._explained_group_fee([r[2] for r in rows if r[1]=='withdrawal'],[r[2] for r in rows if r[1]=='deposit']) if rows else None
        plan=dict(outgoing_ids=out_ids,incoming_ids=in_ids,ownership_confirmed=ownership_confirmed,reconciled_fee=_number(reconciled_fee) if reconciled_fee is not None else None,
            outgoing_total=_number(outgoing_total) if outgoing_total is not None else None,
            incoming_total=_number(incoming_total) if incoming_total is not None else None,
            asset=next(iter({row[2]['asset'] for row in rows}),None),network=next(iter({row[2]['network'] for row in rows}),None),
            amount_basis=next(iter({row[2]['amount_basis'] for row in rows}),None),issues=issues,can_confirm=not issues,state_hash=self._state())
        if plan['can_confirm']:plan['plan_hash']=_hash(plan)
        return plan
    def confirm_transfer_group(self,outgoing_ids,incoming_ids,*,ownership_confirmed,plan_hash):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            valid=(isinstance(outgoing_ids,list) and isinstance(incoming_ids,list)
                and all(isinstance(ident,str) and ident.strip() for ident in outgoing_ids+incoming_ids)
                and len(outgoing_ids)==len(set(outgoing_ids)) and len(incoming_ids)==len(set(incoming_ids)))
            if valid:
                group_id=_hash(['crypto-transfer-group',sorted(outgoing_ids),sorted(incoming_ids)])
                prior=self.db.execute('SELECT id FROM crypto_transfer_groups WHERE id=?',(group_id,)).fetchone()
                if prior:return dict(status='confirmed',transfer_group_id=prior[0],duplicate=True)
            plan=self.transfer_group_plan(outgoing_ids,incoming_ids,ownership_confirmed=ownership_confirmed)
            if not plan['can_confirm'] or plan['plan_hash']!=plan_hash:raise ValueError('El plan de traspaso por tramos cambió o contiene pendientes.')
            group_id=_hash(['crypto-transfer-group',plan['outgoing_ids'],plan['incoming_ids']])
            self._save_transfer_group(group_id,plan)
            self.db.commit();return dict(status='confirmed',transfer_group_id=group_id,duplicate=False)
        finally:
            if self.db.in_transaction:self.db.rollback()
    def summary(self):
        self.db.execute('BEGIN')
        try:
            operations=[];groups={}
            for identifier,canonical,effects in self.db.execute('SELECT * FROM crypto_operations'):
                data=json.loads(canonical);effects=json.loads(effects)
                sources=[dict(document_id=doc,revision=rev) for doc,rev in self.db.execute('SELECT document_id,source_revision FROM crypto_evidence WHERE operation_id=? ORDER BY document_id',(identifier,))]
                operations.append(data|dict(id=identifier,effects=effects,sources=sources))
                for e in effects:
                    key=(data['platform'],e.get('account',data['account']),e['asset']);groups.setdefault(key,[]).append(Decimal(e['amount']))
            operation_by_id={o['id']:o for o in operations};links=[]
            for tid,out_id,in_id,plan_json in self.db.execute('SELECT * FROM crypto_transfers'):
                outgoing=operation_by_id.get(out_id);incoming=operation_by_id.get(in_id)
                if outgoing and incoming:links.append(dict(transfer_id=tid,outgoing=outgoing|dict(transfer_role='outgoing'),incoming=incoming|dict(transfer_role='incoming'),plan=json.loads(plan_json)))
            transfer_groups=[]
            for group_id,plan_json in self.db.execute('SELECT id,plan_json FROM crypto_transfer_groups ORDER BY created_at,id'):
                plan=json.loads(plan_json);legs={'withdrawal':[],'deposit':[]}
                for operation_id,role in self.db.execute('SELECT operation_id,role FROM crypto_transfer_group_legs WHERE group_id=? ORDER BY role,position',(group_id,)):
                    if operation_id in operation_by_id:legs[role].append(operation_by_id[operation_id])
                transfer_groups.append(dict(transfer_group_id=group_id,outgoing=legs['withdrawal'],incoming=legs['deposit'],plan=plan))
            operations.sort(key=lambda o:(o['occurred_at'],o['id']))
            deltas=[dict(platform=p,account=a,asset=asset,recorded_change=_number(_sum(values))) for (p,a,asset),values in sorted(groups.items())]
            linked_ids={op['id'] for link in links for op in (link['outgoing'],link['incoming'])}
            linked_ids.update(op['id'] for group in transfer_groups for op in group['outgoing']+group['incoming'])
            external={}
            for op in operations:
                for e in op['effects']:
                    if op['id'] in linked_ids and e['component']=='transfer_principal':continue
                    key=(op['platform'],e.get('account',op['account']),e['asset']);external.setdefault(key,[]).append(Decimal(e['amount']))
            for link in links:
                fee=Decimal(link['plan']['plan'].get('reconciled_fee') or '0')
                if fee:
                    sender=link['outgoing']
                    external.setdefault((sender['platform'],sender['account'],sender['asset']),[]).append(fee.copy_negate())
            for group in transfer_groups:
                fee=Decimal(group['plan'].get('reconciled_fee') or '0')
                if fee:
                    sender=next((op for op in group['outgoing'] if op.get('fee_payer')=='sender' and op.get('fee_treatment')=='included'),group['outgoing'][0])
                    external.setdefault((sender['platform'],sender['account'],sender['asset']),[]).append(fee.copy_negate())
            external_deltas=[dict(platform=p,account=a,asset=asset,recorded_change=_number(_sum(values))) for (p,a,asset),values in sorted(external.items())]
            return dict(operations=operations,asset_changes=deltas,external_asset_changes=external_deltas,transfers=links,transfer_groups=transfer_groups,pending_transfer_operations=sum(1 for o in operations if o['kind'] in ('deposit','withdrawal') and o['id'] not in linked_ids),pending_transfer_details=self.pending_transfer_details(),transfer_suggestions=self.transfer_suggestions(),documents=self.db.execute('SELECT COUNT(*) FROM crypto_evidence').fetchone()[0],
                unknown_fee_operations=sum(o['kind']!='bot_summary' and o['fee_amount'] is None for o in operations),
                note='Variaciones de operaciones registradas, no saldos. Historial y aperturas no acreditados; comisiones desconocidas hacen parcial el neto. Activos/plataformas/cuentas permanecen separados. Futuros y bots son observaciones sin efecto patrimonial automático.')
        finally:self.db.rollback()
