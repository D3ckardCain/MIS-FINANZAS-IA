'use strict';
const {spawn,spawnSync}=require('node:child_process');
const fs=require('node:fs');const os=require('node:os');const path=require('node:path');
const assert=require('node:assert/strict');
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const timeout=(promise,ms=60000)=>Promise.race([promise,new Promise((_,reject)=>setTimeout(()=>reject(Error('Tiempo de espera agotado')),ms).unref())]);

(async()=>{
  assert.equal(typeof WebSocket,'function','La prueba requiere WebSocket nativo de Node');
  const candidates=process.platform==='win32'?[path.join(process.env.PROGRAMFILES||'C:/Program Files','Google/Chrome/Application/chrome.exe'),path.join(process.env['PROGRAMFILES(X86)']||'C:/Program Files (x86)','Google/Chrome/Application/chrome.exe'),path.join(process.env.LOCALAPPDATA||'','Google/Chrome/Application/chrome.exe')]:[];
  const finder=process.platform==='win32'?'where.exe':'which';
  const chrome=process.env.CHROME_BIN||candidates.find(fs.existsSync)||['google-chrome','google-chrome-stable','chromium','chromium-browser'].find(bin=>spawnSync(finder,[bin]).status===0);
  assert.ok(chrome,'Chrome no está instalado');
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'plata-image-chrome-'));let app,browser,ws;
  try {
    app=spawn(process.env.FINANZAS_TEST_PYTHON||'python3',['-m','tests.browser_plata_image_fixture'],{stdio:['ignore','pipe','pipe']});
    const setup=await timeout(new Promise((resolve,reject)=>{let out='';app.stdout.on('data',chunk=>{out+=chunk;const url=out.match(/PLATA_IMAGE_URL=(http:\/\/127\.0\.0\.1:\d+)/),id=out.match(/PLATA_IMAGE_DOC=("[^"]+")/);if(url&&id)resolve({url:url[1],id:JSON.parse(id[1])});});app.on('error',reject);app.on('exit',()=>reject(Error('Servidor de prueba detenido')));}));
    browser=spawn(chrome,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{detached:true,stdio:['ignore','ignore','pipe']});
    const endpoint=await timeout(new Promise((resolve,reject)=>{let out='';browser.stderr.on('data',chunk=>{out+=chunk;const m=out.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(m)resolve(m[1]);});browser.on('error',reject);browser.on('exit',()=>reject(Error('Chrome de prueba detenido')));}));
    ws=new WebSocket(endpoint);await timeout(new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});}));
    let seq=0;const pending=new Map(),errors=[];
    ws.addEventListener('message',event=>{const msg=JSON.parse(event.data);if(msg.id){const task=pending.get(msg.id);pending.delete(msg.id);if(task)(msg.error?task.reject(Error(msg.error.message)):task.resolve(msg.result));}else if(msg.method==='Runtime.exceptionThrown')errors.push(msg.params.exceptionDetails.text);});
    const send=(method,params={},sessionId)=>timeout(new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));}));
    const {targetId}=await send('Target.createTarget',{url:'about:blank'}),{sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
    const cmd=(method,params={})=>send(method,params,sessionId);
    await cmd('Runtime.enable');await cmd('Page.enable');
    const ev=async expression=>{const r=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.result.exception?.description||r.exceptionDetails.text);return r.result.value;};
    const until=async expression=>{for(let i=0;i<300;i++){if(await ev(expression))return;await delay(100);}throw Error('No se cumplió: '+expression);};
    await cmd('Page.navigate',{url:setup.url});await until(`typeof state!=="undefined"&&state.documents.some(x=>x.id===${JSON.stringify(setup.id)})`);
    await ev(`openDocument(${JSON.stringify(setup.id)})`);await until(`current?.id===${JSON.stringify(setup.id)}&&current?.result?.institution==='plata'&&document.querySelector("#overview").hidden&&!document.querySelector("#detail").hidden`);
    assert.equal(await ev('document.querySelector("#overview").hidden'),true,'Chrome debe mostrar la revisión del documento y ocultar el archivo');
    assert.equal(await ev('document.querySelector("#detail").hidden'),false,'Chrome debe mostrar el detalle del documento');
    assert.match(await ev('current.filename'),/varias cuentas/i);
    await until('busy===false');await ev('document.querySelector("#prepare").click()');await until('financialPlan?.can_confirm===true&&!document.querySelector("#confirm").hidden');
    const plan=await ev('financialPlan');assert.equal(plan.source_format,'image_ocr');assert.equal(plan.periods.length,3);
    assert.equal(plan.ocr_evidence.page_count,3);assert.deepEqual([...new Set(plan.ocr_evidence.lines.map(line=>line.page_number))],[1,2,3]);
    const savings=plan.periods.filter(p=>p.lane==='investments');assert.equal(savings.length,2);
    assert.equal(new Set(savings.map(p=>p.account_fingerprint)).size,2);
    assert.deepEqual(savings.map(p=>p.final).sort(),['120.80','61.00']);
    assert.equal(plan.aggregate_ocr_evidence['Saldo final'].text,'Saldo final $181.80');
    assert.ok(plan.movements.every(m=>m.ocr_evidence?.id&&m.ocr_evidence?.text));
    assert.ok(plan.periods.every(p=>p.ocr_summary_evidence?.['Saldo final']?.id));
    assert.ok(plan.periods.filter(p=>p.lane==='investments').every(p=>p.ocr_summary_evidence?.['Saldo final']?.page_number===2));
    const savingsSummary=plan.periods.find(p=>p.lane==='investments').ocr_summary_evidence['Saldo final'];
    const pageTwoLines=plan.ocr_evidence.lines.filter(line=>line.page_number===2);
    assert.equal(savingsSummary.line,pageTwoLines.findIndex(line=>line.text.startsWith('Saldo final $120.80'))+1);
    assert.equal(plan.periods.find(p=>p.lane==='debit').ocr_summary_evidence['Saldo final'].page_number,1);
    assert.ok(plan.movements.every(m=>[1,2,3].includes(m.ocr_evidence?.page_number)));
    assert.ok(plan.movements.some(m=>m.ocr_evidence?.page_number===3));
    const multiEvidence=await ev('[...document.querySelectorAll("#financial-plan details summary")].map(x=>x.textContent).join("|")');assert.match(multiEvidence,/evidencia OCR/i);
    const multiPage=await ev(`fetch(document.querySelector('#financial-plan .ocr-page-link[href$="/2"]').href).then(r=>({type:r.headers.get('content-type'),ok:r.ok}))`);assert.equal(multiPage.ok,true);assert.equal(multiPage.type,'image/png');
    assert.ok(await ev('document.documentElement.scrollWidth<=innerWidth'),'La revisión multi-CLABE desktop desborda el ancho');
    await ev('document.querySelector("#financial-plan").scrollIntoView({block:"start"})');
    fs.mkdirSync('artifacts',{recursive:true});fs.writeFileSync('artifacts/plata-image-desktop.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'));
    await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(150);
    await ev('document.querySelector("#financial-plan").scrollIntoView({block:"start"})');
    assert.ok(await ev('document.documentElement.scrollWidth<=innerWidth'),'La revisión multi-CLABE móvil desborda el ancho');
    fs.writeFileSync('artifacts/plata-image-mobile.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'));
    await ev('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
    const multiAudit=await ev(`fetch('/api/documents/${setup.id}/confirmed').then(r=>r.json())`);
    assert.equal(multiAudit.audit_only,true);assert.ok(multiAudit.ocr_evidence?.lines?.length);assert.equal(multiAudit.periods.length,3);assert.equal(multiAudit.ocr_evidence.page_count,3);
    assert.equal(await ev('document.querySelector("#confirm").hidden'),true);
    const pendingId=await ev("state.documents.find(x=>x.filename==='Plata tasa ambigua ficticio.pdf').id");
    await ev("openDocument("+JSON.stringify(pendingId)+")");
    await until("current?.id==="+JSON.stringify(pendingId)+"&&document.querySelector('#detail').hidden===false");
    await until('financialPlan?.documentary_summaries?.length===2');
    const advisory=await ev('financialPlan');assert.equal(advisory.can_confirm,true,advisory.issues);
    const pendingSavings=advisory.documentary_summaries.find(item=>item.product==='Ahorro Flexible');
    assert.equal(pendingSavings.closing_balance_reported,'120.80');assert.equal(pendingSavings.annual_rate_reported,null);
    const snapshotText=await ev('document.querySelector("#financial-plan").textContent');
    assert.match(snapshotText,/Tasa bruta anual/);assert.match(snapshotText,/No publicada o ambigua/);
    assert.ok(snapshotText.includes('Tasa Plata ausente/ambigua'));
    assert.equal(await ev('document.querySelector("#confirm").disabled'),false);
    assert.ok(await ev('document.documentElement.scrollWidth<=innerWidth'),'La revisión con tasa desconocida desborda el ancho móvil');
    await ev('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
    const rateAudit=await ev(`fetch('/api/documents/${pendingId}/confirmed').then(r=>r.json())`);
    assert.equal(rateAudit.audit_only,true);assert.equal(rateAudit.periods.length,2);
    const missingId=await ev("state.documents.find(x=>x.filename==='Plata rendimiento faltante ficticio.pdf').id");
    await ev("openDocument("+JSON.stringify(missingId)+")");
    await until("current?.id==="+JSON.stringify(missingId)+"&&document.querySelector('#detail').hidden===false");
    await until('financialPlan?.documentary_summaries?.length===2');
    const blocked=await ev('financialPlan');assert.equal(blocked.can_confirm,false);
    assert.ok(blocked.issues.some(issue=>issue.includes('Rendimiento Plata ausente/ambiguo')));
    assert.equal(await ev('document.querySelector("#confirm").disabled'),true);
    assert.ok(await ev('document.documentElement.scrollWidth<=innerWidth'),'La revisión con rendimiento faltante desborda el ancho móvil');
    assert.deepEqual(errors,[]);console.log('Plata Chrome: tasa ambigua permanece desconocida pero permite importar con conciliación completa; rendimiento faltante bloquea; multi-CLABE OCR y móvil aprobados.');
  } finally {
    try{ws?.close();}catch{}
    try{browser?.kill();}catch{}
    try{app?.kill();}catch{}
    try{fs.rmSync(profile,{recursive:true,force:true});}catch{}
  }
})().catch(error=>{console.error(error.stack||error);process.exitCode=1;});

