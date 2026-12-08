'use strict';
const $ = id => document.getElementById(id);
let state, current, financialPlan, financialPassword = null, selected = null, lane = 'debit', busy = false, heyReinvestmentSelectionVersion = 0, financialPlanSelectionVersion = 0, supertasasReinvestmentSelectionVersion = 0, financialPlanSuperTasasSelectionVersion = 0, fondeadoraInvestmentReview = null, fondeadoraReviewSnapshot = null, fondeadoraReviewVersion = 0, plataCreditReviewSnapshot = null, plataCreditReviewVersion = 0, plataPaymentPlan = null, plataPaymentSnapshot = null, plataPaymentVersion = 0;
const labels = {
  nu_summary_observation:'Resumen global Nu observado',nu_changes_observation:'Cambios documentales por Cajita',nu_freeze_observations:'Congelamientos y liberaciones observados',
  cajitas_aggregate:'Cajitas · agregado',cajita:'Cajita',collateral:'Crédito con garantía',guarantee:'Garantía',
  calculated_final:'Cierre calculado desde el libro vigente',closing_difference:'Diferencia: calculado menos documental',cash_change:'Cambio neto de efectivo',
  external_contributions:'Aportaciones externas / cashback acreditados',cashback_contributions:'Aportaciones de cashback',
  own_transfer_in:'Aportaciones desde cuentas propias',own_transfer_out:'Reducciones hacia cuentas propias',
  reinvestment_in:'Aportaciones por reinversión vinculada',reinvestment_out:'Reducciones por reinversión vinculada',
  interest_documented:'Interés clasificado en el libro',boundary_difference:'Diferencia con cierre contiguo anterior',
  period_movement_count:'Movimientos del período',
  linked:'Vínculo propio confirmado',needs_review:'Revisión del vínculo necesaria',reviewed_origin_count:'Orígenes propios conciliados',
  summary:'Resumen publicado', rows:'Movimientos', entries:'Registros', observations:'Evidencia extraída',
  opening_balance:'Saldo anterior de la tarjeta',closing_balance:'Saldo final de la tarjeta',liability:'Deuda al último corte',card_account:'Alias de tarjeta',
  period_start:'Inicio del período',period_end:'Fin del período',operation_date:'Fecha de operación',posting_date:'Fecha de aplicación',
  description:'Descripción',quote:'Cita literal',published_totals:'Totales publicados',source_rows:'Filas candidatas del lector',
  products:'Productos por cuenta',
  initial:'Saldo inicial', final:'Saldo final', deposits:'Depósitos', withdrawals:'Retiros',
  deposits_and_income:'Depósitos y rendimientos', gross_income_reported:'Interés bruto publicado',
  isr_withheld_printed:'ISR retenido publicado', other_charges_printed:'Otros cargos publicados',
  withdrawals_printed:'Retiros publicados', commissions_printed:'Comisiones publicadas',
  vat_withheld_printed:'IVA retenido publicado',
  annual_rate_reported:'Tasa anual publicada', average_balance_reported:'Saldo promedio publicado',
  terms_source:'Origen de términos',source_document:'Documento fuente',source_locator:'Localizador de evidencia',
  terms_effective_from:'Inicio contractual publicado',terms_effective_to:'Vencimiento contractual publicado',
  reported_date_from:'Fecha inicial reportada',reported_date_to:'Fecha final reportada',terms_period_status:'Estado del período contractual',
  rate_status:'Estado de la tasa',projected_yield_status:'Clasificación del rendimiento proyectado',
  realized_yield:'Rendimiento realizado conciliado',reinvested_amount:'Importe reinvertido confirmado',
  reinvestment_status:'Estado de reinversión',
  product_id:'Identificador de producto',product_name:'Producto publicado',customer_segment:'Segmento',currency:'Moneda',
  valid_from:'Oferta válida desde',valid_to:'Oferta válida hasta',calculated_on:'Calculada al',term_days:'Plazo (días)',
  payout_mode:'Frecuencia de pago',annual_rate:'Tasa anual fija (%)',gat_nominal:'GAT nominal (%)',gat_real:'GAT real (%)',
  min_amount:'Importe mínimo',max_balance_per_client:'Saldo máximo por cliente',commission:'Comisión',before_tax:'Antes de impuestos',
  conditions:'Condiciones publicadas',commission_conditions:'Notas sobre comisiones',note:'Alcance',source_organization:'Institución fuente',source_url:'Fuente oficial',source_page:'Página fuente',
  source_calculated_on:'Fecha de cálculo de la fuente',supertasas_empresarial:'SuperTasas Empresarial',supertasas_personal:'SuperTasas persona física',
  persona_moral:'Persona moral',persona_fisica:'Persona física',every_28_days:'Cada 28 días',on_demand:'A la vista',source_unspecified:'Frecuencia no especificada en la ficha',
  gat_nominal_reported:'GAT nominal publicado', gat_real_reported:'GAT real publicado',
  interest:'Interés', withholding:'Retención', fees:'Comisiones', vat:'IVA', isr:'ISR',
  cash_withdrawals:'Retiros en efectivo',other_charges:'Otros cargos',
  identity_source:'Origen de la identidad',explicit_debit_account:'Cuenta de débito publicada',
  parent_debit_account_and_product:'Cuenta padre y producto publicados',
  debit_movement:'Movimiento operativo',to_investments:'Reducción hacia Apartado',
  from_investments:'Entrada desde Apartado',from_debit:'Aportación desde débito',to_debit:'Reducción hacia débito',
  movements:'Movimientos propuestos',
  account_name:'Cuenta / producto',
  product:'Producto',locator:'Referencia de evidencia',
  shared_account:'Cuenta compartida entre vistas',payment_groups:'Cobros de interés e ISR vinculados',
  interest_net_of_withholding:'Interés menos ISR retenido',credits:'Depósitos',gross_interest:'Interés bruto',
  charges_fees_and_vat:'Comisiones e IVA',commission:'Comisión',commission_vat:'IVA de comisión',
  cash_deposit:'Depósito de efectivo',transfer:'Transferencia pendiente de enlazar',transfer_return:'Devolución de transferencia',
  transfer_unmatched:'Transferencia pendiente de enlazar',rate_disclosure:'Condiciones históricas publicadas',
  annual_rates_reported:'Tasas anuales publicadas (%)',direction:'Sentido',average:'Saldo promedio',
  internal_transfer:'Traspaso pendiente de identificar',term_transfer:'Apartado pendiente de identificar',
  deposit_unmatched:'Aportación pendiente de origen',investment_transfer_evidence:'Evidencia de traspasos o Apartados',
  destination_unverified:'Destino y propiedad pendientes de comprobar',
  withdrawals_or_spending:'Retiros o gastos publicados',purchases:'Compras publicadas',
  currency_markers:'Monedas reconocidas en el documento',issuer_printed:'Emisor publicado',scope:'Alcance',
  operational_cash:'Cuenta operativa',account_statement:'Estado de cuenta',movement_report:'Reporte de movimientos',
  format:'Formato',investment_balance:'Saldo de inversión',commissions:'Comisiones',
  role:'Uso de la cuenta',transit:'Cuenta de paso',
  commissions_reported:'Comisiones publicadas',vat_reported:'IVA publicado',average_balance:'Saldo promedio',
  portfolio_initial_reported:'Posición inicial publicada',portfolio_final_reported:'Posición final publicada',
  gat_nominal:'GAT nominal',gat_real:'GAT real',other_positions:'Otros productos publicados',
  description_printed:'Descripción publicada',income_groups:'Cobros vinculados',gross:'Interés bruto',
  net:'Interés menos retención',reference_root:'Grupo de referencias',
  interest_reference:'Referencia del interés',withholding_reference:'Referencia del ISR',
  accrual_start:'Inicio del rango remunerado',accrual_end:'Fin del rango remunerado',
  operation_date:'Fecha de operación', posting_date:'Fecha de cargo', effective_date:'Fecha efectiva',
  date:'Fecha', description:'Descripción', amount:'Importe', deposit:'Abono', withdrawal:'Cargo',
  balance:'Saldo', category:'Tipo de movimiento', currency:'Moneda', exchange_rate:'Tipo de cambio',
  reference:'Referencia', period_start:'Inicio del período', period_end:'Fin del período',
  origin_reference:'Referencia publicada en origen',destination_reference:'Referencia publicada en destino',
  page:'Página', line:'Línea', outside_period:'Fuera del período', contracts:'Contratos',
  positions:'Posiciones', portfolio:'Cartera', loans:'Préstamos', fields:'Campos extraídos',
  transfer_candidates:'Transferencias candidatas', aggregate:'Total agregado de control',
  aggregate_isr_basis:'Base observada del ISR global', annex_pages:'Páginas de anexo excluidas',
  issues:'Alertas', detail_issues:'Alertas de detalle', cash_issues:'Alertas de efectivo',
  contract_issues:'Alertas de contratos', document_preview:'Lectura documental', evidence:'Evidencia',
  confidence:'Confianza OCR', page_number:'Página OCR', text:'Texto', unit:'Unidad', value:'Valor', raw_value:'Valor original',
  status:'Estado', periods:'Períodos detectados', account_fingerprint:'Huella de cuenta',
  term_snapshots:'Posiciones a plazo · observaciones documentales',
  renewal_proposals:'Propuestas de reinversión pendientes', investment_summary_observation:'Resumen de inversiones observado',
  as_of:'Fecha del estado', projected_gross:'Interés bruto proyectado', projected_retention:'Retención proyectada',
  projected_net:'Interés neto proyectado', documentary_observation:'Observación documental',
  capital_at_maturity_reported:'Capital al vencimiento publicado', maturity_amount_form:'Forma del capital al vencimiento',
  principal_only:'Solo principal', principal_plus_net:'Principal más interés neto',
  source_document:'Documento de origen', snapshot_key:'Huella de posición',
  document_id:'Huella documental', relationship_fingerprint:'Huella de relación', id:'Identificador',
  evidence_id:'Identificador de evidencia', name:'Campo', operation_kind:'Tipo de operación',
  timezone:'Zona horaria', account:'Cuenta', source_lines:'Líneas de origen',
  principal:'Capital', principal_paid:'Capital pagado', interest_paid:'Interés pagado',
  maturity:'Al vencimiento', rate:'Tasa', start:'Inicio', end:'Fin', quantity:'Cantidad',
  debit:'Cargo', credit:'Abono', investments:'Inversiones', reconciled:'Conciliación',
  cuenta_a_la_vista_remunerada:'Cuenta a la vista remunerada',
  candidate_requires_review:'Candidato pendiente de revisión', interest_received:'Interés cobrado',
  first_period:'Primer período importado', through:'Cierre al', closing:'Saldo de cierre documental',
  pending_origins:'Orígenes pendientes', gaps:'Huecos entre períodos importados',
  devolucion_comision:'Devolución de comisión',
  reverso_interes:'Cancelación de interés',reverso_iva_recibido:'Cancelación de IVA recibido',devolucion_isr:'Devolución de ISR',devolucion_iva_pagado:'Devolución de IVA retenido',
  ordinary_interest:'Interés ordinario',late_interest:'Interés moratorio',ordinary_vat:'IVA ordinario',late_vat:'IVA moratorio',
  retention_isr:'ISR retenido',retention_vat:'IVA retenido',cancellation_links:'Cancelaciones enlazadas',history_checks:'Continuidad y cambios acumulados cotejados',payment_flow_observation:'Pagos informados · bruto y neto de cancelaciones',gross:'Bruto',net:'Neto',indistinguishable:'Bruto y neto coinciden',unexplained:'Sin conciliar',
  iva_recibido:'IVA recibido',iva_pagado:'IVA pagado',recompensa:'Recompensa',
  vat_received:'IVA recibido',vat_paid:'IVA pagado',rewards:'Recompensas',
  withholding_documented:'Retención documentada · cobertura parcial',
  fund_initial_positions:'Fondos · posición anterior observada',fund_final_positions:'Fondos · posición actual observada',
  cobro_valores_sin_desglose:'Cobro de valores · desglose pendiente',security_proceeds:'Cobros de valores sin desglose',
  interest_reported:'Interés informado · sin asignación a cobros',security_receipts:'Cobros pendientes de separar en capital/interés',
  security_initial_positions:'Valores · posición inicial observada',security_final_positions:'Valores · posición final observada',
  security_summary_observation:'Resumen de valores observado',reported_results_observation:'Resultados informativos',
  principal_interest_unallocated:'Capital/interés sin asignación',
  dividends:'Dividendos cobrados',foreign_withholding:'Retención extranjera',income_net_foreign_withholding:'Ingresos menos retención extranjera',
  dividendo_cobrado:'Dividendo cobrado',retencion_extranjera:'Retención extranjera',stock_positions:'Posiciones observadas de acciones/ETF',
  stock_summary_observation:'Resumen bursátil observado',trade_observations:'Operaciones observadas',memo_observations:'Anotaciones Memopost',
  fund_summary_observation:'Resumen de fondos observado',
  loan_snapshots:'Cartera de préstamos · observaciones documentales',arrears_observations:'Atrasos y cobranza observados',
  aportacion:'Aportación',retiro:'Retiro',interes_cobrado:'Interés cobrado',isr_retenido:'ISR retenido',
  transferencia_propia:'Transferencia propia',pendiente:'Origen pendiente',
  capital_externo:'Capital externo confirmado',kind:'Tipo',origin:'Origen',
  cashback_contribution:'Aportación de cashback', own_transfer_in:'Aportación desde cuenta propia',
  own_transfer_out:'Reducción por transferencia propia', isr_withholding:'Retención ISR',
  spei_in:'Entrada SPEI', spei_out:'Salida SPEI', unmapped:'Concepto por clasificar',
  section_missing:'Sección no presente', review_required:'Revisión necesaria',
  arithmetic_included_in_other_charges:'ISR incluido en otros cargos',
  indistinguishable_zero_retention:'Retención cero: base no distinguible',
};
const label = key => Object.hasOwn(labels,key) ? labels[key] : key.replaceAll('_',' ').replace(/^./, c=>c.toUpperCase());
const laneLabel = lane => lane==='debit'?'Cuenta operativa':label(lane);
const value = data => data === null ? 'No publicado / desconocido' : typeof data === 'boolean' ? (data ? 'Sí' : 'No') : Object.hasOwn(labels,data) ? labels[data] : String(data);
function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}
function message(text) { $('notice').textContent = text; }
function connection(ok) {
  $('connection').textContent = ok ? 'Servicio local disponible' : 'Servicio local desconectado';
  $('connection').classList.toggle('offline', !ok);
}
async function api(path, body, raw = false) {
  let response;
  try {
    response = await fetch(path, body === undefined ? {} : {method:'POST',
      headers:{'X-Local-Token':state?.token || '', 'Content-Type':raw?'application/octet-stream':'application/json', ...(raw?{'X-Filename':encodeURIComponent(body.name)}:{})},
      body:raw?body:JSON.stringify(body)});
  } catch (_) { connection(false); throw new Error('El servicio local no responde. Inicia la aplicación y vuelve a abrirla.'); }
  connection(true);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'No se pudo completar la operación');
  return data;
}
async function run(action) {
  if (busy) return;
  busy = true;
  for (const id of ['choose','first-upload','reprocess','review','save-category','prepare','confirm','book-refresh','prepare-plata-credit']) $(id).disabled = true;
  try { await action(); } catch (error) { message(error.message); $('notice').scrollIntoView({block:'center'}); }
  finally {
    busy = false;
    for (const id of ['choose','first-upload','reprocess','review','save-category','prepare','book-refresh','prepare-plata-credit']) $(id).disabled = false;
    $('confirm').disabled = !financialPlan?.can_confirm;
  }
}
function name(key) { return state.catalog.institutions.find(i=>i.key===key)?.name || 'Sin identificar'; }
function periods(doc) { return doc.periods.length ? doc.periods.map(p=>p.join(' → ')).join(' / ') : 'Por identificar'; }
function renderNavigation() {
  $('total').textContent = state.documents.length;
  $('navigation').replaceChildren();
  for (const category of state.catalog.categories) {
    const group = el('details');
    group.open = state.catalog.institutions.some(i=>i.category===category && state.documents.some(d=>d.institution===i.key));
    group.append(el('summary', category));
    const institutions = state.catalog.institutions.filter(i=>i.category===category);
    for (const institution of institutions) {
      const button = el('button', institution.name, 'nav');
      const count = state.documents.filter(d=>d.institution===institution.key).length;
      button.append(el('span', String(count)));
      button.classList.toggle('selected', selected === institution.key);
      button.onclick = () => {selected=institution.key; current=null; showList();};
      group.append(button);
    }
    if (!institutions.length) group.append(el('p', 'Sin instituciones incorporadas', 'subtext nested'));
    $('navigation').append(group);
  }
  $('all').classList.toggle('selected', selected === null);
}
function showList() {
  financialPassword=null;
  $('overview').hidden = false; $('detail').hidden = true;
  $('book').hidden = true; $('book-nav').classList.remove('selected');$('crypto').hidden=true;$('crypto-nav').classList.remove('selected');$('rate-conditions').hidden=true;$('rate-nav').classList.remove('selected');
  $('page-title').textContent = selected ? name(selected) : 'Archivo financiero';
  $('crumb').textContent = selected ? name(selected) : 'Archivo financiero';
  renderNavigation(); renderDocuments();
}
function renderDocuments() {
  const query = $('search').value.toLocaleLowerCase('es');
  const all = state.documents.filter(d=>!selected || d.institution===selected);
  const docs = all.filter(d=>(d.filename+' '+name(d.institution)+' '+(d.products||[]).join(' ')).toLocaleLowerCase('es').includes(query));
  $('stat-docs').textContent = all.length;
  $('stat-pending').textContent = all.filter(d=>d.review!=='reviewed').length;
  $('stat-institutions').textContent = new Set(all.map(d=>d.institution).filter(Boolean)).size;
  $('documents').replaceChildren(); $('empty').hidden = !!docs.length;
  $('empty').querySelector('h2').textContent = query ? 'Sin coincidencias' : 'Empieza con un documento';
  for (const doc of docs) {
    const tr = el('tr'), file = el('td'), button = el('button', doc.filename, 'filename');
    button.onclick = ()=>run(()=>openDocument(doc.id));
    file.append(button, el('span', name(doc.institution)+((doc.products||[]).length?' · '+doc.products.join(' · '):''), 'subtext'));
    const review=el('td'); review.append(el('span', doc.review==='reviewed'?'Revisado':'Por revisar','badge '+doc.review));
    const action = el('td'), open = el('button','Abrir'); open.onclick=button.onclick; action.append(open);
    tr.append(file,el('td',periods(doc)),review,el('td',String(doc.issues)),action); $('documents').append(tr);
  }
}
async function refresh() { state=await api('/api/state'); renderNavigation(); renderDocuments(); }
const hiddenKeys = new Set(['document_id','account_fingerprint','recipient_fingerprint','relationship_fingerprint','evidence_id','lane','institution','ready_to_import','account','transfer_id','id','view_lanes']);
function renderObject(data, container, level=0) {
  if (data===null || typeof data!=='object') {container.append(el('p',value(data))); return;}
  if (Array.isArray(data)) { renderArray(data,container); return; }
  const scalar=el('dl',undefined,'kv');
  for (const [key,val] of Object.entries(data)) {
    if (hiddenKeys.has(key) || (val!==null && typeof val==='object')) continue;
    scalar.append(el('dt',label(key)),el('dd',value(val)));
  }
  if (scalar.children.length) {const box=el('div',undefined,'panel');box.append(scalar);container.append(box);}
  const preferred = ['summary','aggregate','rows','entries','observations','contracts','positions','fields'];
  const keys=Object.keys(data).filter(k=>!hiddenKeys.has(k) && data[k]!==null && typeof data[k]==='object');
  keys.sort((a,b)=>(preferred.includes(a)?preferred.indexOf(a):99)-(preferred.includes(b)?preferred.indexOf(b):99));
  for (const key of keys) {
    const val=data[key];
    if (Array.isArray(val) && !val.length) continue;
    const details=el('details',undefined,'data-section');
    details.open = ['summary','rows','entries','observations','fields','movements','periods','conditions'].includes(key) && level<2;
    details.append(el('summary',label(key)+(Array.isArray(val)?' · '+val.length:'')));
    const content=el('div',undefined,'nested');renderObject(val,content,level+1);details.append(content);container.append(details);
  }
}
function renderArray(data, container) {
  if (!data.length) {container.append(el('p','Sin registros en esta sección.','muted'));return;}
  if (!data.every(v=>v!==null && typeof v==='object' && !Array.isArray(v))) {
    const list=el('ul');for(const item of data)list.append(el('li',typeof item==='object'?JSON.stringify(item):value(item)));container.append(list);return;
  }
  const keys=[...new Set(data.flatMap(Object.keys))].filter(k=>!hiddenKeys.has(k));
  const panel=el('div',undefined,'panel'), scroll=el('div',undefined,'table-scroll'), table=el('table'),head=el('thead'),hr=el('tr'),body=el('tbody');
  keys.forEach(k=>hr.append(el('th',label(k))));head.append(hr);table.append(head,body);scroll.append(table);panel.append(scroll);container.append(panel);
  let page=0;const size=100, pager=el('div',undefined,'pager');panel.append(pager);
  function draw() {
    body.replaceChildren();
    for(const item of data.slice(page*size,(page+1)*size)) {
      const tr=el('tr');for(const key of keys){const v=item[key];const td=el('td');
        if(v && typeof v==='object') {const details=el('details');details.append(el('summary','Ver detalle'));renderObject(v,details,3);td.append(details);}
        else td.textContent=v===undefined?'—':value(v);
        tr.append(td);
      }body.append(tr);
    }
    const prev=el('button','←'),next=el('button','→');prev.disabled=page===0;next.disabled=(page+1)*size>=data.length;
    prev.onclick=()=>{page--;draw();};next.onclick=()=>{page++;draw();};
    pager.replaceChildren(prev,el('span',`${page*size+1}–${Math.min((page+1)*size,data.length)} de ${data.length}`),next);
  }draw();
}
function renderView() {
  const creditDocument=!!current.result.credit_statement;
  $('tab-credit').hidden=!creditDocument;$('tab-debit').hidden=creditDocument;$('tab-investments').hidden=creditDocument;
  for(const view of ['debit','investments','credit']) $('tab-'+view).setAttribute('aria-selected',String(lane===view));
  $('view').replaceChildren();$('alerts').replaceChildren();
  const result=current.result, view=result.views[lane];
  const fondeadoraVault=result.institution==='fondeadora' && lane==='investments';
  $('plata-credit-control').hidden=!creditDocument;
  $('fondeadora-vault-control').hidden=!fondeadoraVault;
  $('prepare').hidden=fondeadoraVault||creditDocument;
  const issues=[...result.issues,...(view?.issues||[])];
  if(issues.length) {
    const alert=el('div',undefined,'alert');alert.append(el('strong','Revisión necesaria'));const ul=el('ul');
    for(const issue of [...new Set(issues)])ul.append(el('li',issue));alert.append(ul);$('alerts').append(alert);
  }
  if(!view) $('view').append(el('p','Completa la identificación para abrir esta vista.','muted'));
  else if(view.status==='not_applicable') $('view').append(el('p','No aplica una cuenta bancaria de débito a esta plataforma.','muted'));
  else if(view.data) {
    const mode=view.mode==='specialized'?'Lector específico':view.mode==='ocr'?'Lectura OCR local':'Lectura documental';
    const text=mode+' · '+(view.reconciled?'Controles del lector sin diferencias detectadas.':'Hay controles pendientes de revisión.');
    $('view').append(el('p',text,'footnote'));
    if(['bingx','pionex'].includes(result.institution)){const details=el('details',undefined,'data-section');details.append(el('summary','Lectura OCR y campos candidatos'));renderObject(view.data,details);$('view').append(details);}
    else renderObject(view.data,$('view'));
  } else $('view').append(el('p','Esta vista no pudo extraerse con el formato disponible. El original está conservado.','muted'));
}
async function openDocument(id) {
  current=await api('/api/documents/'+id);
  heyReinvestmentSelectionVersion++;financialPlanSelectionVersion=heyReinvestmentSelectionVersion;supertasasReinvestmentSelectionVersion++;financialPlanSuperTasasSelectionVersion=supertasasReinvestmentSelectionVersion;
  const result=current.result;
  if(result.credit_statement)lane='credit';else if(['bingx','pionex'].includes(result.institution))lane='investments';else lane='debit';
  $('crypto').hidden=true;$('crypto-nav').classList.remove('selected');
  $('overview').hidden=true;$('book').hidden=true;$('detail').hidden=false;$('notice').textContent='';
  financialPlan=null;financialPassword=null;fondeadoraInvestmentReview=null;fondeadoraReviewSnapshot=null;fondeadoraReviewVersion++;
  plataCreditReviewSnapshot=null;plataCreditReviewVersion++;
  $('financial-plan').hidden=true;$('confirm').hidden=true;$('confirm').disabled=true;
  $('crumb').textContent=name(result.institution);$('detail-institution').textContent=name(result.institution)+(result.portfolio_unit?' · '+result.portfolio_unit:'');
  $('detail-name').textContent=current.filename;
  const item=state.documents.find(d=>d.id===id);$('detail-period').textContent=item?'Período interior: '+periods(item):'';
  $('original').href='/api/documents/'+id+'/original';
  $('resolve').hidden=result.status==='pending_review';
  $('resolve-title').textContent=result.status==='needs_password'?'PDF protegido':'Completar identificación';
  $('resolve-explanation').textContent=result.issues.join(' ');
  $('password-label').hidden=result.status!=='needs_password';$('password').value='';
  $('institution-label').hidden=result.status==='needs_password';
  $('institution').replaceChildren(el('option','Detectar automáticamente'));
  $('institution').firstChild.value='';
  for(const i of state.catalog.institutions){const option=el('option',i.name);option.value=i.key;$('institution').append(option);}
  $('institution').value=result.institution||'';
  $('category').replaceChildren();for(const group of state.catalog.categories){const option=el('option',group);option.value=group;$('category').append(option);}
  $('category').value=state.catalog.institutions.find(i=>i.key===result.institution)?.category||'Por clasificar';
  $('save-category').disabled=!result.institution;
  $('review-state').textContent=current.review==='reviewed'?'Documento marcado como revisado':'Revisión documental pendiente';
  $('review').textContent=current.review==='reviewed'?'Devolver a pendientes':'Marcar como revisado';
  renderView();
  await buildPlataCreditForm();
  buildFondeadoraVaultForm();
  const isCrypto=(['bingx','pionex','wallet'].includes(result.institution)||(!result.institution&&result.format==='image'&&!result.candidates?.length))&&result.format==='image';
  $('financial-import').hidden=isCrypto;$('crypto-review').hidden=!isCrypto;
  if(isCrypto)await showCryptoReview();
  if(result.credit_statement && (result.format==='pdf'||result.format==='image')) {
    const review=readPlataCreditReview();
    const plan=await api('/api/documents/'+id+'/credit-plan',{revision:current.revision,credit_review:review});
    showPlataCreditPlan(plan);
    await renderPlataCreditPaymentLinks();
  } else if(result.institution==='fondeadora' && (result.format==='pdf'||result.format==='image')) {
    const audit=await api('/api/documents/'+id+'/confirmed');
    if(audit.audit_only)showPlan(audit);
    else if(lane==='investments')await requestFinancialPlan(id,current.revision,{revision:current.revision,fondeadora_investment_review:{intent:'investment_statement'}});
    else if(result.format==='pdf')await requestFinancialPlan(id,current.revision);
  } else if(['openbank','mifel','bancoppel','didi','plata','supertasas','hey','kapital','doopla','fintual','yotepresto','cetesdirecto','nu'].includes(result.institution) && (result.format==='pdf'||(result.institution==='bancoppel'&&result.format==='image')))await requestFinancialPlan(id,current.revision);
}
const plataCreditKinds=[['purchase','Compras'],['cash_advance','Disposiciones'],['interest','Intereses'],['fee','Comisiones'],['tax','Impuestos / IVA'],['payment','Pagos'],['refund','Devoluciones'],['reward','Cashback / recompensas'],['other_credit','Otros abonos'],['other_charge','Otros cargos']];
async function buildPlataCreditForm() {
  const host=$('plata-credit-form');host.replaceChildren();if(!current?.result?.credit_statement)return;
  const field=(parent,title,key,type='text')=>{const labelNode=el('label',title),input=el(type==='textarea'?'textarea':'input');if(type!=='textarea')input.type=type;input.dataset.field=key;input.setAttribute('aria-label',title);labelNode.append(input);parent.append(labelNode);return input;};
  const accountInput=field(host,'Alias local estable de esta tarjeta · no escribas el número completo','card_account');accountInput.placeholder='principal o plata-secundaria';accountInput.autocomplete='off';accountInput.maxLength=64;
  const accountList=document.createElement('datalist');accountList.id='plata-credit-account-aliases';accountInput.setAttribute('list',accountList.id);const accountSummary=await api('/api/plata-credit');for(const account of accountSummary.accounts||[]){if(account.card_account)accountList.append(new Option(account.card_account,account.card_account));}host.append(accountList);host.append(el('p','Reutiliza exactamente el mismo alias para los períodos de la misma tarjeta. Usa otro alias para una tarjeta distinta.','muted'));
  const citation=(parent,title,prefix)=>{const group=el('fieldset'),legend=el('legend',title+' · evidencia exacta');group.append(legend);field(group,'Importe Decimal',prefix+'.amount');field(group,'Cita literal',''+prefix+'.quote','textarea');field(group,'Localizador · página N, línea M',prefix+'.locator');parent.append(group);};
  const balances=el('div',undefined,'vault-form');citation(balances,'Saldo anterior','opening_evidence');citation(balances,'Saldo final','closing_evidence');host.append(balances);
  const currency=el('fieldset'),currencyLegend=el('legend','Moneda publicada de la columna de cargos / saldo');currency.append(currencyLegend);const unitLabel=el('label','Unidad revisada'),unit=document.createElement('select');unit.dataset.field='unit';unit.setAttribute('aria-label','Unidad publicada en el estado');for(const [code,title] of [['','Selecciona una unidad'],['MXN','MXN · pesos mexicanos'],['other','Otra moneda / pendiente']])unit.append(new Option(title,code));unitLabel.append(unit);currency.append(unitLabel);field(currency,'Cita literal que identifica la columna MXN','currency_evidence.quote','textarea');field(currency,'Localizador · página N, línea M','currency_evidence.locator');host.append(currency);
  const totals=el('details',undefined,'data-section');totals.append(el('summary','Totales publicados por concepto'));const totalFields=el('div',undefined,'vault-form');for(const [kind,title] of plataCreditKinds)citation(totalFields,title,'totals.'+kind);totals.append(totalFields);host.append(totals);
  const rows=el('div',undefined,'vault-rows');
  const addRow=(preset={})=>{const box=el('fieldset',undefined,'vault-row');box.dataset.creditRow='true';box.append(el('legend','Movimiento de tarjeta'));const kindLabel=el('label','Concepto'),select=el('select');select.dataset.field='kind';select.setAttribute('aria-label','Concepto del movimiento');const unset=el('option','Selecciona el concepto antes de confirmar');unset.value='';select.append(unset);for(const [kind,title] of plataCreditKinds){const option=el('option',title);option.value=kind;select.append(option);}kindLabel.append(select);box.append(kindLabel);field(box,'Fecha de operación','operation_date','date');field(box,'Fecha de aplicación / facturación','posting_date','date');field(box,'Importe Decimal','amount');field(box,'Descripción del movimiento','description');field(box,'Cita literal de la fila','quote','textarea');field(box,'Localizador · página N, línea M','locator');const remove=el('button','Quitar fila','secondary');remove.type='button';remove.onclick=()=>{box.remove();invalidatePlataCreditReview();};box.append(remove);for(const [key,value] of Object.entries(preset)){const input=box.querySelector(`[data-field="${key}"]`);if(input)input.value=String(value);}rows.append(box);};
  for(const row of current.result.views.credit?.data?.rows||[])addRow({kind:row.kind,operation_date:row.operation_date,posting_date:row.posting_date,amount:row.amount,description:row.description,quote:row.quote,locator:`página ${row.page}, línea ${row.line}`});
  if(!rows.children.length)addRow();host.append(rows);const add=el('button','＋ Añadir movimiento');add.type='button';add.onclick=()=>{addRow();invalidatePlataCreditReview();};host.append(add);
  const attest=el('div',undefined,'vault-form');for(const [key,title] of [['ownership_confirmed','Confirmo que la tarjeta es de una cuenta propia'],['complete_review','Revisé todas las páginas e incluí todas las filas']]){const labelNode=el('label',title,'vault-attestation'),check=el('input');check.type='checkbox';check.dataset.field=key;labelNode.prepend(check);attest.append(labelNode);}host.append(attest);
  host.oninput=()=>invalidatePlataCreditReview();host.onchange=()=>invalidatePlataCreditReview();
}
function creditCitation(key) {const host=$('plata-credit-form'),read=name=>host.querySelector(`[data-field="${name}"]`)?.value.trim()||'',match=read(key+'.locator').match(/(?:p[aá]gina\s*)?(\d+)\s*,?\s*(?:l[ií]nea\s*)?(\d+)/i);return {amount:read(key+'.amount'),quote:read(key+'.quote'),page:match?Number(match[1]):0,line:match?Number(match[2]):0};}
function readPlataCreditReview() {
 const host=$('plata-credit-form'),rows=[];
 for(const box of host.querySelectorAll('[data-credit-row="true"]')){const get=k=>box.querySelector(`[data-field="${k}"]`)?.value.trim()||'',loc=get('locator').match(/(?:p[aá]gina\s*)?(\d+)\s*,?\s*(?:l[ií]nea\s*)?(\d+)/i);rows.push({kind:get('kind'),operation_date:get('operation_date'),posting_date:get('posting_date'),amount:get('amount'),description:get('description'),quote:get('quote'),page:loc?Number(loc[1]):0,line:loc?Number(loc[2]):0});}
 const published_totals={};for(const [kind] of plataCreditKinds){const total=creditCitation('totals.'+kind);if(total.amount||total.quote||total.page)published_totals[kind]=total;}
 const ownership_confirmed=!!host.querySelector('[data-field="ownership_confirmed"]')?.checked,complete_review=!!host.querySelector('[data-field="complete_review"]')?.checked,location=key=>{const quote=host.querySelector(`[data-field="${key}.quote"]`)?.value.trim()||'',locator=host.querySelector(`[data-field="${key}.locator"]`)?.value.trim()||'',match=locator.match(/(?:p[aá]gina\s*)?(\d+)\s*,?\s*(?:l[ií]nea\s*)?(\d+)/i);return {quote,page:match?Number(match[1]):0,line:match?Number(match[2]):0};};
 const opening=creditCitation('opening_evidence'),closing=creditCitation('closing_evidence'),unit=host.querySelector('[data-field="unit"]')?.value||'',card_account=host.querySelector('[data-field="card_account"]')?.value.trim()||'';return {intent:'plata_credit_statement',card_account,unit,currency_evidence:location('currency_evidence'),opening_balance:opening.amount,opening_evidence:opening,closing_balance:closing.amount,closing_evidence:closing,published_totals,rows,ownership_confirmed,complete_review};
}
function invalidatePlataCreditReview() {plataCreditReviewVersion++;plataCreditReviewSnapshot=null;if(financialPlan?.product==='Plata Crédito'){financialPlan=null;$('confirm').hidden=true;$('confirm').disabled=true;message('Cambió la revisión de Plata Crédito. Prepara el plan otra vez antes de confirmar.');}}
function showPlataCreditPlan(plan) {financialPlan=plan;const panel=$('financial-plan');panel.hidden=false;panel.replaceChildren();panel.append(el('h2',plan.status==='imported'?'Tarjeta importada':plan.can_confirm?'Revisión lista para confirmar':'Revisión de tarjeta pendiente'));if(plan.issues?.length){const alert=el('div',undefined,'alert'),list=el('ul');for(const issue of plan.issues)list.append(el('li',issue));alert.append(list);panel.append(alert);}renderObject({card_account:plan.card_account,period_start:plan.period_start,period_end:plan.period_end,opening_balance:plan.opening_balance,closing_balance:plan.closing_balance,movements:plan.movements},panel);$('confirm').hidden=!plan.can_confirm;$('confirm').disabled=!plan.can_confirm;}
async function preparePlataCredit() {const id=current.id,revision=current.revision,version=plataCreditReviewVersion,review=readPlataCreditReview(),snapshot=JSON.stringify(review),plan=await api('/api/documents/'+id+'/credit-plan',{revision,credit_review:review});if(current?.id!==id||current?.revision!==revision||version!==plataCreditReviewVersion||snapshot!==JSON.stringify(readPlataCreditReview())){message('La revisión cambió durante la petición; se descartó la respuesta obsoleta.');return;}plataCreditReviewSnapshot=snapshot;showPlataCreditPlan(plan);}
function invalidatePlataPaymentPlan(){plataPaymentVersion++;plataPaymentPlan=null;plataPaymentSnapshot=null;$('plata-credit-payment-plan').hidden=true;}
async function renderPlataCreditPaymentLinks(){
 const host=$('plata-credit-payment-form'),planHost=$('plata-credit-payment-plan');host.replaceChildren();planHost.hidden=true;plataPaymentPlan=null;plataPaymentSnapshot=null;
 const data=await api('/api/plata-credit/payments');
 for(const link of data.links||[]){
   const section=el('section',undefined,'alert'),title=link.status==='linked'?'Pago vinculado y vigente':'Vínculo pendiente de revisar';
   section.append(el('h4',title));
   if(link.pending_reason)section.append(el('p',link.pending_reason));
   const linkedCash=link.cash_withdrawals||[link.cash_withdrawal].filter(Boolean);
   const linkedPayments=link.payments||[link.payment].filter(Boolean);
   renderObject({payments:linkedPayments,cash_withdrawals:linkedCash,status:link.status,plan_hash:link.plan_hash},section);
   for(const [index,payment] of linkedPayments.entries())if(payment?.document_id){const open=el('button','Abrir estado de tarjeta '+(index+1),'secondary');open.type='button';open.onclick=()=>run(()=>openDocument(payment.document_id));section.append(open);}
   for(const [index,cashItem] of linkedCash.entries())if(cashItem?.evidence?.document_id){const open=el('button','Abrir evidencia bancaria '+(index+1),'secondary');open.type='button';open.onclick=()=>run(()=>openDocument(cashItem.evidence.document_id));section.append(open);}
   host.append(section);
 }
 if(!data.payments.length){host.append(el('p',data.links?.length?'No hay pagos nuevos para vincular.':'No hay pagos de tarjeta importados pendientes de vincular.','muted'));return;}
 const paymentLabel=p=>`${p.card_account||'tarjeta previa'} · ${p.posting_date} · ${p.amount} MXN · ${p.description} · ${p.evidence.locator}`;
 const cashLabel=c=>`${c.effective_date} · ${c.amount} ${c.unit} · ${c.account} · ${c.description} · ${c.evidence.locator}`;
 const paymentSelect=document.createElement('select');paymentSelect.multiple=true;paymentSelect.size=Math.min(5,Math.max(2,data.payments.length));paymentSelect.setAttribute('aria-label','Pagos de tarjeta');for(const p of data.payments)paymentSelect.append(new Option(paymentLabel(p),p.id));
 const cashSelect=document.createElement('select');cashSelect.multiple=true;cashSelect.size=Math.min(6,Math.max(2,data.cash_withdrawals.length));cashSelect.setAttribute('aria-label','Retiros bancarios del pago');for(const c of data.cash_withdrawals)cashSelect.append(new Option(cashLabel(c),c.id));
 const pLabel=el('label','Pagos de tarjeta seleccionados · fecha aplicada, importe y evidencia'),cLabel=el('label','Retiros bancarios seleccionados · la suma debe igualar los pagos');cLabel.append(cashSelect,el('span','Puedes elegir varios retiros. Cada movimiento se bloquea contra reutilización.','footnote'));pLabel.append(paymentSelect,el('span','Selecciona uno o varios movimientos del mismo estado.','footnote'));host.append(pLabel,cLabel);
 const ownershipLabel=el('label','Confirmo que la tarjeta y las cuentas bancarias seleccionadas son propias; revisé todos los originales','vault-attestation'),ownership=document.createElement('input');ownership.type='checkbox';ownershipLabel.prepend(ownership);host.append(ownershipLabel);
 const relationLabel=el('label','Confirmo que los retiros seleccionados pagaron los movimientos seleccionados, según todos los originales','vault-attestation'),relation=document.createElement('input');relation.type='checkbox';relationLabel.prepend(relation);host.append(relationLabel);
 const pair=()=>JSON.stringify({payment_ids:[...paymentSelect.selectedOptions].map(option=>option.value).sort(),cash_movement_ids:[...cashSelect.selectedOptions].map(option=>option.value).sort(),ownership_confirmed:ownership.checked,relationship_confirmed:relation.checked});
 paymentSelect.onchange=cashSelect.onchange=ownership.onchange=relation.onchange=()=>invalidatePlataPaymentPlan();
 const prepare=el('button','Preparar vínculo de pagos','primary');prepare.type='button';prepare.onclick=()=>run(async()=>{const id=current?.id,version=plataPaymentVersion,snapshot=pair(),payload=JSON.parse(snapshot);if(!payload.payment_ids.length||!payload.cash_movement_ids.length)throw new Error('Selecciona uno o más pagos de tarjeta y retiros.');const plan=await api('/api/plata-credit/payment-plan',payload);if(current?.id!==id||version!==plataPaymentVersion||snapshot!==pair()){message('La selección cambió durante la petición; se descartó la respuesta.');return;}plataPaymentPlan=plan;plataPaymentSnapshot=snapshot;planHost.replaceChildren(el('h4',plan.can_confirm?'Revisa el vínculo propuesto':'Vínculo pendiente'));renderObject(plan,planHost);const cash=plan.cash_withdrawals||[plan.cash_withdrawal].filter(Boolean),payments=plan.payments||[plan.payment].filter(Boolean);for(const [title,documentId] of [...payments.map((item,index)=>['Abrir estado de tarjeta '+(index+1),item.document_id]),...cash.map((item,index)=>['Abrir evidencia bancaria '+(index+1),item.evidence?.document_id])])if(documentId){const open=el('button',title,'secondary');open.type='button';open.onclick=()=>run(()=>openDocument(documentId));planHost.append(open);}if(plan.can_confirm){const confirm=el('button','Confirmar vínculo de pagos','primary');confirm.type='button';confirm.onclick=()=>run(async()=>{if(!plataPaymentPlan||plataPaymentSnapshot!==pair())throw new Error('Cambió la selección; prepara el vínculo otra vez.');const result=await api('/api/plata-credit/payment-confirm',{...JSON.parse(plataPaymentSnapshot),plan_hash:plataPaymentPlan.plan_hash});plataPaymentPlan=result;message('Los pagos quedaron vinculados solo como evidencia; los saldos no se modificaron.');await renderPlataCreditPaymentLinks();});planHost.append(confirm);}planHost.hidden=false;});
 host.append(prepare);
 if(!data.cash_withdrawals.length)host.append(el('p','No hay retiros MXN importados para revisar. Importa primero el estado de la cuenta que pagó la tarjeta.','footnote'));
}
function buildFondeadoraVaultForm() {
  const host=$('fondeadora-vault-form');host.replaceChildren();
  if(current?.result?.institution!=='fondeadora')return;
  const field=(parent,title,key,type='text')=>{
    const wrap=el('label',title),input=el(type==='textarea'?'textarea':'input');
    if(type!=='textarea')input.type=type;
    input.dataset.field=key;input.setAttribute('aria-label',title);wrap.append(input);parent.append(wrap);return input;
  };
  const root=el('div',undefined,'vault-form');
  field(root,'Nombre exacto del producto publicado','product_name');
  field(root,'Referencia de cuenta/producto publicada','account_reference');
  const period=el('fieldset'),legend=el('legend','Período publicado');period.append(legend);
  field(period,'Desde','period_start','date');field(period,'Hasta','period_end','date');root.append(period);
  const nested=current.result.views?.investments?.data?.document_preview||current.result.views?.investments?.data||{};
  for(const [key,title] of [['opening','Saldo inicial'],['closing','Saldo final'],['interest_total','Rendimiento bruto total'],['withholding_total','ISR retenido total']]){
    const group=el('fieldset'),caption=el('legend',title+' · importe y evidencia');group.append(caption);
    field(group,'Importe Decimal',''+key+'.amount');field(group,'Cita literal del original',''+key+'.quote','textarea');field(group,'Localizador · página N, línea M',''+key+'.locator');root.append(group);
  }
  const rows=el('div',undefined,'vault-rows');rows.id='fondeadora-vault-rows';
  const addRow=()=>{
    const box=el('fieldset',undefined,'vault-row'),caption=el('legend','Movimiento del producto');box.append(caption);
    const kindWrap=el('label','Concepto publicado'),kind=el('select');kind.dataset.field='kind';kind.setAttribute('aria-label','Concepto publicado');
    for(const [v,t] of [['principal_in','Capital aportado/depositado'],['principal_out','Capital retirado'],['interest','Rendimiento bruto'],['withholding','ISR retenido']]){const option=el('option',t);option.value=v;kind.append(option);}kindWrap.append(kind);box.append(kindWrap);
    field(box,'Fecha efectiva publicada','effective_date','date');field(box,'Importe Decimal','amount');field(box,'Cita literal de la fila','quote','textarea');field(box,'Localizador · página N, línea M','locator');
    const remove=el('button','Quitar fila','secondary');remove.type='button';remove.classList.add('vault-remove-row');remove.onclick=()=>{box.remove();invalidateVaultReview();};box.append(remove);
    box.dataset.row='true';rows.append(box);
  };
  root.append(rows);const add=el('button','＋ Añadir fila documentada');add.type='button';add.id='fondeadora-vault-add-row';add.onclick=()=>{addRow();invalidateVaultReview();};root.append(add);
  const owned=el('label','Declaro que el producto pertenece a una cuenta propia','vault-attestation');const own=el('input');own.type='checkbox';own.dataset.field='ownership_confirmed';owned.prepend(own);root.append(owned);
  const complete=el('label','Revisé el original completo e incluí todas las filas monetarias del producto/período','vault-attestation');const all=el('input');all.type='checkbox';all.dataset.field='complete_review';complete.prepend(all);root.append(complete);
  host.append(root);addRow();
  if(nested.period_start)host.querySelector('[data-field="period_start"]').value=String(nested.period_start);
  if(nested.period_end)host.querySelector('[data-field="period_end"]').value=String(nested.period_end);
  host.oninput=()=>invalidateVaultReview();host.onchange=()=>invalidateVaultReview();
}
function invalidateVaultReview() {
  fondeadoraReviewVersion++;fondeadoraInvestmentReview=null;fondeadoraReviewSnapshot=null;
  if(financialPlan?.product==='Bóveda/Apartados')financialPlan=null;
  $('confirm').hidden=true;$('confirm').disabled=true;
  if(!$('financial-plan').hidden)message('Cambió la revisión de Bóveda/Apartados. Prepara otra vez el plan antes de confirmar.');
}
function readFondeadoraVaultReview() {
  const host=$('fondeadora-vault-form'),get=k=>host.querySelector(`[data-field="${k}"]`);
  const evidence=key=>({amount:get(key+'.amount')?.value.trim()||'',quote:get(key+'.quote')?.value.trim()||'',locator:get(key+'.locator')?.value.trim()||''});
  const rows=[...host.querySelectorAll('[data-row="true"]')].map(row=>Object.fromEntries(['kind','effective_date','amount','quote','locator'].map(k=>[k,row.querySelector(`[data-field="${k}"]`).value.trim()])));
  return {intent:'investment_statement',product_name:get('product_name')?.value.trim()||'',account_reference:get('account_reference')?.value.trim()||'',period_start:get('period_start')?.value||'',period_end:get('period_end')?.value||'',ownership_confirmed:!!get('ownership_confirmed')?.checked,complete_review:!!get('complete_review')?.checked,opening:evidence('opening'),closing:evidence('closing'),interest_total:evidence('interest_total'),withholding_total:evidence('withholding_total'),rows};
}
$('all').onclick=()=>{selected=null;current=null;showList();};
$('back').onclick=()=>{current=null;showList();};
$('search').oninput=renderDocuments;
for(const id of ['choose','first-upload']) $(id).onclick=()=>$('file').click();
$('file').onchange=()=>run(async()=>{
  const files=[...$('file').files];if(!files.length)return;
  $('batch-result').hidden=true;$('batch-result').replaceChildren();
  const results=[];
  for(let index=0;index<files.length;index++){
    const file=files[index];
    if(file.size>32*1024*1024){results.push({file,ok:false,error:'Supera 32 MiB.'});continue;}
    message(`Guardando ${index+1} de ${files.length}: ${file.name}… Conserva esta ventana abierta.`);
    try{results.push({file,ok:true,doc:await api('/api/upload',file,true)});}
    catch(error){results.push({file,ok:false,error:error.message});}
  }
  $('file').value='';selected=null;
  let refreshError=null;
  try{await refresh();}catch(error){refreshError=error;}
  showList();
  if(files.length===1&&results[0].ok&&!refreshError){
    const {doc}=results[0];await openDocument(doc.id);
    message(doc.duplicate?'Este archivo ya estaba guardado. Se abrió su registro original.':'Documento guardado y procesado. Revisa sus dos vistas.');return;
  }
  const added=results.filter(row=>row.ok&&!row.doc.duplicate).length;
  const duplicates=results.filter(row=>row.ok&&row.doc.duplicate).length;
  const failed=results.filter(row=>!row.ok).length;
  const box=$('batch-result'),heading=el('h2',`Carga terminada: ${added} nuevos, ${duplicates} repetidos, ${failed} pendientes`);
  const list=el('ul');
  for(const row of results){
    const item=el('li');
    if(row.ok){const open=el('button',row.file.name,'filename');open.onclick=()=>run(()=>openDocument(row.doc.id));item.append(open,el('span',row.doc.duplicate?' · ya estaba guardado':' · guardado'));}
    else item.append(el('span',row.file.name+' · '+row.error,'alert'));
    list.append(item);
  }
  box.replaceChildren(heading,list);box.hidden=false;
  message(refreshError
    ? `Carga terminada, pero no se pudo actualizar la bandeja. Se conserva el resultado por archivo; vuelve a actualizar cuando el servicio responda. ${added} nuevos; ${duplicates} ya guardados; ${failed} pendientes.`
    : `Carga múltiple completa. ${added} nuevos; ${duplicates} ya guardados; ${failed} pendientes. Los archivos procesados se organizaron por institución y período.`);
});
for(const view of ['debit','investments']) $('tab-'+view).onclick=()=>{lane=view;if(current?.result?.institution==='fondeadora'){financialPlan=null;$('financial-plan').hidden=true;$('confirm').hidden=true;$('confirm').disabled=true;}renderView();};
$('tab-credit').onclick=()=>{lane='credit';renderView();};
$('prepare-plata-credit').onclick=()=>run(preparePlataCredit);
$('prepare-fondeadora-vault').onclick=()=>run(async()=>{
  if(current?.result?.institution!=='fondeadora'||lane!=='investments')throw new Error('Abre la vista de inversiones de un documento Fondeadora.');
  const documentId=current.id,revision=current.revision,version=fondeadoraReviewVersion,review=readFondeadoraVaultReview();
  const response=await api('/api/documents/'+documentId+'/plan',{revision,fondeadora_investment_review:review});
  if(current?.id!==documentId||current?.revision!==revision||version!==fondeadoraReviewVersion){message('El documento o la revisión cambió durante la respuesta; se descartó el plan.');return;}
  fondeadoraInvestmentReview=review;fondeadoraReviewSnapshot=JSON.stringify(review);showPlan(response);
});
$('reprocess').onclick=()=>run(async()=>{
  const password=$('password').value;$('password').value='';
  const doc=await api('/api/documents/'+current.id+'/reprocess',{revision:current.revision,institution:$('institution').value,password});
  await refresh();await openDocument(doc.id);
});
$('review').onclick=()=>run(async()=>{
  const doc=await api('/api/documents/'+current.id+'/review',{revision:current.revision,decision:current.review==='reviewed'?'pending':'reviewed'});
  await refresh();await openDocument(doc.id);
});
$('save-category').onclick=()=>run(async()=>{
  if(!current.result.institution)throw new Error('Primero identifica la institución.');
  await api('/api/group',{institution:current.result.institution,category:$('category').value});await refresh();message('Categoría guardada.');
});
function showPlan(plan) {
  financialPlan=plan;financialPlanSelectionVersion=heyReinvestmentSelectionVersion;
  financialPlanSuperTasasSelectionVersion=supertasasReinvestmentSelectionVersion;
  const panel=$('financial-plan');panel.hidden=false;panel.replaceChildren();
  panel.append(el('h2',plan.status==='imported'?'Importación confirmada':plan.can_confirm?'Plan listo para confirmar':'Plan pendiente de resolver'));
  if(plan.documentary_summaries?.length) {
    const snapshot=el('section',undefined,'panel');
    snapshot.append(el('h3','Cifras del estado · '+(plan.status==='imported'?'registradas':'sin confirmar')));
    const explanation=plan.status==='imported'
      ? 'Valores publicados en el documento de origen del lote confirmado.'
      : plan.can_confirm ? 'Valores conciliados, aún no incorporados al libro hasta confirmar el plan.'
      : 'Valores publicados, no incorporados al libro porque la conciliación está pendiente.';
    snapshot.append(el('p',explanation,'footnote'));
    const cards=el('div',undefined,'dashboard-cards');
    for(const item of plan.documentary_summaries) {
      const card=el('article',undefined,'dashboard-currency');
      card.append(el('h2',item.product));
      card.append(el('p',item.period,'footnote'));
      const metrics=el('dl',undefined,'dashboard-metrics');
      const metric=(title,shown)=>{const row=el('div');row.append(el('dt',title),el('dd',shown));metrics.append(row);};
      const moneyShown=amount=>amount===null||amount===undefined?'No publicado o ambiguo':amount+' MXN';
      metric('Saldo inicial',moneyShown(item.opening_balance_reported));
      metric('Saldo al corte',moneyShown(item.closing_balance_reported));
      metric('Rendimiento bruto',moneyShown(item.gross_income_reported));
      metric('Tasa bruta anual',item.annual_rate_reported===null||item.annual_rate_reported===undefined?'No publicada o ambigua':item.annual_rate_reported+'%');
      metric('ISR retenido',moneyShown(item.isr_withheld_reported));
      card.append(metrics,el('p','Pendiente de conciliación · '+item.evidence_locator,'footnote'));
      cards.append(card);
    }
    snapshot.append(cards);panel.append(snapshot);
  }
  for(const issue of plan.issues)panel.append(el('p',issue,'alert'));
  for(const warning of plan.warnings)panel.append(el('p',warning,'footnote'));
  if(plan.ocr_evidence) {
    const evidence=el('details',undefined,'data-section');
    evidence.append(el('summary','Consultar evidencia OCR del original'));
    evidence.append(el('p',`Original ${plan.ocr_evidence.original_id} · ${plan.ocr_evidence.image_format||'imagen'} · ${plan.ocr_evidence.page_count||1} páginas · OCR ${plan.ocr_evidence.languages||'sin idioma declarado'}`,'footnote'));
    renderObject({lines:plan.ocr_evidence.lines},evidence);
    if((plan.ocr_evidence.image_format||'').toUpperCase()==='TIFF'&&(plan.ocr_evidence.page_count||1)>1) {
      const pages=el('div',undefined,'ocr-pages');
      for(let page=1;page<=plan.ocr_evidence.page_count;page++) {
        const link=el('a','Ver página '+page);link.href='/api/documents/'+plan.document_id+'/image/page/'+page;link.target='_blank';link.rel='noopener noreferrer';link.className='button ocr-page-link';
        pages.append(link);
      }
      evidence.append(pages);
      const original=el('a','Descargar TIFF original');original.href='/api/documents/'+plan.document_id+'/original';original.className='button';
      evidence.append(original);
    } else {
      const original=el('a','Abrir imagen original');original.href='/api/documents/'+plan.document_id+'/image';original.target='_blank';original.rel='noopener noreferrer';original.className='button';
      evidence.append(original);
    }
    panel.append(evidence);
  }
  if(plan.summary_ocr_evidence?.length) {
    const summary=el('details',undefined,'data-section');
    summary.append(el('summary','Consultar líneas OCR del resumen BanCoppel'));
    renderObject({lines:plan.summary_ocr_evidence},summary);panel.append(summary);
  }
  if(plan.audit_only) {
    panel.append(el('p','Vista de solo lectura del lote confirmado. La auditoría conserva los planes, evidencias y hashes de cada componente.','footnote'));
    const audit=el('details',undefined,'data-section');audit.open=true;audit.append(el('summary','Consultar planes confirmados, evidencias y hashes'));
    renderObject({plan_hash:plan.plan_hash,source_revision:plan.source_revision,components:plan.components||[],vault_products:plan.vault_products||[]},audit);
    panel.append(audit);
  }
  if(plan.password_required) {
    financialPassword=null;
    const group=el('div'), caption=el('label','Contraseña para releer el PDF protegido');
    const input=el('input');input.type='password';input.autocomplete='off';
    input.setAttribute('aria-label','Contraseña para el plan financiero');caption.append(input);
    const unlock=el('button','Desbloquear plan');
    unlock.onclick=()=>run(async()=>{
      financialPassword=input.value;input.value='';
      try {await requestFinancialPlan(current.id,plan.revision,{revision:plan.revision,password:financialPassword});}
      catch(error) {financialPassword=null;throw error;}
    });
    group.append(caption,unlock,el('p','Solo se mantiene en memoria durante esta revisión; no se guarda en el plan ni en la base de datos.','footnote'));panel.append(group);
  }
  if(plan.status==='imported')financialPassword=null;
  if(plan.cash_opening_confirmation_required && plan.cash_opening_candidate!==null) {
    const group=el('div'),caption=el('label');const check=el('input');check.type='checkbox';caption.className='opening-review';
    check.setAttribute('aria-label','Apertura de efectivo verificada con mis fuentes');
    caption.append(check,el('span',` Verifiqué con mis fuentes la apertura de efectivo de ${plan.cash_opening_candidate} MXN. Es un candidato aritmético; no está publicado en el estado.`));
    const apply=el('button','Acreditar apertura de efectivo');apply.onclick=()=>run(async()=>{
      if(!check.checked)throw new Error('El documento queda pendiente hasta acreditar la apertura de efectivo.');
      await requestFinancialPlan(current.id,plan.revision,{revision:plan.revision,
        cash_opening_confirmation:plan.cash_opening_candidate,operation_review:plan.operation_review||null,currency_confirmation:plan.currency_confirmation||null,password:financialPassword});
    });group.append(caption,apply);panel.append(group);
  }
  if(plan.cash_opening_source)panel.append(el('p',plan.cash_opening_source==='user_review'?
    'Apertura de efectivo acreditada expresamente por el usuario.':'Apertura de efectivo enlazada al cierre contiguo confirmado.','footnote'));
  if(plan.currency_confirmation_required) {
    const group=el('div');const caption=el('label','Moneda revisada del estado');
    const select=el('select');select.setAttribute('aria-label','Moneda revisada del estado');
    for(const [code,text] of [['','Seleccionar'],['MXN','Pesos mexicanos (MXN)'],['unknown','Otra moneda / no puedo confirmarla']]) {
      const option=el('option',text);option.value=code;select.append(option);
    }
    caption.append(select);const apply=el('button','Aplicar revisión de moneda');
    apply.onclick=()=>run(async()=>{
      if(select.value!=='MXN')throw new Error('El documento queda pendiente hasta acreditar una moneda admitida.');
      await requestFinancialPlan(current.id,plan.revision,{revision:plan.revision,currency_confirmation:'MXN',cash_opening_confirmation:plan.cash_opening_confirmation||null,operation_review:plan.operation_review||null,password:financialPassword});
    });
    group.append(caption,apply);panel.append(group);
  }
  if(plan.nu_buckets?.length && (plan.nu_review_required||plan.operation_review?.nu) && plan.status!=='imported') {
    const form=el('div',undefined,'panel resolution');form.append(el('h2','Acreditar distribución Nu por producto'));
    form.append(el('p','El estado publica totales globales. Verifica con fuentes adicionales las aperturas y la distribución del interés e ISR: no son saldos individuales por Cajita ni pagos diarios. Usa 0 solo si lo acreditaste.','footnote'));
    const controls={};let aggregateBox;
    for(const bucket of plan.nu_buckets) {
      const box=el('fieldset');box.append(el('legend',bucket.label));
      if(bucket.key==='investments')aggregateBox=box;
      box.append(el('p',`Cierre publicado: ${bucket.final} MXN · Cambio por filas, sin interés/ISR global: ${bucket.changes_without_income} MXN`,'footnote'));
      controls[bucket.key]={};
      for(const [key,title] of [['initial','Saldo inicial acreditado'],['gross_interest','Interés bruto acreditado'],['withholding','ISR retenido acreditado']]) {
        const caption=el('label',title),input=el('input');input.type='text';input.inputMode='decimal';
        input.setAttribute('aria-label',title+' '+bucket.label);
        input.value=plan.operation_review?.nu?.buckets?.[bucket.key]?.[key]??(key==='initial'?bucket.previous_initial??'':'');
        controls[bucket.key][key]=input;caption.append(input);box.append(caption);
      }
      if(bucket.previous_initial!==null)box.append(el('p','Apertura enlazada al cierre contiguo confirmado: '+bucket.previous_initial+' MXN.','footnote'));
      form.append(box);
    }
    const modeLabel=el('label',undefined,'opening-review'),mode=el('input');mode.type='checkbox';mode.checked=!!plan.operation_review?.nu?.cajitas;
    modeLabel.append(mode,el('span','Acreditar cada Cajita por separado, sin registrar también el agregado.'));form.append(modeLabel);
    const individual=el('div'),entries=[];
    individual.append(el('p','Incluye las Cajitas sin movimientos y las históricas cerradas con cero acreditado. Los nombres no se fusionan automáticamente. Los totales se verifican en la aplicación.','footnote'));
    function addCajita(data={}) {
      const box=el('fieldset');box.append(el('legend','Cajita individual'));const fields={};
      for(const [key,title] of [['name','Nombre de Cajita'],['initial','Saldo inicial'],['final','Saldo final'],['gross_interest','Interés bruto'],['withholding','ISR retenido']]) {
        const caption=el('label',title),input=el('input');input.type='text';input.value=data[key]??'';input.setAttribute('aria-label',title+' individual');
        if(key!=='name')input.inputMode='decimal';fields[key]=input;caption.append(input);box.append(caption);
      }
      const entry={box,fields,active:true},remove=el('button','Quitar Cajita');remove.onclick=()=>{entry.active=false;box.remove();};box.append(remove);entries.push(entry);individual.append(box);
    }
    for(const row of plan.operation_review?.nu?.cajitas||plan.nu_cajita_candidates.map(name=>({name})))addCajita(row);
    const add=el('button','Añadir Cajita sin movimientos');add.onclick=()=>addCajita();individual.append(add);form.append(individual);
    function changeMode(){individual.hidden=!mode.checked;if(aggregateBox)aggregateBox.hidden=mode.checked;}
    mode.onchange=changeMode;changeMode();
    const caption=el('label',undefined,'opening-review'),check=el('input');check.type='checkbox';
    caption.append(check,el('span','Verifiqué con mis fuentes las aperturas y esta distribución por producto.'));form.append(caption);
    const apply=el('button','Aplicar revisión Nu');apply.onclick=()=>run(async()=>{
      if(!check.checked)throw new Error('Acredita el desglose Nu con tus fuentes antes de aplicarlo.');
      const buckets={};
      for(const [bucket,fields] of Object.entries(controls)){
        if(bucket==='investments'&&mode.checked)continue;
        buckets[bucket]={};for(const [key,input] of Object.entries(fields)){
          const amount=input.value.trim();if(!/^[0-9]+(?:\.[0-9]+)?$/.test(amount))throw new Error('Completa cada importe Nu con punto decimal y sin signos.');
          buckets[bucket][key]=amount;
        }
      }
      const nu={document_id:current.id,revision:plan.revision,buckets};
      if(mode.checked){
        nu.cajitas=[];for(const entry of entries.filter(e=>e.active)){
          const row={};for(const [key,input] of Object.entries(entry.fields)){
            const val=input.value.trim();if(key!=='name'&&!/^[0-9]+(?:\.[0-9]+)?$/.test(val))throw new Error('Completa los importes de cada Cajita con punto decimal.');
            if(key==='name'&&!val)throw new Error('Identifica cada Cajita.');row[key]=val;
          }nu.cajitas.push(row);
        }
      }
      await requestFinancialPlan(current.id,plan.revision,{revision:plan.revision,password:financialPassword,
        currency_confirmation:plan.currency_confirmation||null,operation_review:{nu}});
    });form.append(apply);panel.append(form);
  }
  if(plan.review_rows?.length) {
    const form=el('div',undefined,'panel resolution');form.append(el('h2','Completar desglose de operaciones'));
    form.append(el('p','Verifica cada componente con tus fuentes. No se reparten totales mensuales por porcentaje. Las cancelaciones requieren elegir su original; no se borrarán operaciones.','footnote'));
    const entries=[];
    for(const row of plan.review_rows) {
      const box=el('fieldset');box.append(el('legend',`${row.date} · ${row.description} · ${row.reference} · ${row.total} MXN`));
      const controls={};
      if(row.type==='cancellations') {
        const select=el('select');select.setAttribute('aria-label','Original de cancelación '+row.id);
        const empty=el('option','Seleccionar original');empty.value='';select.append(empty);
        for(const original of row.candidates) {
          const option=el('option',`${original.date} · ${original.reference} · ${original.total} MXN · ${original.document_id.slice(0,10)}`);
          option.value=original.id;select.append(option);
        }
        if(!row.candidates.length)box.append(el('p','No hay un original compatible disponible. Incorpora el documento original o revisa referencia, fecha e importe.','alert'));
        box.append(select);controls.original=select;
        if(row.loans?.length) {
          const caption=el('label','Préstamo cancelado acreditado'),loanSelect=el('select');
          const emptyLoan=el('option','Seleccionar préstamo');emptyLoan.value='';loanSelect.append(emptyLoan);
          for(const loan of row.loans) {const option=el('option',`${loan.id} · ${loan.status}`);option.value=loan.id;loanSelect.append(option);}
          caption.append(loanSelect);box.append(caption);controls.loan_id=loanSelect;
        }
      } else {
        if(row.type==='payments') {
          const caption=el('label','Préstamo acreditado');const select=el('select');
          const empty=el('option','Seleccionar préstamo');empty.value='';select.append(empty);
          for(const loan of row.loans) {const option=el('option',`${loan.id} · ${loan.status}`);option.value=loan.id;select.append(option);}
          select.value=row.loan_id||'';caption.append(select);box.append(caption);controls.loan_id=select;
        }
        for(const field of row.fields) {
          const caption=el('label',label(field)),input=el('input');input.type='text';input.inputMode='decimal';
          input.setAttribute('aria-label',label(field)+' '+row.id);input.value=row.values?.[field]??'';
          caption.append(input);box.append(caption);controls[field]=input;
        }
      }
      entries.push({row,controls});form.append(box);
    }
    const caption=el('label',undefined,'opening-review'),checked=el('input');checked.type='checkbox';
    caption.append(checked,el('span','Verifiqué estos desgloses y originales con mis fuentes.'));form.append(caption);
    const apply=el('button','Aplicar revisión de operaciones');apply.onclick=()=>run(async()=>{
      if(!checked.checked)throw new Error('Verifica los desgloses y originales antes de aplicar.');
      const review=JSON.parse(JSON.stringify(plan.operation_review||{payments:{},retentions:{},cancellations:{}}));
      for(const {row,controls} of entries) {
        review[row.type] ||= {};
        if(row.type==='cancellations') {
          if(!controls.original.value)throw new Error('Selecciona el original de cada cancelación.');
          if(controls.loan_id && !controls.loan_id.value)throw new Error('Acredita el préstamo de la cancelación.');
          review.cancellations[row.id]=controls.loan_id?{original_event_id:controls.original.value,loan_id:controls.loan_id.value}:controls.original.value;
        } else {
          const values={};for(const field of row.fields) {
            if(!/^(?:[0-9]+)(?:\.[0-9]+)?$/.test(controls[field].value.trim()))throw new Error('Indica cada componente con punto decimal; usa 0 solo si lo acreditaste.');
            values[field]=controls[field].value.trim();
          }
          if(controls.loan_id)values.loan_id=controls.loan_id.value;
          review[row.type][row.id]=values;
        }
      }
      await requestFinancialPlan(current.id,plan.revision,{revision:plan.revision,operation_review:review,
        cash_opening_confirmation:plan.cash_opening_confirmation||null,currency_confirmation:plan.currency_confirmation||null,password:financialPassword});
    });form.append(apply);panel.append(form);
  }
  if(plan.currency_source==='user_review')panel.append(el('p','Moneda del plan: MXN, indicada expresamente por el usuario.','footnote'));
  if(plan.status!=='imported' && plan.renewal_proposals?.length) {
    const group=el('div',undefined,'panel resolution');group.append(el('h2','Revisión de renovación Hey'));
    group.append(el('p','Cada propuesta reúne cuatro filas del mismo día: devolución de principal, interés pagado, ISR retenido y nueva apertura. Solo se ofrece confirmar si principal + interés - ISR coincide exactamente con la nueva apertura. La confirmación enlaza únicamente ambos principales; interés cobrado e ISR permanecen como movimientos separados.','footnote'));
    const selected=plan.operation_review?.hey_reinvestment_ids||[],checks=[];
    for(const proposal of plan.renewal_proposals) {
      const field=el('fieldset');field.append(el('legend',`${proposal.previous_contract} → ${proposal.next_contract} · ${proposal.effective_date}`));
      field.append(el('p',`Principal devuelto ${proposal.principal_returned} MXN · interés cobrado ${proposal.interest_paid} MXN · ISR retenido ${proposal.withholding} MXN · nueva apertura ${proposal.reinvested} MXN`));
      field.append(el('p',`Comprobación exacta: ${proposal.principal_returned} + ${proposal.interest_paid} - ${proposal.withholding} = ${proposal.reinvested} MXN`,'footnote'));
      const evidence=el('details');evidence.append(el('summary','Ver cuatro referencias de evidencia'));
      for(const [page,line] of proposal.source_lines||[])evidence.append(el('p',`Página ${page}, línea ${line}`,'subtitle'));
      const source=el('button','Abrir documento original');source.onclick=()=>run(()=>openDocument(current.id));evidence.append(source);field.append(evidence);
      const caption=el('label',undefined,'opening-review'),check=el('input');check.type='checkbox';
      check.checked=selected.includes(proposal.proposal_id);check.setAttribute('aria-label',`Confirmar reinversión Hey ${proposal.previous_contract} a ${proposal.next_contract}`);
      check.addEventListener('change',()=>{heyReinvestmentSelectionVersion++;financialPlan=null;$('confirm').hidden=true;$('confirm').disabled=true;});
      caption.append(check,el('span',` Revisé las cuatro filas y confirmo esta renovación como reinversión (${proposal.status==='confirmed_in_plan'?'seleccionada para el plan':'pendiente de confirmación'}).`));field.append(caption);checks.push({proposal,check});group.append(field);
    }
    const apply=el('button','Aplicar revisión de renovaciones Hey');apply.onclick=()=>run(async()=>{
      const ids=checks.filter(item=>item.check.checked).map(item=>item.proposal.proposal_id);
      const selectionVersion=heyReinvestmentSelectionVersion,documentId=current.id,revision=plan.revision;
      const operation_review={...(plan.operation_review||{}),hey_reinvestment_ids:ids};
      const response=await api('/api/documents/'+documentId+'/plan',{revision,
        currency_confirmation:plan.currency_confirmation||null,cash_opening_confirmation:plan.cash_opening_confirmation||null,
        operation_review,password:financialPassword});
      if(selectionVersion!==heyReinvestmentSelectionVersion || current?.id!==documentId || current?.revision!==revision) {
        message('La selección de reinversión cambió durante la respuesta; el plan anterior se descartó. Aplica otra vez la selección visible.');return;
      }
      showPlan(response);
    });group.append(apply);panel.append(group);
  }
  if(plan.status!=='imported' && plan.reinvestment_proposals?.length) {
    const group=el('div',undefined,'panel resolution');group.append(el('h2','Revisión de reinversión SuperTasas'));
    group.append(el('p','Solo se ofrecen vencimientos con principal devuelto igual a la nueva apertura del mismo día, contrato anterior confirmado como solo principal y contrato nuevo publicado. La selección enlaza únicamente esas dos patas; no atribuye interés ni ISR de plazo.','footnote'));
    const selected=plan.operation_review?.supertasas_reinvestment_ids||[],checks=[];
    for(const proposal of plan.reinvestment_proposals) {
      const field=el('fieldset');field.append(el('legend',`Contrato anterior ${proposal.previous_contract.opened} → nuevo ${proposal.next_contract.opened} · ${proposal.effective_date}`));
      field.append(el('p',`Principal devuelto ${proposal.principal} ${proposal.unit} · nueva apertura ${proposal.principal} ${proposal.unit}`));
      field.append(el('p',`Contrato anterior: ${proposal.previous_contract.opened}–${proposal.previous_contract.maturity} · evidencia previa ${proposal.previous_document_id}, ${proposal.previous_locator}`,'footnote'));
      field.append(el('p',`Nueva posición: ${proposal.next_contract.opened}–${proposal.next_contract.maturity}`,'footnote'));
      const evidence=el('details');evidence.append(el('summary','Ver evidencia de las patas actuales'));
      evidence.append(el('p',`Devolución: documento ${proposal.principal_return.document_id}, página ${proposal.principal_return.page}, línea ${proposal.principal_return.line}, referencia ${proposal.principal_return.reference}`,'subtitle'));
      evidence.append(el('p',`Apertura: documento ${proposal.new_opening.document_id}, página ${proposal.new_opening.page}, línea ${proposal.new_opening.line}, referencia ${proposal.new_opening.reference}`,'subtitle'));
      const source=el('button','Abrir documento original');source.onclick=()=>run(()=>openDocument(current.id));evidence.append(source);field.append(evidence);
      const caption=el('label',undefined,'opening-review'),check=el('input');check.type='checkbox';check.checked=selected.includes(proposal.proposal_id);
      check.setAttribute('aria-label',`Confirmar reinversión SuperTasas ${proposal.principal} MXN el ${proposal.effective_date}`);
      check.addEventListener('change',()=>{supertasasReinvestmentSelectionVersion++;financialPlan=null;$('confirm').hidden=true;$('confirm').disabled=true;});
      caption.append(check,el('span',` Revisé ambas patas y los contratos (${proposal.status==='confirmed_in_plan'?'seleccionada para el plan':'pendiente de confirmación'}).`));field.append(caption);
      checks.push({proposal,check});group.append(field);
    }
    const apply=el('button','Aplicar revisión de reinversión SuperTasas');apply.onclick=()=>run(async()=>{
      const ids=checks.filter(item=>item.check.checked).map(item=>item.proposal.proposal_id);
      const selectionVersion=supertasasReinvestmentSelectionVersion,documentId=current.id,revision=plan.revision;
      const operation_review={...(plan.operation_review||{}),supertasas_reinvestment_ids:ids};
      const response=await api('/api/documents/'+documentId+'/plan',{revision,currency_confirmation:plan.currency_confirmation||null,
        operation_review,password:financialPassword});
      if(selectionVersion!==supertasasReinvestmentSelectionVersion||current?.id!==documentId||current?.revision!==revision) {
        message('La selección SuperTasas cambió durante la respuesta; se descartó el plan anterior. Aplica de nuevo la selección visible.');return;
      }
      showPlan(response);
    });group.append(apply);panel.append(group);
  }
  const product=row=>row.institution==='plata'&&row.product_name?row.product_name+' · cuenta '+String(row.account_fingerprint||'').slice(-8):row.institution==='fondeadora'&&row.product_name?'Bóveda/Apartados · '+row.product_name:row.role==='cajita'?'Cajita · '+row.product_name:row.role==='cajitas_aggregate'?'Cajitas · agregado':row.role==='collateral'?'Crédito con garantía':row.role==='fund_cash'?'Efectivo del portafolio':row.role==='transit'?'Cuenta de paso':row.shared_account?'Cuenta remunerada · ambas vistas':laneLabel(row.lane);
  renderObject({periods:plan.periods.map(p=>({product:product(p),...p})),
    movements:plan.movements.map(m=>({product:product(m),...m,origin:m.origin===null?'No aplica':m.origin})),
    ...(plan.term_snapshots?{term_snapshots:plan.term_snapshots}:{}),
    ...(plan.renewal_proposals?{renewal_proposals:plan.renewal_proposals}:{}),
    ...(plan.investment_summary_observation?{investment_summary_observation:plan.investment_summary_observation}:{}),
    ...(plan.security_initial_positions?{security_initial_positions:plan.security_initial_positions}:{}),
    ...(plan.security_final_positions?{security_final_positions:plan.security_final_positions}:{}),
    ...(plan.security_summary_observation?{security_summary_observation:plan.security_summary_observation}:{}),
    ...(plan.reported_results_observation?{reported_results_observation:plan.reported_results_observation}:{}),
    ...(plan.security_receipts?{security_receipts:plan.security_receipts}:{}),
    ...(plan.stock_positions?{stock_positions:plan.stock_positions}:{}),
    ...(plan.stock_summary_observation?{stock_summary_observation:plan.stock_summary_observation}:{}),
    ...(plan.trade_observations?{trade_observations:plan.trade_observations}:{}),
    ...(plan.memo_observations?{memo_observations:plan.memo_observations}:{}),
    ...(plan.fund_initial_positions?{fund_initial_positions:plan.fund_initial_positions}:{}),
    ...(plan.fund_final_positions?{fund_final_positions:plan.fund_final_positions}:{}),
    ...(plan.fund_summary_observation?{fund_summary_observation:plan.fund_summary_observation}:{}),
    ...(plan.nu_summary_observation?{nu_summary_observation:plan.nu_summary_observation,nu_changes_observation:plan.nu_changes_observation,nu_freeze_observations:plan.nu_freeze_observations}:{}),
    ...(plan.loan_snapshots?{loan_snapshots:plan.loan_snapshots}:{}),
    ...(plan.arrears_observations?{arrears_observations:plan.arrears_observations}:{}),
    ...(plan.platform_summary_observation?{platform_summary_observation:plan.platform_summary_observation}:{}),
    ...(plan.commission_components_observation?{commission_components_observation:plan.commission_components_observation}:{}),
    ...(plan.payment_flow_observation?{payment_flow_observation:plan.payment_flow_observation}:{}),
    ...(plan.history_checks?{history_checks:plan.history_checks}:{}),
    ...(plan.cancellation_links?{cancellation_links:plan.cancellation_links}:{}),
    ...(plan.payment_groups?{payment_groups:plan.payment_groups}:{}),
    ...(plan.transfer_candidates?.length?{transfer_candidates:plan.transfer_candidates}:{}),
    ...(plan.investment_transfer_evidence?{investment_transfer_evidence:plan.investment_transfer_evidence}:{})},panel);
  $('confirm').hidden=!plan.can_confirm;$('confirm').disabled=!plan.can_confirm;
}
async function requestFinancialPlan(documentId,revision,payload) {
  if(financialPlanSelectionVersion!==heyReinvestmentSelectionVersion || (current?.result?.institution==='supertasas'&&financialPlanSuperTasasSelectionVersion!==supertasasReinvestmentSelectionVersion)) {
    message('La selección Hey cambió; aplica primero la revisión visible antes de continuar.');return null;
  }
  const selectionVersion=heyReinvestmentSelectionVersion,superSelectionVersion=supertasasReinvestmentSelectionVersion,documentRevision=revision??current?.revision;
  const response=await api('/api/documents/'+documentId+'/plan',payload);
  if(selectionVersion!==heyReinvestmentSelectionVersion || superSelectionVersion!==supertasasReinvestmentSelectionVersion || current?.id!==documentId || current?.revision!==documentRevision) {
    message('La selección de reinversión cambió durante la respuesta; el plan anterior se descartó. Prepara otra vez la selección visible.');return null;
  }
  showPlan(response);return response;
}
$('prepare').onclick=()=>run(async()=>{
  if(financialPlanSelectionVersion!==heyReinvestmentSelectionVersion || (current?.result?.institution==='supertasas'&&financialPlanSuperTasasSelectionVersion!==supertasasReinvestmentSelectionVersion)) {
    message('La selección Hey cambió; aplica primero la revisión visible antes de preparar el plan.');return;
  }
  const documentId=current.id,revision=current.revision,selectionVersion=heyReinvestmentSelectionVersion,superSelectionVersion=supertasasReinvestmentSelectionVersion;
  const response=await api('/api/documents/'+documentId+'/plan',{
    revision,currency_confirmation:financialPlan?.currency_confirmation||null,cash_opening_confirmation:financialPlan?.cash_opening_confirmation||null,operation_review:financialPlan?.operation_review||null,password:financialPassword});
  if(selectionVersion!==heyReinvestmentSelectionVersion || superSelectionVersion!==supertasasReinvestmentSelectionVersion || current?.id!==documentId || current?.revision!==revision) {
    message('La selección de reinversión cambió durante la respuesta; el plan anterior se descartó. Prepara otra vez la selección visible.');return;
  }
  showPlan(response);
});
$('confirm').onclick=()=>run(async()=>{
  if(!financialPlan?.can_confirm)return;
  if(financialPlan.product==='Plata Crédito'){
    const snapshot=JSON.stringify(readPlataCreditReview());
    if(!plataCreditReviewSnapshot||snapshot!==plataCreditReviewSnapshot)throw new Error('Cambió la revisión de la tarjeta; prepara el plan de nuevo.');
    const plan=await api('/api/documents/'+current.id+'/credit-confirm',{revision:financialPlan.revision,plan_hash:financialPlan.plan_hash,credit_review:readPlataCreditReview()});
    showPlataCreditPlan(plan);await renderPlataCreditPaymentLinks();message(plan.duplicate?'El estado ya estaba importado; no se duplicó.':'Estado de Plata Crédito importado en el libro separado de deuda.');return;
  }
  if(financialPlan.institution==='supertasas'&&financialPlanSuperTasasSelectionVersion!==supertasasReinvestmentSelectionVersion)throw new Error('La selección SuperTasas cambió; prepara de nuevo antes de confirmar.');
  if(financialPlan.product==='Bóveda/Apartados'&&(!fondeadoraReviewSnapshot||fondeadoraReviewSnapshot!==JSON.stringify(readFondeadoraVaultReview())))throw new Error('La revisión del producto cambió; prepara de nuevo el plan antes de confirmar.');
  const plan=await api('/api/documents/'+current.id+'/confirm',{revision:financialPlan.revision,plan_hash:financialPlan.plan_hash,
    currency_confirmation:financialPlan.currency_confirmation||null,cash_opening_confirmation:financialPlan.cash_opening_confirmation||null,operation_review:financialPlan.operation_review||null,fondeadora_investment_review:financialPlan.product==='Bóveda/Apartados'?fondeadoraInvestmentReview:null,password:financialPassword});
  showPlan(plan);message(plan.duplicate?'El documento ya estaba importado; no se duplicó.':'Importación confirmada. Los movimientos están guardados en el libro financiero.');
});
function accountTitle(account) {
  return name(account.institution)+(account.portfolio?' · '+account.portfolio:'')+
    (account.institution==='plata'&&account.account?' · cuenta '+account.account.slice(-8):'')+' · '+
    (account.role==='cajita'?'Cajita':account.role==='cajitas_aggregate'?'Cajitas · agregado':account.role==='collateral'?'Crédito con garantía':account.role==='fund_cash'?'Efectivo del portafolio':account.role==='transit'?'Cuenta de paso':account.shared_account?'Cuenta remunerada':laneLabel(account.lane));
}
function renderEvolution(data,target) {
  const section=el('section',undefined,'evolution');section.append(el('h2','Evolución por período'),el('p',data.note,'footnote'));
  if(data.unassigned_movements.length){
    section.append(el('p',`${data.unassigned_movements.length} movimientos vigentes quedan fuera de los períodos confirmados. Revisa sus fechas, cuentas y evidencias.`,'alert'));
    const missing=el('details',undefined,'data-section');missing.append(el('summary','Movimientos fuera de cobertura'));
    for(const m of data.unassigned_movements){
      const box=el('div',undefined,'panel resolution');
      renderObject({effective_date:m.effective_date,kind:m.kind,amount:m.amount,unit:m.unit,reference:m.account},box);
      const source=el('button','Abrir documento de evidencia');source.onclick=()=>run(()=>openDocument(m.evidence.document_id));box.append(source);missing.append(box);
    }
    section.append(missing);
  }
  if(!data.accounts.length){target.append(section);return;}
  const filterLabel=el('label','Cuenta / producto'),filter=el('select'),history=el('div');
  filter.append(new Option('Todas las cuentas',''));
  data.accounts.forEach((a,i)=>filter.append(new Option(accountTitle(a)+' · '+a.unit+' · '+a.account.slice(-8),String(i))));
  filterLabel.append(filter);section.append(filterLabel,history);
  const money=v=>v===null?'Desconocido':v;
  function draw() {
    history.replaceChildren();
    const chosen=data.accounts.filter((a,i)=>filter.value===''||filter.value===String(i));
    const categories=[...new Set(chosen.map(a=>state.catalog.institutions.find(i=>i.key===a.institution)?.category||'Por clasificar'))];
    for(const category of categories){
      history.append(el('h3',category));
      for(const a of chosen.filter(a=>(state.catalog.institutions.find(i=>i.key===a.institution)?.category||'Por clasificar')===category)){
        const panel=el('div',undefined,'panel'),top=el('div',undefined,'panel-top');
        top.append(el('h2',accountTitle(a)),el('span',a.unit+' · '+a.account.slice(-8),'muted'));panel.append(top);
        const scroll=el('div',undefined,'table-scroll'),table=el('table'),head=el('thead'),hr=el('tr'),body=el('tbody');
        const caption=el('caption',accountTitle(a)+' · importes en '+a.unit);table.append(caption);
        for(const title of ['Período','Inicial','Aportaciones','Retiros','Interés','ISR retenido','Interés menos ISR','Cierre','Control / evidencia']){const th=el('th',title);th.scope='col';hr.append(th);}
        head.append(hr);
        for(const row of a.history){
          if(row.gap_before){const gap=el('tr',undefined,'coverage-gap'),td=el('td',`Sin cobertura documental: ${row.gap_before.start} → ${row.gap_before.end}. No se reconstruyen movimientos.`);td.colSpan=9;gap.append(td);body.append(gap);}
          const tr=el('tr'),periodCell=el('td',undefined,'period-cell');periodCell.append(el('span',row.start),el('span','→ '+row.end,'subtext'));tr.append(periodCell);
          for(const key of ['initial','contributions','withdrawals','interest','withholding','interest_net_of_withholding','final'])tr.append(el('td',money(row[key]),'money'));
          const control=el('td'),details=el('details'),toggle=el('summary',row.reconciled?'Cierre conciliado':'Revisar diferencias');
          details.append(toggle);
          if(row.pending_origins)control.append(el('span',`${row.pending_origins} orígenes pendientes`,'subtext'));
          if(row.pending_transfer_ids.length)control.append(el('span',`${row.pending_transfer_ids.length} vínculos sin contraparte`,'subtext'));
          for(const issue of row.issues)details.append(el('p',issue,'alert'));
          renderObject({calculated_final:row.calculated_final,closing_difference:row.closing_difference,cash_change:row.cash_change,
            external_contributions:row.external_contributions,cashback_contributions:row.cashback_contributions,
            own_transfer_in:row.own_transfer_in,own_transfer_out:row.own_transfer_out,
            reinvestment_in:row.reinvestment_in,reinvestment_out:row.reinvestment_out,
            interest_documented:row.interest_documented,withholding_documented:row.withholding_documented,
            dividends:row.dividends,foreign_withholding:row.foreign_withholding,security_proceeds:row.security_proceeds,
            vat_received:row.vat_received,vat_paid:row.vat_paid,fees:row.fees,rewards:row.rewards,
            reviewed_origin_count:row.reviewed_origin_ids.length,boundary_difference:row.boundary_difference===null?'Sin cierre contiguo':row.boundary_difference,period_movement_count:row.movements},details);
          const source=el('button','Abrir documento');source.onclick=()=>run(()=>openDocument(row.document_id));details.append(source);
          control.append(details);tr.append(control);body.append(tr);
        }
        table.append(head,body);scroll.append(table);panel.append(scroll);history.append(panel);
      }
    }
  }
  filter.onchange=draw;draw();target.append(section);
}
function renderTransfers(data,target) {
  const section=el('section',undefined,'panel resolution transfer-panel');section.append(el('h2','Traspasos entre tus cuentas'),el('p',data.note,'footnote'));
  if(data.matches.length){
    const source=el('select'),destination=el('select'),from=el('label','Reducción en cuenta origen'),to=el('label','Aportación en cuenta destino');
    source.setAttribute('aria-label','Reducción en cuenta origen');destination.setAttribute('aria-label','Aportación en cuenta destino');
    const empty=select=>{select.replaceChildren(new Option('Seleccionar movimiento',''));};
    const title=m=>name(m.institution)+' · '+m.amount+' '+m.unit+' · '+m.effective_date+' · '+m.account.slice(-8);
    empty(source);empty(destination);
    for(const m of data.outgoing.filter(m=>data.matches.some(p=>p.outgoing_id===m.id)))source.append(new Option(title(m),m.id));
    from.append(source);to.append(destination);section.append(from,to);
    const evidence=el('div'),result=el('div');let prepared=null;
    function showEvidence(){
      prepared=null;check.checked=false;result.replaceChildren();evidence.replaceChildren();
      for(const [id,rows,caption] of [[source.value,data.outgoing,'Origen'],[destination.value,data.incoming,'Destino']]){
        const m=rows.find(m=>m.id===id);if(!m)continue;
        evidence.append(el('p',caption+': '+m.description+' · '+(m.reference||'Referencia no publicada')+' · '+m.evidence.locator,'footnote'));
        const open=el('button','Abrir evidencia de '+caption.toLowerCase());open.onclick=()=>run(()=>openDocument(m.evidence.document_id));evidence.append(open);
      }
    }
    source.onchange=()=>{empty(destination);for(const m of data.incoming.filter(m=>data.matches.some(p=>p.outgoing_id===source.value&&p.incoming_id===m.id)))destination.append(new Option(title(m),m.id));showEvidence();};
    destination.onchange=showEvidence;
    const caption=el('label',undefined,'opening-review'),check=el('input');check.type='checkbox';check.setAttribute('aria-label','Ambas cuentas propias verificadas');
    caption.append(check,el('span','Contrasté ambas evidencias y comprobé que las cuentas y el dinero son propios.'));
    const prepare=el('button','Preparar vínculo propio');prepare.onclick=()=>run(async()=>{
      if(!source.value||!destination.value||!check.checked)throw new Error('Selecciona origen/destino y verifica la propiedad con ambas evidencias.');
      prepared=await api('/api/book/transfers/plan',{outgoing_id:source.value,incoming_id:destination.value,ownership_confirmed:true});
      result.replaceChildren();for(const issue of prepared.issues)result.append(el('p',issue,'alert'));
      if(!prepared.can_confirm)return;
      result.append(el('p',`Se enlazarán ${prepared.outgoing.amount} ${prepared.outgoing.unit}: reducción ${prepared.outgoing.effective_date} → aportación ${prepared.incoming.effective_date}. Fechas e importes se conservan; no es ingreso ni capital externo nuevo.`));
      const confirm=el('button','Confirmar traspaso propio','primary');confirm.onclick=()=>run(async()=>{
        if(!check.checked||!prepared)throw new Error('Vuelve a comprobar las evidencias.');
        await api('/api/book/transfers/confirm',{outgoing_id:prepared.outgoing.id,incoming_id:prepared.incoming.id,ownership_confirmed:true,plan_hash:prepared.plan_hash});
        await openBook();message('Traspaso propio enlazado. Se conservaron ambos movimientos y su historial.');
      });result.append(confirm);
    });section.append(evidence,caption,prepare,result);
  }else section.append(el('p','No hay parejas pendientes de igual importe y moneda entre cuentas elegibles. No se enlaza por aproximación.','muted'));
  if(data.links.length){
    renderArray(data.links.map(p=>({status:p.status,amount:p.outgoing.amount,unit:p.outgoing.unit,
      description:'Reducción '+p.outgoing.effective_date+' → aportación '+p.incoming.effective_date,
      origin_reference:p.outgoing_source?.reference||'No publicada',
      destination_reference:p.incoming_source?.reference||'No publicada'})),section);
    for(const link of data.links){
      const evidence=el('details'),summary=el('summary','Evidencia del vínculo '+link.transfer_id.slice(0,12));evidence.append(summary);
      for(const [side,caption,source] of [['origen','Origen',link.outgoing_source],['destino','Destino',link.incoming_source]]){
        if(!source?.evidence?.document_id)continue;
        evidence.append(el('p',`${caption}: ${source.description||'Movimiento'} · ${source.reference||'Referencia no publicada'} · ${source.evidence.locator}`,'footnote'));
        const open=el('button','Abrir evidencia del '+side);open.onclick=()=>run(()=>openDocument(source.evidence.document_id));evidence.append(open);
      }
      section.append(evidence);
    }
  }
  target.append(section);
}
const normalizeCoverageProduct=product=>{
  const text=String(product).normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/\s+/g,' ').trim().toLocaleLowerCase('es');
  const identity=text.match(/(?:^|\b)(apartado\s+a\s+\d+\s+dias(?:\s+[a-z0-9][a-z0-9 _.-]*)?|boveda(?:\s+metal)?)(?:\b|$)/);
  return identity?identity[1].trim():text;
};
function coverageGroups(entries,catalog) {
  const groups=new Map();
  for(const entry of entries){
    const institution=catalog.institutions.find(item=>item.key===entry.institution);
    const category=institution?.category||'Por clasificar';
    if(!groups.has(category))groups.set(category,new Map());
    const byInstitution=groups.get(category);
    if(!byInstitution.has(entry.institution))byInstitution.set(entry.institution,[]);
    byInstitution.get(entry.institution).push(entry);
  }
  return groups;
}
function renderCoverage(book,evolution,archive,target) {
  const section=el('section',undefined,'coverage-panel');
  section.append(el('h2','Cobertura de períodos confirmados'),el('p','Solo incluye cierres ya confirmados en el libro. Los huecos se muestran entre períodos de la misma cuenta; no se infieren faltantes antes del primer estado ni después del último.','footnote'));
  const documents=new Map(archive.documents.map(doc=>[doc.id,doc]));
  const histories=new Map(),confirmedIds=new Set(),confirmedVaultProducts=new Map(),confirmedVaultComponents=new Map();
  for(const account of evolution.accounts){
    const key=[account.account,account.unit].join('|');histories.set(key,account.history||[]);
    for(const period of account.history||[]){
      confirmedIds.add(period.document_id);
      if(account.institution==='fondeadora'){
        if(!confirmedVaultComponents.has(period.document_id))confirmedVaultComponents.set(period.document_id,new Set());
        confirmedVaultComponents.get(period.document_id).add(account.lane);
      }
      if(account.institution==='fondeadora'&&account.portfolio){
        if(!confirmedVaultProducts.has(period.document_id))confirmedVaultProducts.set(period.document_id,new Set());
        confirmedVaultProducts.get(period.document_id).add(normalizeCoverageProduct(account.portfolio));
      }
    }
  }
  const accountGroups=coverageGroups(book.accounts,archive.catalog);
  for(const category of archive.catalog.categories){
    const byInstitution=accountGroups.get(category);if(!byInstitution?.size)continue;
    const count=[...byInstitution.values()].reduce((total,rows)=>total+rows.length,0);
    const categoryNode=el('details',undefined,'coverage-category');categoryNode.open=true;
    categoryNode.append(el('summary',category+' · '+count+' cuentas/productos'));
    for(const [institution,accounts] of byInstitution){
      const institutionNode=el('details',undefined,'coverage-institution');institutionNode.open=true;
      institutionNode.append(el('summary',name(institution)+' · '+accounts.length));
      for(const account of accounts){
        const key=[account.account,account.unit].join('|'),history=histories.get(key)||[];
        const card=el('article',undefined,'coverage-account');
        card.append(el('h3',accountTitle(account)+' · '+account.unit));
        card.append(el('p',`${account.periods} período(s) confirmado(s) · ${account.first_period} a ${account.through}`,'coverage-range'));
        if(account.institution==='fondeadora'&&account.portfolio)card.append(el('p','Producto: '+account.portfolio,'coverage-product'));
        if(account.gaps?.length){
          const gaps=el('ul',undefined,'coverage-gaps');
          for(const gap of account.gaps)gaps.append(el('li',`Sin período confirmado entre ${gap.start} y ${gap.end}`));card.append(gaps);
        }else card.append(el('p','Sin huecos detectados entre los períodos confirmados. Esto no acredita cobertura fuera de ese intervalo.','muted'));
        const sourceList=el('ul',undefined,'coverage-periods');
        for(const period of history){
          const doc=documents.get(period.document_id),item=el('li');
          item.append(el('span',`${period.start} a ${period.end} · ${period.reconciled?'conciliado':'requiere revisión'}`));
          if(doc){const open=el('button','Abrir evidencia · '+doc.filename,'coverage-source');open.onclick=()=>run(()=>openDocument(doc.id));item.append(open);}
          else item.append(el('span','Documento fuente no disponible en la bandeja.','alert'));
          sourceList.append(item);
        }
        const sources=el('details',undefined,'coverage-sources');sources.append(el('summary','Estados y evidencia · '+history.length));sources.append(sourceList);card.append(sources);institutionNode.append(card);
      }
      categoryNode.append(institutionNode);
    }
    section.append(categoryNode);
  }
  const outstanding=[];
  for(const doc of archive.documents){
    if(!confirmedIds.has(doc.id))outstanding.push({doc,reason:'Sin período confirmado en el libro'});
    else if(doc.institution==='fondeadora'){
      const done=confirmedVaultProducts.get(doc.id)||new Set();
      const lanes=confirmedVaultComponents.get(doc.id)||new Set();
      const pending=[];
      if(!(doc.components||[]).length)pending.push('Componentes aplicables sin identificar en evidencia');
      if((doc.components||[]).includes('debit')&&!lanes.has('debit'))pending.push('Cuenta operativa sin confirmar');
      const products=doc.products||[];
      const unconfirmed=products.filter(product=>!done.has(normalizeCoverageProduct(product)));
      if(unconfirmed.length)pending.push('Producto(s) sin confirmar: '+unconfirmed.join(', '));
      else if((doc.components||[]).includes('investments')&&!products.length&&!lanes.has('investments'))pending.push('Productos de inversión sin confirmar');
      if(pending.length)outstanding.push({doc,reason:pending.join(' · ')});
    }
  }
  const pendingPanel=el('details',undefined,'coverage-unconfirmed');
  pendingPanel.append(el('summary','Documentos o productos sin período confirmado · '+outstanding.length));
  pendingPanel.append(el('p','La marca de revisión documental no equivale a confirmar movimientos financieros. Estos elementos no aportan cobertura al resumen.','footnote'));
  if(outstanding.length){
        const groups=coverageGroups(outstanding.map(row=>({institution:row.doc.institution,...row})),archive.catalog);
        const categoryNames=new Set(archive.catalog.categories);
        for(const [category,byInstitution] of groups){if(!categoryNames.has(category))categoryNames.add(category);}
        for(const category of categoryNames){
      const byInstitution=groups.get(category);if(!byInstitution?.size)continue;
      const categoryNode=el('details',undefined,'coverage-pending-category');categoryNode.append(el('summary',category));
      for(const [institution,rows] of byInstitution){
        const institutionNode=el('details');institutionNode.append(el('summary',name(institution)+' · '+rows.length));
        for(const {doc,reason} of rows){
          const row=el('article',undefined,'coverage-pending-document');row.append(el('strong',doc.filename),el('p',reason,'alert'));
          row.append(el('p',doc.periods?.length?'Períodos detectados: '+doc.periods.map(period=>period.join(' a ')).join(' · '):'No se detectó período interior. No se intenta completarlo por el nombre del archivo.','muted'));
          row.append(el('p',doc.review==='reviewed'?'Revisión documental marcada':'Revisión documental pendiente','muted'));
          const open=el('button','Abrir original');open.onclick=()=>run(()=>openDocument(doc.id));row.append(open);institutionNode.append(row);
        }
        categoryNode.append(institutionNode);
      }
      pendingPanel.append(categoryNode);
    }
  }else pendingPanel.append(el('p','No se encontraron otros documentos sin confirmar.','muted'));
  section.append(pendingPanel);target.append(section);
}async function openBook() {
  financialPassword=null;
  $('crypto').hidden=true;$('crypto-nav').classList.remove('selected');$('rate-conditions').hidden=true;$('rate-nav').classList.remove('selected');
  const [data,evolution,transfers,archive]=await Promise.all([api('/api/book'),api('/api/book/evolution'),api('/api/book/transfers'),api('/api/state')]);
  state=archive;selected=null;renderNavigation();
  $('overview').hidden=true;$('detail').hidden=true;$('book').hidden=false;
  $('crumb').textContent='Libro financiero';$('all').classList.remove('selected');$('book-nav').classList.add('selected');
  const target=$('book-content');target.replaceChildren(el('p',data.note,'footnote'));
  target.append(el('p',`${data.documents} documentos confirmados · ${data.movements} movimientos`,'subtitle'));
  renderCoverage(data,evolution,archive,target);
  renderTransfers(transfers,target);renderEvolution(evolution,target);
  if(!data.accounts.length)target.append(el('div','Todavía no hay períodos confirmados. Abre un documento y prepara su importación.','empty'));
  else {const summary=el('details',undefined,'data-section');summary.append(el('summary','Resumen acumulado por cuenta'));target.append(summary);renderArray(data.accounts.map(account=>({
    account_name:accountTitle(account), unit:account.unit,
    through:account.through, closing:account.closing, first_period:account.first_period,
    interest:account.interest, withholding:account.withholding,interest_net_of_withholding:account.interest_net_of_withholding,
    ...(!account.withholding_complete && account.withholding_documented!==null?{withholding_documented:account.withholding_documented}:{}),
    ...(account.institution==='cetesdirecto'?{interest_reported:account.interest_reported,security_proceeds:account.security_proceeds}:{}),
    ...(account.custodian==='alpaca'?{dividends:account.dividends,foreign_withholding:account.foreign_withholding,income_net_foreign_withholding:account.income_net_foreign_withholding}:{}),
    ...(['doopla','yotepresto'].includes(account.institution)?{vat_received:account.vat_received,vat_paid:account.vat_paid,rewards:account.rewards}:{}),
    charges_fees_and_vat:account.charges_fees_and_vat,
    periods:account.periods,pending_origins:account.pending_origins,gaps:account.gaps
  })),summary);}
}
$('book-nav').onclick=()=>run(openBook);
$('book-refresh').onclick=()=>run(openBook);
function renderRateConditions(data,target){
  target.replaceChildren(el('p',data.note,'footnote'));
  const list=el('div',undefined,'condition-list');
  for(const row of data.conditions){
    const card=el('article',undefined,'condition-card');
    const head=el('div',undefined,'condition-card-head');
    const title=el('div');title.append(el('h2',row.term_days===null?'A la vista':String(row.term_days)+' días · '+value(row.payout_mode)));
    title.append(el('p',row.product_name+' · '+value(row.customer_segment),'muted'));
    head.append(title,el('strong',row.annual_rate+'%','condition-rate'));card.append(head);
    const grid=el('dl',undefined,'condition-grid');
    for(const key of ['valid_from','valid_to','calculated_on','currency','gat_nominal','gat_real','min_amount','max_balance_per_client','commission','commission_conditions','before_tax','conditions']){
      const field=el('div',undefined,key==='conditions'?'condition-field condition-terms':'condition-field');
      field.append(el('dt',label(key)),el('dd',value(row[key])));grid.append(field);
    }
    card.append(grid);
    const source=document.createElement('a');source.href=row.source_url;source.target='_blank';source.rel='noopener noreferrer';
    source.textContent='Ver ficha oficial · página '+row.source_page;card.append(source);list.append(card);
  }
  target.append(list);
}
async function openRateConditions(){
  financialPassword=null;
  const data=await api('/api/rate-conditions');
  $('notice').textContent='';
  for(const id of ['overview','detail','book','crypto'])$(id).hidden=true;
  $('book-nav').classList.remove('selected');$('crypto-nav').classList.remove('selected');$('all').classList.remove('selected');
  $('rate-conditions').hidden=false;$('rate-nav').classList.add('selected');$('crumb').textContent='Tasas históricas';
  renderRateConditions(data,$('rate-conditions-content'));
}
$('rate-nav').onclick=()=>run(openRateConditions);
$('rate-refresh').onclick=()=>run(openRateConditions);
run(async()=>{await refresh();showList();});
window.addEventListener('focus',()=>{if(!busy)fetch('/api/state').then(r=>connection(r.ok)).catch(()=>connection(false));});
