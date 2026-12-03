'use strict';
Object.assign(labels,{operation:'Datos acreditados',effects:'Variaciones por activo',
  spot_buy:'Spot · compra',spot_sell:'Spot · venta',deposit:'Depósito',withdrawal:'Retiro',yield:'Rendimiento pagado',derivative:'Derivado · observación',bot_summary:'Bot · resumen observado',
  base_asset:'Activo base',quote_asset:'Activo cotizado',quote_amount:'Importe ejecutado sin comisión',fee_amount:'Comisión',fee_asset:'Activo de comisión',
  occurred_at:'Fecha y hora UTC acreditadas',order_id:'Orden',trade_id:'Ejecución',transaction_id:'Identificador de pago',bot_id:'Identificador del bot',
  contracts_unit:'Unidad de contratos',settlement_asset:'Activo de liquidación',realized_pnl:'PnL realizado observado',unrealized_pnl:'PnL no realizado observado',
  funding:'Funding observado',profit_amount:'Beneficio publicado del bot',asset:'Activo',recorded_change:'Variación registrada · no saldo',
  executed:'Ejecución acreditada',paid:'Pago acreditado',snapshot:'Resumen observado',completed:'Movimiento completado',component:'Componente',base:'Activo base',quote:'Contrapartida cotizada',fee:'Comisión',
  event_id:'ID de evento/fila',txid:'TXID',network:'Red',principal_amount:'Principal reportado',amount_sent:'Importe enviado acreditado',amount_received:'Importe recibido acreditado',transfer_reference:'Referencia interna compartida',fee_payer:'Quién soporta la comisión',fee_account:'Cuenta propia de cargo',fee_reference:'Referencia de la comisión',fee_payer_notice:'Comisión externa · tratamiento revisado',platform:'Plataforma',third_party:'Tercero',sender:'Remitente',recipient:'Destinatario',effective_account:'Cuenta efectiva del efecto',amount_basis:'Base reportada por la plataforma',fee_treatment:'Tratamiento de comisión',
});
const externalFeeNotice=op=>op?.fee_amount!==null&&op?.fee_amount!==undefined&&String(op.fee_amount)!=='0'&&op.fee_asset!==op.asset&&['platform','third_party'].includes(op.fee_payer)?`Pagada por ${labels[op.fee_payer]||op.fee_payer}; sin débito en cuenta propia.`:null;
const feeReviewStatus=op=>externalFeeNotice(op)||(op.fee_amount===null||op.fee_amount===undefined?'Comisión desconocida; no se registra cargo':op.fee_asset!==op.asset?`Cargo en cuenta propia: ${op.fee_account||op.account}`:op.fee_treatment==='included'?'Comisión incluida; sin cargo separado':'Comisión en activo transferido; efecto según evidencia');
const cryptoFields={
  spot_buy:['order_id','trade_id','base_asset','quote_asset','quantity','quote_amount','fee_amount','fee_asset'],
  spot_sell:['order_id','trade_id','base_asset','quote_asset','quantity','quote_amount','fee_amount','fee_asset'],
  deposit:['transaction_id','event_id','txid','network','asset','principal_amount','amount_sent','amount_received','amount_basis','fee_treatment','fee_amount','fee_asset','fee_payer','fee_account','fee_reference','transfer_reference'],
  withdrawal:['transaction_id','event_id','txid','network','asset','principal_amount','amount_sent','amount_received','amount_basis','fee_treatment','fee_amount','fee_asset','fee_payer','fee_account','fee_reference','transfer_reference'],
  yield:['transaction_id','asset','amount','fee_amount','fee_asset'],
  derivative:['order_id','trade_id','pair','contracts','contracts_unit','settlement_asset','realized_pnl','unrealized_pnl','funding','fee_amount','fee_asset'],
  bot_summary:['bot_id','profit_amount','asset'],
};
const cryptoOptional=new Set(['amount_sent','amount_received','fee_payer','fee_account','fee_reference','transfer_reference','fee_amount','fee_asset','txid','settlement_asset','realized_pnl','unrealized_pnl','funding','profit_amount']);
const cryptoNumbers=new Set(['quantity','quote_amount','amount','principal_amount','amount_sent','amount_received','fee_amount','contracts','realized_pnl','unrealized_pnl','funding','profit_amount']);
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
      const box=el('label',fieldLabel+(cryptoOptional.has(key)?' · opcional':'')),input=['amount_basis','fee_treatment','fee_payer'].includes(key)?document.createElement('select'):document.createElement('input');if(key==='amount_basis'){input.append(new Option('Selecciona base',''),new Option('Neto reportado','net'),new Option('Bruto reportado','gross'));}else if(key==='fee_treatment'){input.append(new Option('Selecciona tratamiento',''),new Option('Comisión separada del principal','separate'),new Option('Incluida/deducida del principal','included'),new Option('Tratamiento desconocido','unknown'));}else if(key==='fee_payer'){input.append(new Option('Quién soporta la comisión',''),new Option('Remitente','sender'),new Option('Destinatario','recipient'),new Option('Plataforma','platform'),new Option('Tercero','third_party'),new Option('Desconocido','unknown'));}else{input.type='text';if(cryptoNumbers.has(key))input.inputMode='decimal';}input.setAttribute('aria-label','Cripto '+key);
      let proposed=hint(key);
      if(key==='quote_amount')proposed=hint('total');
      if(['base_asset','quote_asset'].includes(key)){const pair=String(hint('pair')).split('/');proposed=pair.length===2?pair[key==='base_asset'?0:1]:'';}
      if(key==='fee_amount')proposed=hint('fee');if(key==='fee_asset')proposed=candidate('fee')?.unit??'';
      if(key==='profit_amount')proposed=hint('bot_profit');
      if(key==='contracts_unit')proposed=candidate('contracts')?.unit??'';
      if(key==='asset')proposed=candidate(kind.value==='yield'?'yield':'bot_profit')?.unit??'';
      if(key==='amount'&&kind.value==='yield')proposed=hint('yield');
      if(key==='txid')proposed=hint('txid');if(key==='network')proposed=hint('network');if(key==='principal_amount')proposed=hint('amount');
      input.value=String(proposed??'');input.oninput=input.onchange=()=>{invalidate();if(key==='fee_payer'){const ownFee=controls.fee_account?.parentElement;if(ownFee){ownFee.hidden=['platform','third_party'].includes(input.value);if(ownFee.hidden)controls.fee_account.value='';}}};controls[key]=input;box.append(input);fields.append(box);if(key==='fee_account'&&['platform','third_party'].includes(controls.fee_payer?.value))box.hidden=true;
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
    const feeNotice=externalFeeNotice(prepared.operation);
    renderObject({operation:prepared.operation,effects:prepared.effects,...(feeNotice?{fee_payer_notice:feeNotice}:{})},result);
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
      const feeNotice=externalFeeNotice(op);const feeText=feeNotice?`${feeNotice} Referencia: ${op.fee_reference||'no acreditada'}`:`fee ${op.fee_amount??'desconocida'} ${op.fee_asset||''}`;
      const label=el('label',undefined,'transfer-group-option');label.append(checkbox,el('span',`${op.platform}:${op.account} · ${op.event_id||op.id} · ${op.occurred_at} · ${op.principal_amount} ${op.asset} (${op.amount_basis}) · ${op.network} · TXID ${op.txid||'ausente'} · ${feeText}`));row.append(label);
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
    const selectedOps=prepared.outgoing_ids.concat(prepared.incoming_ids).map(id=>data.operations.find(op=>op.id===id));
    renderObject({origenes:prepared.outgoing_ids.map(id=>{const op=data.operations.find(x=>x.id===id);return {cuenta:op.platform+':'+op.account,evento:op.event_id,principal:op.principal_amount,enviado:op.amount_sent,recibido:op.amount_received,comision:op.fee_amount,activo_comision:op.fee_asset,cuenta_comision:op.fee_account,referencia_comision:op.fee_reference,pagador:op.fee_payer,tratamiento_fee:feeReviewStatus(op),txid:op.txid,referencia:op.transfer_reference,evidencias:op.sources.map(x=>x.document_id)}}),destinos:prepared.incoming_ids.map(id=>{const op=data.operations.find(x=>x.id===id);return {cuenta:op.platform+':'+op.account,evento:op.event_id,principal:op.principal_amount,enviado:op.amount_sent,recibido:op.amount_received,comision:op.fee_amount,activo_comision:op.fee_asset,cuenta_comision:op.fee_account,referencia_comision:op.fee_reference,pagador:op.fee_payer,tratamiento_fee:feeReviewStatus(op),txid:op.txid,referencia:op.transfer_reference,evidencias:op.sources.map(x=>x.document_id)}}),principal_retiro:prepared.outgoing_total,principal_deposito:prepared.incoming_total,fee_reconciliada:prepared.reconciled_fee,efectos_por_cuenta:selectedOps.flatMap(op=>op.effects.map(effect=>({effective_account:op.platform+':'+(effect.account||op.account),component:effect.component,asset:effect.asset,amount:effect.amount}))),efecto_global:'principal neutralizado; fee acreditada permanece externa',activo:prepared.asset,red:prepared.network,base:prepared.amount_basis},result);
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
function renderInternalTransferSelection(data,target){
  const pending=new Set((data.pending_transfer_details||[]).map(row=>row.operation_id));
  const outgoing=data.operations.filter(op=>pending.has(op.id)&&op.kind==='withdrawal'&&!op.txid);
  const incoming=data.operations.filter(op=>pending.has(op.id)&&op.kind==='deposit'&&!op.txid);
  if(!outgoing.length||!incoming.length)return;
  const panel=el('section',undefined,'panel transfer-panel');panel.append(el('h2','Seleccionar traslado interno sin TXID'));
  panel.append(el('p','Elige manualmente ambas patas y acredita propiedad. Se exige la misma referencia interna; fecha o importe por sí solos no enlazan.','footnote'));
  const from=document.createElement('select'),to=document.createElement('select');from.setAttribute('aria-label','Retiro interno seleccionado');to.setAttribute('aria-label','Depósito interno seleccionado');
  from.append(new Option('Selecciona retiro',''));to.append(new Option('Selecciona depósito',''));
  for(const op of outgoing)from.append(new Option(`${op.platform}:${op.account} · ${op.event_id} · ${op.principal_amount} ${op.asset} · ref ${op.transfer_reference||'pendiente'}`,op.id));
  for(const op of incoming)to.append(new Option(`${op.platform}:${op.account} · ${op.event_id} · ${op.principal_amount} ${op.asset} · ref ${op.transfer_reference||'pendiente'}`,op.id));
  for(const op of [...outgoing,...incoming]){const evidence=el('button','Consultar evidencia · '+op.event_id);evidence.onclick=()=>run(()=>openDocument(op.sources[0].document_id));panel.append(evidence);}
  const own=document.createElement('input');own.type='checkbox';own.setAttribute('aria-label','Acredito propiedad del traslado interno');
  const ownLabel=el('label','Declaro que controlo ambas cuentas');ownLabel.append(own);
  const result=el('div'),prepare=el('button','Preparar traslado interno');let version=0,prepared=null;
  for(const control of [from,to,own])control.onchange=()=>{version++;prepared=null;result.replaceChildren();};
  prepare.onclick=()=>run(async()=>{
    const requested=version,snapshot={outgoing_id:from.value,incoming_id:to.value,ownership_confirmed:own.checked};
    if(!snapshot.outgoing_id||!snapshot.incoming_id||!own.checked)throw new Error('Selecciona ambas patas y acredita propiedad.');
    const plan=await api('/api/crypto/transfers/plan',snapshot);
    if(requested!==version||snapshot.outgoing_id!==from.value||snapshot.incoming_id!==to.value||snapshot.ownership_confirmed!==own.checked)return;
    prepared={...plan,snapshot,version:requested};result.replaceChildren();for(const issue of plan.issues||[])result.append(el('p',issue,'alert'));if(!plan.can_confirm)return;
    const a=data.operations.find(op=>op.id===snapshot.outgoing_id),b=data.operations.find(op=>op.id===snapshot.incoming_id);
    renderObject({origen:a.platform+':'+a.account,destino:b.platform+':'+b.account,retiro:{evento:a.event_id,principal:a.principal_amount,fee:a.fee_amount,fee_asset:a.fee_asset,fee_account:a.fee_account,fee_reference:a.fee_reference,fee_payer:a.fee_payer,fee_review:feeReviewStatus(a),referencia:a.transfer_reference,evidencia:a.sources.map(x=>x.document_id)},deposito:{evento:b.event_id,principal:b.principal_amount,fee:b.fee_amount,fee_asset:b.fee_asset,fee_account:b.fee_account,fee_reference:b.fee_reference,fee_payer:b.fee_payer,fee_review:feeReviewStatus(b),referencia:b.transfer_reference,evidencia:b.sources.map(x=>x.document_id)},principal_global_neutralizado:true,fee_reconciliada:plan.reconciled_fee},result);
    const confirmButton=el('button','Confirmar traslado interno','primary');confirmButton.onclick=()=>run(async()=>{const p=prepared;if(!p||p.version!==version||p.snapshot.outgoing_id!==from.value||p.snapshot.incoming_id!==to.value||!own.checked){prepared=null;result.replaceChildren();throw new Error('La selección cambió; prepara otra vez.');}if(!confirm('Confirmar las dos patas seleccionadas?'))return;if(p.version!==version||p.snapshot.outgoing_id!==from.value||p.snapshot.incoming_id!==to.value||!own.checked)throw new Error('La selección cambió durante la confirmación.');await api('/api/crypto/transfers/confirm',{...p.snapshot,plan_hash:p.plan_hash});await openCryptoBook();});result.append(confirmButton);
  });panel.append(from,to,ownLabel,prepare,result);target.append(panel);
}
async function openCryptoBook(){
  financialPassword=null;selected=null;const data=await api('/api/crypto');renderNavigation();
  for(const id of ['overview','detail','book','rate-conditions'])$(id).hidden=true;$('rate-nav').classList.remove('selected');$('crypto').hidden=false;$('all').classList.remove('selected');$('book-nav').classList.remove('selected');$('crypto-nav').classList.add('selected');$('crumb').textContent='Registro cripto';
  const target=$('crypto-content');target.replaceChildren(el('p',data.note,'footnote'));
  target.append(el('p',`${data.operations.length} operaciones/resúmenes · ${data.documents} capturas · ${data.unknown_fee_operations} comisiones desconocidas · ${data.pending_transfer_operations||0} patas de traspaso pendientes`,'subtitle'));
  if(data.pending_transfer_details?.length){const pending=el('section',undefined,'panel transfer-panel');pending.append(el('h2','Traspasos pendientes de evidencia'));for(const item of data.pending_transfer_details)pending.append(el('p',`${item.platform}:${item.account} · ${item.kind} · ${item.event_id||item.operation_id}: ${item.reason}`,'subtitle'));target.append(pending);}
  if(!data.operations.length){target.append(el('p','Sube una captura BingX/Pionex y prepara su registro revisado.','empty'));return;}
  target.append(el('h2','Variación externa · excluye solo principales enlazados'));
  renderArray((data.external_asset_changes||data.asset_changes).map(a=>({platform:a.platform,account_name:a.account,asset:a.asset,recorded_change:a.recorded_change})),target);
  if(data.transfer_suggestions?.length){const box=el('section',undefined,'panel transfer-panel');box.append(el('h2','Posibles traspasos · propiedad pendiente de acreditar'));
    for(const suggestion of data.transfer_suggestions){const row=el('p',`${suggestion.outgoing_account} → ${suggestion.incoming_account} · ${suggestion.principal} ${suggestion.asset} · ${suggestion.network} · TXID ${suggestion.txid}`);const owned=el('input');owned.type='checkbox';owned.setAttribute('aria-label','Acredito propiedad de ambas cuentas');const labelOwned=el('label','Declaro que controlo ambas cuentas');labelOwned.append(owned);const prep=el('button','Preparar enlace'),review=el('div');prep.onclick=()=>run(async()=>{if(!owned.checked)throw new Error('Acredita la propiedad de las dos cuentas.');const selection={outgoing_id:suggestion.outgoing_id,incoming_id:suggestion.incoming_id,ownership_confirmed:true},plan=await api('/api/crypto/transfers/plan',selection);review.replaceChildren();if(!plan.can_confirm){for(const issue of plan.issues||[])review.append(el('p',issue,'alert'));return;}const out=data.operations.find(op=>op.id===selection.outgoing_id),inc=data.operations.find(op=>op.id===selection.incoming_id);renderObject({origen:out.platform+':'+out.account,destino:inc.platform+':'+inc.account,retiro:{principal:out.principal_amount,enviado:out.amount_sent,recibido:out.amount_received,fee:out.fee_amount,activo_fee:out.fee_asset,cuenta_fee:out.fee_account,referencia_fee:out.fee_reference,pagador:out.fee_payer,tratamiento_fee:feeReviewStatus(out),evidencia:out.sources.map(x=>x.document_id)},deposito:{principal:inc.principal_amount,enviado:inc.amount_sent,recibido:inc.amount_received,fee:inc.fee_amount,activo_fee:inc.fee_asset,cuenta_fee:inc.fee_account,referencia_fee:inc.fee_reference,pagador:inc.fee_payer,tratamiento_fee:feeReviewStatus(inc),evidencia:inc.sources.map(x=>x.document_id)},principal_global_neutralizado:true,fee_global:plan.reconciled_fee,efectos_por_cuenta:[...out.effects.map(x=>({effective_account:out.platform+':'+(x.account||out.account),component:x.component,asset:x.asset,amount:x.amount})),...inc.effects.map(x=>({effective_account:inc.platform+':'+(x.account||inc.account),component:x.component,asset:x.asset,amount:x.amount}))]},review);for(const source of [...out.sources,...inc.sources]){const open=el('button','Consultar evidencia · '+source.document_id.slice(0,10));open.onclick=()=>run(()=>openDocument(source.document_id));review.append(open);}const confirmLink=el('button','Confirmar enlace','primary');confirmLink.onclick=()=>run(async()=>{if(!owned.checked)throw new Error('La propiedad cambió; prepara otra vez.');if(!confirm('Confirmar enlace entre estas dos patas documentales?'))return;await api('/api/crypto/transfers/confirm',{...selection,plan_hash:plan.plan_hash});await openCryptoBook();});review.append(confirmLink);});box.append(row,labelOwned,prep,review);}
    target.append(box);}
  renderInternalTransferSelection(data,target);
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
  for(const group of data.transfer_groups||[]){const section=el('section',undefined,'panel transfer-panel');section.append(el('h2','Traspaso propio por tramos confirmado · principal neutralizado'));renderObject({retiros:group.outgoing.map(op=>({platform:op.platform,account:op.account,event_id:op.event_id,occurred_at:op.occurred_at,principal_amount:op.principal_amount,amount_sent:op.amount_sent,amount_received:op.amount_received,asset:op.asset,network:op.network,txid:op.txid,fee_amount:op.fee_amount,fee_asset:op.fee_asset,fee_account:op.fee_account,fee_reference:op.fee_reference,fee_payer:op.fee_payer,transfer_reference:op.transfer_reference,effects:op.effects,evidence:op.sources.map(source=>source.document_id)})),depositos:group.incoming.map(op=>({platform:op.platform,account:op.account,event_id:op.event_id,occurred_at:op.occurred_at,principal_amount:op.principal_amount,amount_sent:op.amount_sent,amount_received:op.amount_received,asset:op.asset,network:op.network,txid:op.txid,fee_amount:op.fee_amount,fee_asset:op.fee_asset,fee_account:op.fee_account,fee_reference:op.fee_reference,fee_payer:op.fee_payer,transfer_reference:op.transfer_reference,effects:op.effects,evidence:op.sources.map(source=>source.document_id)})),total_retiro:group.plan.outgoing_total,total_deposito:group.plan.incoming_total,asset:group.plan.asset,network:group.plan.network,amount_basis:group.plan.amount_basis},section);target.append(section);}
}
$('crypto-nav').onclick=()=>run(openCryptoBook);$('crypto-refresh').onclick=()=>run(openCryptoBook);
