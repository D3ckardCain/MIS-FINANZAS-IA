'use strict';
const {spawn,spawnSync}=require('node:child_process');
const fs=require('node:fs');const os=require('node:os');const path=require('node:path');
const assert=require('node:assert/strict');
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const timeout=(promise,ms=30000)=>Promise.race([promise,new Promise((_,reject)=>setTimeout(()=>reject(Error('Tiempo de espera agotado')),ms))]);
(async()=>{
  assert.equal(typeof WebSocket,'function','La prueba requiere Node con WebSocket nativo');
  const candidates=process.platform==='win32'?[path.join(process.env.PROGRAMFILES||'C:/Program Files','Google/Chrome/Application/chrome.exe'),path.join(process.env['PROGRAMFILES(X86)']||'C:/Program Files (x86)','Google/Chrome/Application/chrome.exe'),path.join(process.env.LOCALAPPDATA||'','Google/Chrome/Application/chrome.exe')]:[];
  const finder=process.platform==='win32'?'where.exe':'which';
  const chrome=process.env.CHROME_BIN||candidates.find(bin=>fs.existsSync(bin))||['google-chrome','google-chrome-stable','chromium','chromium-browser'].find(bin=>spawnSync(finder,[bin]).status===0);
  assert.ok(chrome,'Chrome no está instalado en este ejecutor');
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'batch-upload-chrome-'));
  let app,browser,ws,closeBrowser;
  try{
    app=spawn(process.env.FINANZAS_TEST_PYTHON||'python3',['-m','tests.browser_batch_upload_fixture'],{stdio:['ignore','pipe','pipe']});
    const startup=await timeout(new Promise((resolve,reject)=>{let output='';app.stdout.on('data',chunk=>{output+=chunk;const match=output.match(/TEST_URL=(http:\/\/127\.0\.0\.1:\d+)/);if(match)resolve({url:match[1]});});app.on('error',reject);app.on('exit',()=>reject(Error('Servidor de prueba detenido')));}));
    browser=spawn(chrome,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{detached:true,stdio:['ignore','ignore','pipe']});
    const endpoint=await timeout(new Promise((resolve,reject)=>{let output='';browser.stderr.on('data',chunk=>{output+=chunk;const match=output.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(match)resolve(match[1]);});browser.on('error',reject);browser.on('exit',()=>reject(Error('Chrome de prueba detenido')));}));
    ws=new WebSocket(endpoint);await timeout(new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});}));
    let sequence=0;const pending=new Map(),errors=[];
    ws.addEventListener('message',event=>{const message=JSON.parse(event.data);if(message.id){const task=pending.get(message.id);pending.delete(message.id);if(task)(message.error?task.reject(Error(task.method+': '+message.error.message)):task.resolve(message.result));}else if(message.method==='Runtime.exceptionThrown')errors.push(message.params.exceptionDetails.text);});
    const send=(method,params={},sessionId)=>timeout(new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject,method});ws.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));}));
    closeBrowser=()=>send('Browser.close');
    const {targetId}=await send('Target.createTarget',{url:'about:blank'}),{sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
    const cmd=(method,params={})=>send(method,params,sessionId);
    const evaluate=async expression=>{const response=await cmd('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(response.exceptionDetails)throw Error(response.exceptionDetails.exception?.description||response.exceptionDetails.text);return response.result.value;};
    const until=async expression=>{for(let i=0;i<300;i++){if(await evaluate(expression))return;await delay(100);}throw Error('No se cumplió condición: '+expression);};
    await cmd('Runtime.enable');await cmd('Page.enable');
    await cmd('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
    await cmd('Page.navigate',{url:startup.url});await until('document.querySelector("#file")!==null&&typeof state!=="undefined"&&!!state?.token');
    assert.equal(await evaluate('document.querySelector("#file").multiple'),true);
    await evaluate('(()=>{const original=window.fetch.bind(window);let upload=0;window.fetch=async(input,init={})=>{const url=new URL(typeof input==="string"?input:input.url,location.href);if(url.pathname==="/api/upload"){upload++;return new Response(JSON.stringify({id:upload===3?"doc-1":"doc-"+upload,duplicate:upload===3}),{headers:{"Content-Type":"application/json"}});}if(url.pathname==="/api/state"){if(window.failNextState){window.failNextState=false;return new Response(JSON.stringify({error:"simulated refresh failure"}),{status:503,headers:{"Content-Type":"application/json"}});}const response=await original(input,init);const data=await response.json();data.documents=[{id:"doc-1",filename:"Plata abril ficticio.pdf",institution:"plata",products:[],periods:[["2026-04-01","2026-04-30"]],review:"pending",issues:0},{id:"doc-2",filename:"Plata mayo ficticio.pdf",institution:"plata",products:[],periods:[["2026-05-01","2026-05-31"]],review:"pending",issues:0}];return new Response(JSON.stringify(data),{headers:{"Content-Type":"application/json"}});}return original(input,init);};const input=document.querySelector("#file");Object.defineProperty(input,"files",{configurable:true,value:[{name:"Plata abril ficticio.pdf",size:2000},{name:"Plata mayo ficticio.pdf",size:2000},{name:"Copia repetida ficticia.pdf",size:2000},{name:"demasiado-grande.pdf",size:33*1024*1024}]});input.dispatchEvent(new Event("change",{bubbles:true}));return true})()');
    await until('document.querySelector("#batch-result h2")?.textContent.includes("2 nuevos, 1 repetidos, 1 pendientes")');
    assert.equal(await evaluate('document.querySelectorAll("#documents tr").length'),2);
    assert.equal(await evaluate('document.querySelectorAll("#batch-result li").length'),4);
    assert.match(await evaluate('document.querySelector("#batch-result li:last-child").textContent'),/32 MiB/);
    await evaluate('(()=>{window.failNextState=true;const input=document.querySelector("#file");Object.defineProperty(input,"files",{configurable:true,value:[{name:"Plata guardado sin refresh.pdf",size:1000}]});input.dispatchEvent(new Event("change",{bubbles:true}));return true})()');
    await until('document.querySelector("#batch-result h2")?.textContent.includes("1 nuevos, 0 repetidos, 0 pendientes")');
    assert.match(await evaluate('document.querySelector("#notice").textContent'),/no se pudo actualizar la bandeja/i);
    await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
    await delay(150);
    const dimensions=await evaluate('({width:innerWidth,scroll:document.documentElement.scrollWidth,batch:document.querySelector("#batch-result").getBoundingClientRect().width})');
    assert.ok(dimensions.scroll<=dimensions.width+1,JSON.stringify(dimensions));
    assert.ok(dimensions.batch<=dimensions.width+1,JSON.stringify(dimensions));
    assert.deepEqual(errors,[]);
    console.log('Chrome batch upload desktop/mobile OK: 2 nuevos, 1 repetido, 1 pendiente');
  }finally{
    if(browser){const closed=browser.exitCode!==null?Promise.resolve():new Promise(resolve=>browser.once('exit',resolve));if(closeBrowser)await Promise.race([closeBrowser().catch(()=>{}),delay(1000)]);try{process.kill(process.platform==='win32'?browser.pid:-browser.pid,'SIGTERM');}catch(error){if(error.code!=='ESRCH')throw error;}await Promise.race([closed,delay(2000)]);}
    if(ws)ws.close();if(app)app.kill();try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:3,retryDelay:200});}catch(error){if(!['ENOTEMPTY','EBUSY'].includes(error.code))throw error;console.log('Perfil sintético temporal pendiente de limpieza.');}
  }
})().catch(error=>{console.error(error);process.exitCode=1;});