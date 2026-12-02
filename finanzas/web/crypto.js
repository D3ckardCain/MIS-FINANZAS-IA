'use strict';
Object.assign(labels,{operation:'Datos acreditados',effects:'Variaciones por activo',
  spot_buy:'Spot · compra',spot_sell:'Spot · venta',deposit:'Depósito',withdrawal:'Retiro',yield:'Rendimiento pagado',derivative:'Derivado · observación',bot_summary:'Bot · resumen observado',
  base_asset:'Activo base',quote_asset:'Activo cotizado',quote_amount:'Importe ejecutado sin comisión',fee_amount:'Comisión',fee_asset:'Activo de comisión',
  occurred_at:'Fecha y hora UTC acreditadas',order_id:'Orden',trade_id:'Ejecución',transaction_id:'Identificador de pago',bot_id:'Identificador del bot',
  contracts_unit:'Unidad de contratos',settlement_asset:'Activo de liquidación',realized_pnl:'PnL realizado observado',unrealized_pnl:'PnL no realizado observado',
  funding:'Funding observado',profit_amount:'Beneficio publicado del bot',asset:'Activo',recorded_change:'Variación registrada · no saldo',
  executed:'Ejecución acreditada',paid:'Pago acreditado',snapshot:'Resumen observado',completed:'Movimiento completado',component:'Componente',base:'Activo base',quote:'Contrapartida cotizada',fee:'Comisión',
  event_id:'ID de evento/fila',txid:'TXID',network:'Red',principal_amount:'Principal enviado o recibido',amount_basis:'Base reportada por la plataforma',fee_treatment:'Tratamiento de comisión',
});
const cryptoFields={
  spot_buy:['order_id','trade_id','base_asset','quote_asset','quantity','quote_amount','fee_amount','fee_asset'],
  spot_sell:['order_id','trade_id','base_asset','quote_asset','quantity','quote_amount','fee_amount','fee_asset'],
  deposit:['transaction_id','event_id','txid','network','asset','principal_amount','amount_basis','fee_treatment','fee_amount','fee_asset'],
  withdrawal:['transaction_id','event_id','txid','network','asset','principal_amount','amount_basis','fee_treatment','fee_amount','fee_asset'],
  yield:['transaction_id','asset','amount','fee_amount','fee_asset'],
  derivative:['order_id','trade_id','pair','contracts','contracts_unit','settlement_asset','realized_pnl','unrealized_pnl','funding','fee_amount','fee_asset'],
  bot_summary:['bot_id','profit_amount','asset'],
};
const cryptoOptional=new Set(['fee_amount','fee_asset','txid','settlement_asset','realized_pnl','unrealized_pnl','funding','profit_amount']);
const cryptoNumbers=new Set(['quantity','quote_amount','amount','principal_amount','fee_amount','contracts','realized_pnl','unrealized_pnl','funding','profit_amount']);
async function showCryptoReview(){
  const panel=$('crypto-review');panel.hidden=false;panel.replaceChildren();const doc=current;
  const initial=await api('/api/documents/'+doc.id+'/crypto-plan');
  panel.append(el('h2','Registro revisado de operación cripto'));
  const source=el('details',undefined,'data-section');source.append(el('summary','Ver captura original'));const image=el('img');image.className='crypto-source';image.alt='Captura original para contrastar la operación';image.src='/api/documents/'+doc.id+'/image';image.onerror=()=>{image.hidden=true;source.append(el('p','Este navegador no representa el formato de la imagen. Descarga el original para revisarlo.'));};source.append(image);panel.append(source);
  if(initial.status==='confirmed'){
    panel.append(el('p','Esta captura ya tiene un registro confirmado. Su evidencia se conserva sin duplicar la operación.'));
    const open=el('button','Ver registro cripto');open.onclick=()=>run(openCryptoBook);panel.append(open);return;
  }
  for(const warning of initial.warnings||[])panel.append(el('p',warning,'footnote'));
  if(!initial.platform){
    for(const issue of initial.issues)panel.append(el('p',issue,'alert'));
    if(doc.result.format==='image'&&!doc.result.candidates?.length){const own=el('input');own.type='checkbox';own.setAttribute('aria-label','Identifiqué esta imagen como wallet propia');const caption=el('label','Identifiqué esta captura como wallet propia');caption.append(own);const identify=el('button','Identificar wallet propia');identify.onclick=()=>run(async()=>{const updated=await api('/api/documents/'+doc.id+'/wallet-identify',{revision:doc.revision,acknowledged:own.checked});await refresh();await openDocument(updated.id);});panel.append(caption,identify);}
    return;
  }
  const candidates=initial.candidates||[];
  const candidate=key=>{const all=candidates.filter(f=>f.name===key);return all.length===1&&!all[0].issues.length?all[0]:null;};
  const hint=key=>candidate(key)?.value??'';
  const account=el('input'),kind=el('select'),when=el('input'),status=el('select');account.type=when.type='text';
  account.setAttribute('aria-label','Cuenta cripto');account.placeholder='Alias estable por cuenta/subcuenta';when.setAttribute('aria-label','Fecha cripto con desplazamiento');
  when.value=String(hint('time')).replace(' ','T');when.placeholder='2026-01-05T12:00:00+00:00';
  kind.setAttribute('aria-label','Tipo de operación cripto');kind.append(new Option('Selecciona el tipo',''));
  for(const key of Object.keys(cryptoFields))kind.append(new Option(label(key),key));
  const detected=doc.result.views.investments.data.operation_kind;kind.value=Object.hasOwn(cryptoFields,detected)?detected:'';
  status.setAttribute('aria-label','Estado cripto acreditado');
  for(const [title,input] of [['Cuenta / subcuenta',account],['Tipo',kind],['Fecha y hora con desplazamiento horario explícito',when],['Estado acreditado',status]]){const caption=el('label',title);caption.append(input);panel.append(caption);}
  panel.append(el('p','No se presume la zona horaria de la plataforma. Usa el desplazamiento que acreditaste. El importe spot es el ejecutado sin comisión; no se calcula multiplicando precio y cantidad.','footnote'));
  const fields=el('div'),result=el('div'),basisHint=el('p','Elige la base publicada del principal y si la comisión se carga por separado. Una comisión incluida/deducida del importe o cuyo tratamiento es desconocido queda pendiente; no se calcula el otro extremo.','footnote'),check=el('input');check.type='checkbox';check.setAttribute('aria-label','Captura cripto verificada');const caption=el('label',undefined,'opening-review');
  caption.append(check,el('span','Verifiqué identidad de cuenta, ejecución/pago/resumen, importes, activos y zona horaria contra la captura y mis fuentes.'));
  let controls={},prepared=null;
  const invalidate=()=>{prepared=null;result.replaceChildren();check.checked=false;};
  function draw(){
    invalidate();fields.replaceChildren();controls={};basisHint.hidden=!['deposit','withdrawal'].includes(kind.value);status.replaceChildren(new Option('Seleccionar estado',''));
    const stateCode=kind.value==='bot_summary'?'snapshot':kind.value==='yield'?'paid':['deposit','withdrawal'].includes(kind.value)?'completed':'executed';status.append(new Option(label(stateCode),stateCode));
    for(const key of cryptoFields[kind.value]||[]){
      const fieldLabel=key==='transaction_id'&&['deposit','withdrawal'].includes(kind.value)?'ID de operación en plataforma':label(key);
      const box=el('label',fieldLabel+(cryptoOptional.has(key)?' · opcional':'')),input=['amount_basis','fee_treatment'].includes(key)?document.createElement('select'):document.createElement('input');if(key==='amount_basis'){input.append(new Option('Selecciona base',''),new Option('Neto reportado','net'),new Option('Bruto reportado','gross'));}else if(key==='fee_treatment'){input.append(new Option('Selecciona tratamiento',''),new Option('Comisión separada del principal','separate'),new Option('Incluida/deducida del principal','included'),new Option('Tratamiento desconocido','unknown'));}else{input.type='text';if(cryptoNumbers.has(key))input.inputMode='decimal';}input.setAttribute('aria-label','Cripto '+key);
      let proposed=hint(key);
      if(key==='quote_amount')proposed=hint('total');
      if(['base_asset','quote_asset'].includes(key)){const pair=String(hint('pair')).split('/');proposed=pair.length===2?pair[key==='base_asset'?0:1]:'';}
      if(key==='fee_amount')proposed=hint('fee');if(key==='fee_asset')proposed=candidate('fee')?.unit??'';
      if(key==='profit_amount')proposed=hint('bot_profit');
      if(key==='contracts_unit')proposed=candidate('contracts')?.unit??'';
      if(key==='asset')proposed=candidate(kind.value==='yield'?'yield':'bot_profit')?.unit??'';
      if(key==='amount'&&kind.value==='yield')proposed=hint('yield');
      if(key==='txid')proposed=hint('txid');if(key==='network')proposed=hint('network');if(key==='principal_amount')proposed=hint('amount');
      input.value=String(proposed??'');input.oninput=input.onchange=invalidate;controls[key]=input;box.append(input);fields.append(box);
    }
  }
  kind.onchange=draw;account.oninput=when.oninput=status.onchange=invalidate;draw();
  const prepare=el('button','Preparar registro cripto');prepare.onclick=()=>run(async()=>{
    const review={account:account.value.trim(),kind:kind.value,occurred_at:when.value.trim(),status:status.value,verified:check.checked};
    for(const [key,input] of Object.entries(controls)){const val=input.value.trim();review[key]=val===''&&(cryptoOptional.has(key)||(key==='asset'&&kind.value==='bot_summary'))?null:val;}
    prepared=await api('/api/documents/'+doc.id+'/crypto-plan',{revision:doc.revision,review});result.replaceChildren();
    for(const issue of prepared.issues)result.append(el('p',issue,'alert'));
    if(!prepared.can_confirm)return;
    if(prepared.duplicate_operation)result.append(el('p','Esta ejecución/pago ya existe con los mismos datos. Se añadirá solo esta evidencia.','alert success'));
    renderObject({operation:prepared.operation,effects:prepared.effects},result);
    const confirm=el('button','Confirmar registro cripto','primary');confirm.onclick=()=>run(async()=>{
      if(!prepared||!check.checked)throw new Error('Vuelve a verificar y preparar la captura.');
      await api('/api/documents/'+doc.id+'/crypto-confirm',{revision:doc.revision,review:prepared.review,plan_hash:prepared.plan_hash});await showCryptoReview();message('Operación/evidencia cripto registrada sin duplicación.');
    });result.append(confirm);
  });panel.append(fields,basisHint,caption,prepare,result);
}
function renderTransferGroupSelection(data,target){
  const pendingIds=new Set((data.pending_transfer_details||[]).map(item=>item.operation_id));
  const operations=data.operations.filter(op=>pendingIds.has(op.id)&&['withdrawal','deposit'].includes(op.kind));
  const withdrawals=operations.filter(op=>op.kind==='withdrawal'),deposits=operations.filter(op=>op.kind==='deposit');
  if(withdrawals.length+deposits.length<3||!withdrawals.length||!deposits.length)return;
  const panel=el('section',undefined,'panel transfer-panel transfer-group-panel');
  panel.append(el('h2','Conciliar traspaso propio por tramos'));
  panel.append(el('p','Selecciona manualmente cada pata. Se acepta un retiro frente a varios depósitos o varios retiros frente a un depósito, solo con total Decimal exacto, mismo activo/red/base y propiedad confirmada. No se agrupa por importes coincidentes.','footnote'));
  const ownership=el('input');ownership.type='checkbox';ownership.setAttribute('aria-label','Acredito propiedad de todas las cuentas seleccionadas');
  const ownLabel=el('label','Declaro que controlo todas las cuentas seleccionadas','transfer-ownership');ownLabel.append(ownership);panel.append(ownLabel);
  const selections={withdrawal:[],deposit:[]},result=el('div');let prepared=null,selectionVersion=0;
  const currentSelection=()=>({outgoing_ids:selections.withdrawal.filter(x=>x.checked).map(x=>x.value).sort(),incoming_ids:selections.deposit.filter(x=>x.checked).map(x=>x.value).sort(),ownership_confirmed:ownership.checked});
  const sameSelection=(a,b)=>a&&b&&a.ownership_confirmed===b.ownership_confirmed&&JSON.stringify(a.outgoing_ids)===JSON.stringify(b.outgoing_ids)&&JSON.stringify(a.incoming_ids)===JSON.stringify(b.incoming_ids);
  const invalidate=()=>{selectionVersion++;prepared=null;result.replaceChildren();};ownership.onchange=invalidate;
  function side(kind,items){
    const fieldset=document.createElement('fieldset');fieldset.className='transfer-group-legs';
    fieldset.append(el('legend',kind==='withdrawal'?'Retiros seleccionables':'Depósitos seleccionables'));
    for(const op of items){
      const row=el('div',undefined,'transfer-group-leg');const checkbox=el('input');checkbox.type='checkbox';checkbox.value=op.id;
      checkbox.setAttribute('aria-label',`${op.kind} ${op.event_id||op.id} ${op.platform}:${op.account} ${op.principal_amount} ${op.asset}`);checkbox.onchange=invalidate;
      const label=el('label',undefined,'transfer-group-option');label.append(checkbox,el('span',`${op.platform}:${op.account} · ${op.event_id||op.id} · ${op.occurred_at} · ${op.principal_amount} ${op.asset} (${op.amount_basis}) · ${op.network} · TXID ${op.txid||'ausente'} · fee ${op.fee_amount??'desconocida'} ${op.fee_asset||''}`));row.append(label);
      for(const source of op.sources||[]){const open=el('button','Abrir evidencia · '+source.document_id.slice(0,10));open.onclick=()=>run(()=>openDocument(source.document_id));row.append(open);}
      fieldset.append(row);
    }
    selections[kind]=Array.from(fieldset.querySelectorAll('input[type=checkbox]'));return fieldset;
  }
  const sides=el('div',undefined,'transfer-group-columns');sides.append(side('withdrawal',withdrawals),side('deposit',deposits));
  const planButton=el('button','Preparar selección explícita');planButton.onclick=()=>run(async()=>{
    if(!ownership.checked)throw new Error('Confirma que controlas todas las cuentas seleccionadas.');
    const version=selectionVersion,selection=currentSelection();
    const response=await api('/api/crypto/transfers/group-plan',{outgoing_ids:selection.outgoing_ids,incoming_ids:selection.incoming_ids,ownership_confirmed:selection.ownership_confirmed});
    if(version!==selectionVersion||!sameSelection(selection,currentSelection()))return;
    prepared={...response,selection,selectionVersion:version};result.replaceChildren();
    for(const issue of prepared.issues||[])result.append(el('p',issue,'alert'));
    if(!prepared.can_confirm)return;
    renderObject({retiros:prepared.outgoing_ids.length,depositos:prepared.incoming_ids.length,principal_retiro:prepared.outgoing_total,principal_deposito:prepared.incoming_total,activo:prepared.asset,red:prepared.network,base:prepared.amount_basis},result);
    const confirmGroup=el('button','Confirmar traspaso por tramos','primary');confirmGroup.onclick=()=>run(async()=>{
      const plan=prepared;
      if(!plan||plan.selectionVersion!==selectionVersion||!sameSelection(plan.selection,currentSelection())){invalidate();throw new Error('La selección o propiedad cambió. Prepara de nuevo el traspaso.');}
      if(!confirm('Confirmar la selección completa de traspaso por tramos?'))return;
      if(plan.selectionVersion!==selectionVersion||!sameSelection(plan.selection,currentSelection())){invalidate();throw new Error('La selección o propiedad cambió. Prepara de nuevo el traspaso.');}
      await api('/api/crypto/transfers/group-confirm',{outgoing_ids:plan.selection.outgoing_ids,incoming_ids:plan.selection.incoming_ids,ownership_confirmed:plan.selection.ownership_confirmed,plan_hash:plan.plan_hash});await openCryptoBook();
    });result.append(confirmGroup);
  });
  panel.append(sides,planButton,result);target.append(panel);
}
async function openCryptoBook(){
  financialPassword=null;selected=null;const data=await api('/api/crypto');renderNavigation();
  for(const id of ['overview','detail','book'])$(id).hidden=true;$('crypto').hidden=false;$('all').classList.remove('selected');$('book-nav').classList.remove('selected');$('crypto-nav').classList.add('selected');$('crumb').textContent='Registro cripto';
  const target=$('crypto-content');target.replaceChildren(el('p',data.note,'footnote'));
  target.append(el('p',`${data.operations.length} operaciones/resúmenes · ${data.documents} capturas · ${data.unknown_fee_operations} comisiones desconocidas · ${data.pending_transfer_operations||0} patas de traspaso pendientes`,'subtitle'));
  if(data.pending_transfer_details?.length){const pending=el('section',undefined,'panel transfer-panel');pending.append(el('h2','Traspasos pendientes de evidencia'));for(const item of data.pending_transfer_details)pending.append(el('p',`${item.platform}:${item.account} · ${item.kind} · ${item.event_id||item.operation_id}: ${item.reason}`,'subtitle'));target.append(pending);}
  if(!data.operations.length){target.append(el('p','Sube una captura BingX/Pionex y prepara su registro revisado.','empty'));return;}
  target.append(el('h2','Variación externa · excluye solo principales enlazados'));
  renderArray((data.external_asset_changes||data.asset_changes).map(a=>({platform:a.platform,account_name:a.account,asset:a.asset,recorded_change:a.recorded_change})),target);
  if(data.transfer_suggestions?.length){const box=el('section',undefined,'panel transfer-panel');box.append(el('h2','Posibles traspasos · propiedad pendiente de acreditar'));
    for(const suggestion of data.transfer_suggestions){const row=el('p',`${suggestion.outgoing_account} → ${suggestion.incoming_account} · ${suggestion.principal} ${suggestion.asset} · ${suggestion.network} · TXID ${suggestion.txid}`);const owned=el('input');owned.type='checkbox';owned.setAttribute('aria-label','Acredito propiedad de ambas cuentas');const labelOwned=el('label','Declaro que controlo ambas cuentas');labelOwned.append(owned);const prep=el('button','Confirmar enlace');prep.onclick=()=>run(async()=>{if(!owned.checked)throw new Error('Acredita la propiedad de ambas cuentas.');const plan=await api('/api/crypto/transfers/plan',{outgoing_id:suggestion.outgoing_id,incoming_id:suggestion.incoming_id,ownership_confirmed:true});if(!plan.can_confirm)throw new Error(plan.issues.join(' '));if(!confirm('Confirmar enlace entre estas dos patas documentales?'))return;await api('/api/crypto/transfers/confirm',{outgoing_id:suggestion.outgoing_id,incoming_id:suggestion.incoming_id,ownership_confirmed:true,plan_hash:plan.plan_hash});await openCryptoBook();});box.append(row,labelOwned,prep);}
    target.append(box);}
  renderTransferGroupSelection(data,target);
  for(const platform of ['bingx','pionex','wallet']){
    const ops=data.operations.filter(o=>o.platform===platform);if(!ops.length)continue;
    target.append(el('h2',platform==='wallet'?'Wallet propia':name(platform)));
    renderArray(data.asset_changes.filter(a=>a.platform===platform).map(a=>({account_name:a.account,asset:a.asset,recorded_change:a.recorded_change})),target);
    for(const kind of Object.keys(cryptoFields)){
      const selected=ops.filter(o=>o.kind===kind);if(!selected.length)continue;
      const group=el('details',undefined,'data-section');group.append(el('summary',label(kind)+' · '+selected.length));
      let page=0;const rows=el('div'),pager=el('div',undefined,'pager'),prev=el('button','←'),next=el('button','→'),count=el('span');
      function draw(){rows.replaceChildren();for(const op of selected.slice(page*25,(page+1)*25)){
        const item=el('details',undefined,'data-section');item.append(el('summary',op.occurred_at+' · '+op.account));
        renderObject(Object.fromEntries(Object.entries(op).filter(([key])=>!['sources','effects','id','platform'].includes(key))),item);
        if(op.effects.length)renderArray(op.effects,item);
        for(const source of op.sources){const open=el('button','Abrir captura · '+source.document_id.slice(0,10));open.onclick=()=>run(()=>openDocument(source.document_id));item.append(open);}
        rows.append(item);
      }prev.disabled=page===0;next.disabled=(page+1)*25>=selected.length;count.textContent=`${page*25+1}–${Math.min((page+1)*25,selected.length)} de ${selected.length}`;}
      prev.onclick=()=>{page--;draw();};next.onclick=()=>{page++;draw();};pager.append(prev,count,next);group.append(rows,pager);draw();target.append(group);
    }
  }
  for(const link of data.transfers||[]){const section=el('section',undefined,'panel transfer-panel');section.append(el('h2','Traspaso propio confirmado · principal neutralizado'));renderObject({asset:link.outgoing.asset,network:link.outgoing.network,principal:link.outgoing.principal_amount,from:link.outgoing.platform+':'+link.outgoing.account,from_date:link.outgoing.occurred_at,to:link.incoming.platform+':'+link.incoming.account,to_date:link.incoming.occurred_at,txid:link.outgoing.txid},section);target.append(section);}
  for(const group of data.transfer_groups||[]){const section=el('section',undefined,'panel transfer-panel');section.append(el('h2','Traspaso propio por tramos confirmado · principal neutralizado'));renderObject({retiros:group.outgoing.map(op=>({platform:op.platform,account:op.account,event_id:op.event_id,occurred_at:op.occurred_at,principal_amount:op.principal_amount,asset:op.asset,network:op.network,txid:op.txid,fee_amount:op.fee_amount,fee_asset:op.fee_asset,evidence:op.sources.map(source=>source.document_id)})),depositos:group.incoming.map(op=>({platform:op.platform,account:op.account,event_id:op.event_id,occurred_at:op.occurred_at,principal_amount:op.principal_amount,asset:op.asset,network:op.network,txid:op.txid,fee_amount:op.fee_amount,fee_asset:op.fee_asset,evidence:op.sources.map(source=>source.document_id)})),total_retiro:group.plan.outgoing_total,total_deposito:group.plan.incoming_total,asset:group.plan.asset,network:group.plan.network,amount_basis:group.plan.amount_basis},section);target.append(section);}
}
$('crypto-nav').onclick=()=>run(openCryptoBook);$('crypto-refresh').onclick=()=>run(openCryptoBook);
