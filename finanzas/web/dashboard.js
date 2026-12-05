'use strict';

function dashboardDecimalAdd(values) {
  const parts=values.filter(v=>v!==null&&v!==undefined).map(v=>String(v).trim()).filter(v=>/^-?\d+(\.\d+)?$/.test(v));
  const scale=Math.max(0,...parts.map(v=>(v.split('.')[1]||'').length));
  const total=parts.reduce((sum,value)=>{const negative=value.startsWith('-'),raw=negative?value.slice(1):value,[whole,fraction='']=raw.split('.');const amount=BigInt(whole+fraction.padEnd(scale,'0'));return sum+(negative?-amount:amount);},0n);
  const negative=total<0n,absolute=(negative?-total:total).toString().padStart(scale+1,'0');
  const output=scale?absolute.slice(0,-scale)+'.'+absolute.slice(-scale).replace(/0+$/,''):absolute;
  return (negative?'-':'')+(output.endsWith('.')?output.slice(0,-1):output);
}

function dashboardMoney(amount,unit) {
  if(amount===null||amount===undefined)return 'Pendiente';
  const raw=String(amount),negative=raw.startsWith('-'),[whole,fraction]= (negative?raw.slice(1):raw).split('.');
  const grouped=BigInt(whole||'0').toLocaleString('es-MX');
  return `${negative?'-':''}${grouped}${fraction?'.'+fraction:''} ${unit}`;
}

function renderFinancialDashboard(book,evolution,archive,target) {
  target.replaceChildren();
  const accounts=book.accounts||[],history=new Map((evolution.accounts||[]).map(account=>[account.account,account.history||[]]));
  const aggregates=new Set(accounts.filter(account=>account.role==='cajitas_aggregate'&&accounts.some(other=>other.institution==='nu'&&other.unit===account.unit&&other.role==='cajita')).map(account=>account.account));
  const rows=accounts.filter(account=>!aggregates.has(account.account)).map(account=>{
    const periods=history.get(account.account)||[],reconciled=periods.filter(period=>period.reconciled!==false);
    return {...account,closing:periods.length&&periods[periods.length-1].reconciled===false?null:account.closing,external:dashboardDecimalAdd(reconciled.map(period=>period.external_contributions)),withdrawals:dashboardDecimalAdd(reconciled.map(period=>period.external_withdrawals)),history:periods};
  });
  const units=[...new Set(rows.map(account=>account.unit))].sort(),cards=el('div',undefined,'dashboard-cards');
  for(const unit of units){
    const selected=rows.filter(account=>account.unit===unit),balance=dashboardDecimalAdd(selected.map(account=>account.closing));
    const invested=dashboardDecimalAdd(selected.filter(account=>account.lane.startsWith('investments')&&!['collateral','fund_cash'].includes(account.role)).map(account=>account.closing));
    const contributed=dashboardDecimalAdd(selected.map(account=>account.external)),withdrawn=dashboardDecimalAdd(selected.map(account=>account.withdrawals));
    const income=dashboardDecimalAdd(selected.flatMap(account=>[account.interest,account.dividends,account.rewards])),tax=dashboardDecimalAdd(selected.flatMap(account=>[account.withholding,account.foreign_withholding])),charges=dashboardDecimalAdd(selected.map(account=>account.charges_fees_and_vat));
    const partial=selected.some(account=>account.interest===null||account.interest_complete===false),taxPartial=selected.some(account=>account.withholding===null||account.withholding_complete===false),balancePartial=selected.some(account=>account.closing===null),investmentPartial=selected.some(account=>account.lane.startsWith('investments')&&account.closing===null),card=el('article',undefined,'dashboard-currency');
    card.append(el('h2',unit));const metrics=el('dl',undefined,'dashboard-metrics');
    for(const [title,amount] of [['Últimos saldos importados',balance],['Saldo en productos de inversión',invested],['Aportaciones externas identificadas',contributed],['Retiros externos identificados',withdrawn],['Rendimientos registrados',income],['Retenciones registradas',tax],['Comisiones y cargos registrados',charges]]){
      const metric=el('div'),partialValue=(title==='Últimos saldos importados'&&balancePartial)||(title==='Saldo en productos de inversión'&&investmentPartial)||(title==='Rendimientos registrados'&&partial)||(title==='Retenciones registradas'&&taxPartial);metric.append(el('dt',title),el('dd',dashboardMoney(amount,unit)+(partialValue?' · parcial':'')));metrics.append(metric);
    }
    card.append(metrics);cards.append(card);
  }
  if(!units.length)cards.append(el('div','Aún no hay importaciones confirmadas. Importa y confirma un estado para ver saldos y resultados documentados.','empty'));
  target.append(cards,el('p','Los saldos son cierres documentales del último período importado, no saldos actuales. Las aportaciones excluyen traspasos propios. Los rendimientos incluyen solo conceptos registrados; retenciones y cargos se muestran aparte. El registro cripto conserva sus activos originales y no se valoriza ni suma aquí. Ganancia o pérdida de mercado requiere valuaciones fechadas, así que no se estima aquí.','footnote'));
  if(rows.length){
    const panel=el('section',undefined,'panel'),top=el('div',undefined,'panel-top');top.append(el('h2','Por institución'));panel.append(top);
    const wrap=el('div',undefined,'table-scroll'),table=el('table'),thead=el('thead'),head=el('tr');
    for(const title of ['Institución / producto','Último cierre importado','Invertido documentado','Aportaciones externas','Retiros externos','Rendimientos registrados','ISR / retenciones','Cargos / comisiones'])head.append(el('th',title));
    thead.append(head);table.append(thead);const body=el('tbody');
    for(const account of rows){
      const row=el('tr'),institution=el('td');institution.append(el('span',accountTitle(account)+(account.portfolio?' · '+account.portfolio:'')),el('span',account.through,'subtext'));row.append(institution);
      const invested=account.lane.startsWith('investments')&&!['collateral','fund_cash'].includes(account.role);
      const tax=[account.withholding,account.foreign_withholding].some(value=>value!==null&&value!==undefined)?dashboardMoney(dashboardDecimalAdd([account.withholding,account.foreign_withholding]),account.unit)+(account.withholding===null?' · ISR pendiente':''):'Pendiente';
      const values=[dashboardMoney(account.closing,account.unit),invested?dashboardMoney(account.closing,account.unit):'—',dashboardMoney(account.external,account.unit),dashboardMoney(account.withdrawals,account.unit),account.interest===null?'Pendiente':dashboardMoney(dashboardDecimalAdd([account.interest,account.dividends,account.rewards]),account.unit),tax,dashboardMoney(account.charges_fees_and_vat,account.unit)];
      for(const value of values)row.append(el('td',value));body.append(row);
    }
    table.append(body);wrap.append(table);panel.append(wrap);target.append(panel);
  }
  const pending=(archive.documents||[]).filter(document=>document.review!=='reviewed').length;
  target.append(el('p',`${book.documents||0} importaciones financieras confirmadas · ${pending} documentos marcados para revisión documental · ${rows.filter(account=>account.gaps?.length||!account.interest_complete||account.closing===null).length} cuentas con historia, saldo o rendimiento incompleto.`,'footnote'));
}

