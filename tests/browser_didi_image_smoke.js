'use strict';
const {spawn,spawnSync}=require('node:child_process');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const assert=require('node:assert/strict');
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const timeout=(promise,ms=60000)=>Promise.race([promise,new Promise((_,reject)=>setTimeout(()=>reject(Error('Tiempo de espera agotado')),ms).unref())]);

(async()=>{
  assert.equal(typeof WebSocket,'function','La prueba requiere WebSocket nativo de Node');
  const candidates=process.platform==='win32'?[path.join(process.env.PROGRAMFILES||'C:/Program Files','Google/Chrome/Application/chrome.exe'),path.join(process.env['PROGRAMFILES(X86)']||'C:/Program Files (x86)','Google/Chrome/Application/chrome.exe'),path.join(process.env.LOCALAPPDATA||'','Google/Chrome/Application/chrome.exe')]:[];
  const finder=process.platform==='win32'?'where.exe':'which';
  const chrome=process.env.CHROME_BIN||candidates.find(fs.existsSync)||['google-chrome','google-chrome-stable','chromium','chromium-browser'].find(bin=>spawnSync(finder,[bin]).status===0);
  assert.ok(chrome,'Chrome no está instalado');
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'didi-image-chrome-'));let app,browser,ws;
  try {
    app=spawn(process.env.FINANZAS_TEST_PYTHON||'python3',['-m','tests.browser_didi_image_fixture'],{stdio:['ignore','pipe','pipe']});
    const setup=await timeout(new Promise((resolve,reject)=>{let out='';app.stdout.on('data',chunk=>{out+=chunk;const url=out.match(/DIDI_IMAGE_URL=(http:\/\/127\.0\.0\.1:\d+)/),id=out.match(/DIDI_IMAGE_DOC=("[^"]+")/);if(url&&id)resolve({url:url[1],id:JSON.parse(id[1])});});app.on('error',reject);app.on('exit',()=>reject(Error('Servidor de prueba detenido')));}));
    browser=spawn(chrome,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{detached:true,stdio:['ignore','ignore','pipe']});
    const endpoint=await timeout(new Promise((resolve,reject)=>{let out='';browser.stderr.on('data',chunk=>{out+=chunk;const match=out.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(match)resolve(match[1]);});browser.on('error',reject);browser.on('exit',()=>reject(Error('Chrome de prueba detenido')));}));
    ws=new WebSocket(endpoint);await timeout(new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});}));
    let sequence=0;const pending=new Map(),errors=[];
    ws.addEventListener('message',event=>{const message=JSON.parse(event.data);if(message.id){const task=pending.get(message.id);pending.delete(message.id);if(task)(message.error?task.reject(Error(message.error.message)):task.resolve(message.result));}else if(message.method==='Runtime.exceptionThrown')errors.push(message.params.exceptionDetails.text);});
    const send=(method,params={},sessionId)=>timeout(new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));}));
    const {targetId}=await send('Target.createTarget',{url:'about:blank'}),{sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
    const command=(method,params={})=>send(method,params,sessionId);
    await command('Runtime.enable');await command('Page.enable');
    const evaluate=async expression=>{const result=await command('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(result.exceptionDetails)throw Error(result.result.exception?.description||result.exceptionDetails.text);return result.result.value;};
    const until=async expression=>{for(let index=0;index<300;index++){if(await evaluate(expression))return;await delay(100);}throw Error('No se cumplió: '+expression);};
    await command('Page.navigate',{url:setup.url});await until(`typeof state!=="undefined"&&state.documents.some(document=>document.id===${JSON.stringify(setup.id)})`);
    await evaluate(`openDocument(${JSON.stringify(setup.id)})`);await until(`current?.id===${JSON.stringify(setup.id)}&&current?.result?.institution==='didi'`);
    await evaluate('document.querySelector("#prepare").click()');await until('financialPlan?.can_confirm===true&&!document.querySelector("#confirm").hidden');
    const plan=await evaluate('financialPlan');assert.equal(plan.source_format,'image_ocr');assert.equal(plan.periods.length,1);assert.equal(plan.periods[0].shared_account,true);
    assert.ok(plan.movements.every(movement=>movement.ocr_evidence?.id&&movement.ocr_evidence?.text));
    assert.ok(plan.summary_ocr_evidence.some(line=>line.text.includes('Rendimiento')));
    assert.match(await evaluate('[...document.querySelectorAll("#financial-plan details summary")].map(node=>node.textContent).join("|")'),/evidencia OCR/i);
    const original=await evaluate(`fetch(document.querySelector('#financial-plan details a').href).then(response=>({type:response.headers.get('content-type'),ok:response.ok}))`);assert.equal(original.ok,true);assert.match(original.type,/^image\//);
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La revisión desktop desborda el ancho');
    fs.mkdirSync('artifacts',{recursive:true});fs.writeFileSync('artifacts/didi-image-desktop.png',Buffer.from((await command('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await command('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await delay(150);
    assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'La revisión móvil desborda el ancho');
    fs.writeFileSync('artifacts/didi-image-mobile.png',Buffer.from((await command('Page.captureScreenshot',{format:'png',captureBeyondViewport:true})).data,'base64'));
    await evaluate('document.querySelector("#confirm").click()');await until('financialPlan?.status==="imported"');
    const audit=await evaluate(`fetch('/api/documents/${setup.id}/confirmed').then(response=>response.json())`);
    assert.equal(audit.audit_only,true);assert.ok(audit.ocr_evidence?.lines?.length);assert.ok(audit.movements.every(movement=>movement.ocr_evidence?.id));
    assert.equal(await evaluate('document.querySelector("#confirm").hidden'),true);assert.deepEqual(errors,[]);
    console.log('DiDi imagen Chrome: plan compartido, resumen y movimientos con evidencia OCR, original, confirmación/auditoría; escritorio y móvil sin desbordamiento.');
  } finally {
    try{ws?.close();}catch{}
    try{browser?.kill();}catch{}
    try{app?.kill();}catch{}
    try{fs.rmSync(profile,{recursive:true,force:true});}catch{}
  }
})().catch(error=>{console.error(error.stack||error);process.exitCode=1;});
