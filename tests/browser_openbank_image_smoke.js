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
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'openbank-image-chrome-'));let app,browser,ws;
  try {
    app=spawn(process.env.FINANZAS_TEST_PYTHON||'python3',['-m','tests.browser_openbank_image_fixture'],{stdio:['ignore','pipe','pipe']});
    const setup=await timeout(new Promise((resolve,reject)=>{let out='';app.stdout.on('data',chunk=>{out+=chunk;const url=out.match(/OPENBANK_IMAGE_URL=(http:\/\/127\.0\.0\.1:\d+)/),id=out.match(/OPENBANK_IMAGE_DOC=("[^"]+")/);if(url&&id)resolve({url:url[1],id:JSON.parse(id[1])});});app.on('error',reject);app.on('exit',()=>reject(Error('Servidor de prueba detenido')));}));
    browser=spawn(chrome,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{detached:true,stdio:['ignore','ignore','pipe']});
    const endpoint=await timeout(new Promise((resolve,reject)=>{let out='';browser.stderr.on('data',chunk=>{out+=chunk;const match=out.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(match)resolve(match[1]);});browser.on('error',reject);browser.on('exit',()=>reject(Error('Chrome de prueba detenido')));}));
    ws=new WebSocket(endpoint);await timeout(new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});}));
    let sequence=0;const pending=new Map(),errors=[];
    ws.addEventListener('message',event=>{const message=JSON.parse(event.data);if(message.id){const task=pending.get(message.id);pending.delete(message.id);if(task)(message.error?task.reject(Error(message.error.message)):task.resolve(message.result));}else if(message.method==='Runtime.exceptionThrown')errors.push(message.params.exceptionDetails.text);});
    const send=(method,params={},sessionId)=>timeout(new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));}));
    const {targetId}=await send('Target.createTarget',{url:'about:blank'}),{sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
    const cmd=(method,params={})=>send(method,params,sessionId);
    await cmd('Runtime.enable');await cmd('Page.enable');
    await cmd('Emulation.setDeviceMetricsOverride',{width:1365,height:900,deviceScaleFactor:1,mobile:false});
    const evaluate=async expression=>{const result=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(result.exceptionDetails)throw Error(result.result.exception?.description||result.exceptionDetails.text);return result.result.value;};
    const until=async expression=>{for(let i=0;i<300;i++){if(await evaluate(expression))return;await delay(100);}throw Error('No se cumplió: '+expression+'; page='+await evaluate('location.href+" | "+document.title+" | "+document.body.innerText.slice(0,240)'));};
    await cmd('Page.navigate',{url:setup.url});await until(`typeof state!=="undefined"&&state.documents.some(x=>x.id===${JSON.stringify(setup.id)})`);
    await evaluate(`openDocument(${JSON.stringify(setup.id)})`);await until(`current?.id===${JSON.stringify(setup.id)}&&current?.result?.institution==='openbank'`);
    await evaluate('document.querySelector("#prepare").click()');await until('financialPlan?.can_confirm===true&&!document.querySelector("#confirm").hidden');
    const plan=await evaluate('financialPlan');assert.equal(plan.source_format,'image_ocr');assert.equal(plan.periods.length,1);assert.equal(plan.periods[0].lane,'debit');assert.equal(plan.movements.length,3);assert.deepEqual([...new Set(plan.movements.map(move=>move.ocr_evidence.page_number))].sort(),[1,2]);assert.equal(plan.ocr_evidence.page_count,3);
    assert.ok(plan.warnings.some(warning=>warning.includes('investments')));assert.ok(plan.movements.every(move=>move.ocr_evidence?.id&&move.ocr_evidence?.words?.length));
    assert.equal(Object.keys(plan.summary_ocr_evidence).length,9);    assert.match(await evaluate('[...document.querySelectorAll("#financial-plan details summary")].map(x=>x.textContent).join("|")'),/evidencia OCR/i);
    const original=await evaluate(`fetch(document.querySelector('#financial-plan details a').href).then(r=>({ok:r.ok,type:r.headers.get('content-type')}))`);assert.equal(original.ok,true);assert.match(original.type,/^image\//);const pageResults=await evaluate("Promise.all([...document.querySelectorAll('#financial-plan a.ocr-page-link')].map(a=>fetch(a.href).then(r=>({ok:r.ok,type:r.headers.get('content-type')}))))");assert.equal(pageResults.length,3);assert.ok(pageResults.every(page=>page.ok&&page.type==='image/png'));
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La revisión desktop desborda el ancho');
    fs.mkdirSync('artifacts',{recursive:true});fs.writeFileSync('artifacts/openbank-image-desktop.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(150);assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La revisión móvil desborda el ancho');
    fs.writeFileSync('artifacts/openbank-image-mobile.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await evaluate('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
    const audit=await evaluate(`fetch('/api/documents/${setup.id}/confirmed').then(r=>r.json())`);assert.equal(audit.audit_only,true);assert.ok(audit.ocr_evidence?.lines?.length);assert.ok(audit.movements.every(move=>move.ocr_evidence?.text));
    assert.equal(await evaluate('document.querySelector("#confirm").hidden'),true);assert.deepEqual(errors,[]);
    console.log('Openbank TIFF multipágina Chrome: columnas por página, conciliación, evidencia física, confirmación y auditoría; escritorio/móvil aprobados.');
  } finally {
    try{ws?.close();}catch{}try{browser?.kill();}catch{}try{app?.kill();}catch{}try{fs.rmSync(profile,{recursive:true,force:true});}catch{}
  }
})().catch(error=>{console.error(error.stack||error);process.exitCode=1;});