async function openFinancialDashboard() {
  const [book,evolution,archive]=await Promise.all([api('/api/book'),api('/api/book/evolution'),api('/api/state')]);
  state=archive;selected=null;financialPassword=null;renderNavigation();
  for(const id of ['overview','detail','book','crypto','rate-conditions'])$(id).hidden=true;
  $('dashboard').hidden=false;$('dashboard-nav').classList.add('selected');
  for(const id of ['all','book-nav','crypto-nav','rate-nav'])$(id).classList.remove('selected');
  $('crumb').textContent='Resumen';renderFinancialDashboard(book,evolution,archive,$('dashboard-content'));
}

$('dashboard-nav').addEventListener('click',()=>run(openFinancialDashboard));
$('dashboard-refresh').addEventListener('click',()=>run(openFinancialDashboard));
document.addEventListener('click',event=>{
  if(event.target.closest('#dashboard-nav'))return;
  if(event.target.closest('#all,#book-nav,#crypto-nav,#rate-nav,#navigation button')){
    $('dashboard').hidden=true;$('dashboard-nav').classList.remove('selected');
  }
},true);
window.addEventListener('load',async()=>{
  for(let attempt=0;attempt<200&&(!state?.token||busy);attempt++)await new Promise(resolve=>setTimeout(resolve,50));
  if(state?.token)run(async()=>{const book=await api('/api/book');if(book.documents)await openFinancialDashboard();else showList();});
});
