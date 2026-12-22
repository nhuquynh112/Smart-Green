const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
function setup(sharedStorage=new Map(),sessionHandler=null){
  const elements=new Map();
  const el=id=>{if(!elements.has(id))elements.set(id,{value:'',textContent:'',classList:{add(){},remove(){}}});return elements.get(id);};
  let posts=0, finishPost, chart, lightChart, getError=false, hangGet=false;
  const requests=[],timers=new Map();let timerId=0;
  function Chart(element,config){Object.assign(this,config);this.update=()=>{};if(element===el('historyChart'))chart=this;else lightChart=this;}
  const data={control_limits:{manual_max_ms:1000},device:{device_id:'garden',connected:true,last_seen_at:new Date().toISOString()},latest:{mode:'OFF',water_ok:true,soil_valid:true,clock_ready:true,commissioned:true,received_at:new Date().toISOString(),measured_at:new Date().toISOString()},commands:[]};
  const context={Uint8Array,crypto:require('node:crypto').webcrypto,localStorage:{getItem:k=>sharedStorage.get(k)||null,setItem:(k,v)=>sharedStorage.set(k,v),removeItem:k=>sharedStorage.delete(k)},document:{getElementById:el,activeElement:null},window:{Chart,confirm:()=>false},Chart,sessionStorage:{getItem:()=> 'test',setItem(){},removeItem(){}},Date,Number,Math,JSON,encodeURIComponent,AbortController,setTimeout(fn){timers.set(++timerId,fn);return timerId;},clearTimeout(id){timers.delete(id);},setInterval(){},fetch:async(url,options)=>{
    if(url.includes('/sessions')&&sessionHandler)return sessionHandler(url,options);
    if(options.method==='POST'){posts++;const seq=posts;await new Promise((resolve,reject)=>{finishPost=resolve;requests.push({resolve,reject,body:JSON.parse(options.body)});options.signal.addEventListener('abort',()=>reject(new Error('aborted')));});return {ok:true,status:201,json:async()=>({command_seq:seq})};}
    if(hangGet)await new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new Error('aborted'))));
    if(getError)throw new Error('NetworkError');
    for(const c of data.commands){if(!c.request_id)c.request_id=requests[c.command_seq-1]?.body.request_id;}
    if(url.includes('/requests/')){const c=data.commands.find(c=>c.request_id===url.split('/').at(-1));return {ok:!!c,status:c?200:404,json:async()=>c||{detail:'not found'}};}
    return {ok:true,status:200,json:async()=>data};
  }};
  let source=fs.readFileSync('backend/static/index.html','utf8').split('<script>').at(-1).split('</script>')[0];
  source=source.replace(/loadDevices\(\)\.catch\(e=>notice\(e.message,'error'\)\);setInterval\([^\n]+/,'');
  source=source.replace('})();',"globalThis.apiTest={render,createCommand,refresh,select(id){selected=id;}};})();");
  el('waterSeconds').value='0.5';vm.runInNewContext(source,context);context.apiTest.select('garden');
  const render=context.apiTest.render;context.apiTest.render=d=>{for(const c of d.commands||[]){if(!c.request_id)c.request_id=requests[c.command_seq-1]?.body.request_id;}return render(d);};context.apiTest.render(data);
  return {confirm(value){context.window.confirm=()=>value;},sharedStorage,requests,timers,hangGet(value){hangGet=value;},expire(){for(const fn of [...timers.values()])fn();},failGet(value){getError=value;},chart:()=>chart,lightChart:()=>lightChart,api:context.apiTest,el,data,posts:()=>posts,finish:()=>finishPost()};
}
test('polling preserves an edited mode and OFF blocks WATER',()=>{
 const s=setup();s.el('modeSelect').value='MANUAL';s.el('modeSelect').onchange();s.api.render(s.data);
 assert.equal(s.el('modeSelect').value,'MANUAL');assert.equal(s.el('modeNow').textContent,'OFF');assert.equal(s.el('waterBtn').disabled,true);
});
test('one in-flight command, ACK rejection remains visible after polling',async()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.api.render(s.data);
 const first=s.api.createCommand({kind:'WATER',duration_ms:500});
 await s.api.createCommand({kind:'WATER',duration_ms:500});assert.equal(s.posts(),1);
 assert.equal(s.el('waterBtn').disabled,true);
 s.finish();await first;
 assert.match(s.el('commandFeedback').textContent,/đang chờ/);
 s.data.commands=[{command_seq:1,status:'ACKED',ack_result:'cooldown'}];s.api.render(s.data);s.api.render(s.data);
 assert.match(s.el('commandFeedback').textContent,/thời gian nghỉ/);
});
test('expired command reports expiry rather than success',async()=>{
 const s=setup();const request=s.api.createCommand({kind:'SET_MODE',mode:'MANUAL'});s.finish();await request;
 s.data.commands=[{command_seq:1,status:'EXPIRED'}];s.api.render(s.data);
 assert.match(s.el('commandFeedback').textContent,/hết hạn/);
});
test('cooldown telemetry locks watering, then expires without another click',()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.data.latest.received_at=new Date().toISOString();s.data.latest.payload={cooldown_remaining_ms:600000};s.api.render(s.data);
 assert.equal(s.el('waterBtn').disabled,true);assert.match(s.el('waterLock').textContent,/Đang nghỉ/);
 s.data.latest.payload.cooldown_remaining_ms=0;s.api.render(s.data);assert.equal(s.el('waterBtn').disabled,false);
});
test('a newer mode ACK updates controls without waiting for periodic telemetry',()=>{
 const s=setup();s.data.latest.received_at=new Date().toISOString();s.data.latest.uptime_ms=60000;s.data.latest.last_command_seq=1;
 s.data.commands=[{command_seq:2,kind:'SET_MODE',mode:'MANUAL',ack_result:'mode_set',status:'ACKED',issued_at:Math.floor(Date.now()/1000)}];s.api.render(s.data);
 assert.match(s.el('modeNow').textContent,/MANUAL/);assert.equal(s.el('waterBtn').disabled,true);
 s.data.latest.mode='MANUAL';s.data.latest.last_command_seq=2;s.api.render(s.data);assert.equal(s.el('waterBtn').disabled,false);
 s.data.latest.mode='OFF';
 s.data.latest.uptime_ms=0;s.data.latest.received_at=new Date(Date.now()+10000).toISOString();s.api.render(s.data);
 assert.equal(s.el('modeNow').textContent,'OFF');assert.equal(s.el('waterBtn').disabled,true);
});
test('quota blocks watering and displays the actual firmware limit',()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.data.latest.payload={quota_starts:4,quota_limit_starts:4,quota_reserved_ms:2000,quota_limit_ms:4000};s.api.render(s.data);
 assert.equal(s.el('waterBtn').disabled,true);assert.match(s.el('statDaily').textContent,/4 \/ 4/);
 assert.equal(s.el('statWater').textContent,'Chưa hiệu chuẩn');
});

test('OFF does not show the automatic cooldown as a manual watering wait',()=>{
 const s=setup();s.data.latest.payload={cooldown_remaining_ms:600000};s.api.render(s.data);
 assert.equal(s.el('waterBtn').disabled,true);
 assert.doesNotMatch(s.el('waterLock').textContent,/Đang nghỉ/);
 assert.match(s.el('waterLock').textContent,/MANUAL/);
});
test('chart preserves elapsed time and breaks missing-data intervals',()=>{
 const s=setup();const t=Date.now();
 s.data.history=[0,30000,300000].map(offset=>({measured_at:new Date(t+offset).toISOString(),soil_valid:true,soil_pct:20,air_valid:true,temperature_c:30}));
 s.api.render(s.data);const chart=s.chart();
 assert.equal(chart.options.scales.x.type,'linear');
 const points=chart.data.datasets[0].data;
 assert.equal(points.length,4);assert.equal(points[2].y,null);
 assert.equal(points[3].x-points[0].x,300000);
});
test('device and command strings render as text instead of HTML',()=>{
 const s=setup();const unsafe='<img src=x onerror=alert(1)>';
 s.data.latest.boot_id=unsafe;s.data.commands=[{command_seq:1,kind:unsafe,status:'ACKED',ack_result:unsafe}];
 s.data.watering_events=[{source:unsafe,reason:unsafe,actual_ms:500}];s.api.render(s.data);
 for(const id of ['hardwareGrid','commandsBody','eventsBody']){
  assert.doesNotMatch(s.el(id).innerHTML,/<img/);assert.match(s.el(id).innerHTML,/&lt;img/);
 }
});

test('chart excludes overnight history and retains a single current sample',()=>{
 const s=setup();const end=Date.now();
 s.data.history=[-12*3600000,0].map(offset=>({measured_at:new Date(end+offset).toISOString(),soil_valid:true,soil_pct:1,air_valid:true,temperature_c:31.7}));
 s.api.render(s.data);const chart=s.chart();
 assert.equal(chart.data.datasets[0].data.length,1);
 assert.equal(chart.data.datasets[0].data[0].x,end);
 assert.equal(chart.options.scales.x.min,end-1800000);
 assert.equal(chart.options.scales.x.max,end);
});

test('zero count limit permits manual starts but still enforces time budget',()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.data.latest.payload={quota_starts:20,quota_limit_starts:0,quota_reserved_ms:4000,quota_limit_ms:20000};s.api.render(s.data);
 assert.equal(s.el('waterBtn').disabled,false);assert.match(s.el('statDaily').textContent,/Không giới hạn số lần/);
 s.data.latest.payload.quota_reserved_ms=20000;s.api.render(s.data);assert.equal(s.el('waterBtn').disabled,true);
});

test('failed refresh locks WATER and clears only its notice on recovery',async()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.api.render(s.data);
 assert.equal(s.el('waterBtn').disabled,false);
 s.failGet(true);await s.api.refresh();assert.equal(s.el('waterBtn').disabled,true);
 assert.match(s.el('notice').textContent,/NetworkError/);
 s.failGet(false);await s.api.refresh();assert.equal(s.el('waterBtn').disabled,false);
 assert.equal(s.el('notice').className,'notice');
});

test('changing device cannot send WATER using the previous device readiness',async()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.api.render(s.data);
 s.api.select('different-device');await s.api.createCommand({kind:'WATER',duration_ms:500});
 assert.equal(s.posts(),0);
});


test('hung refresh times out, locks WATER, and polling recovers',async()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.api.render(s.data);s.hangGet(true);
 const request=s.api.refresh();s.expire();await request;
 assert.equal(s.el('waterBtn').disabled,true);assert.match(s.el('notice').textContent,/10 giây/);
 s.hangGet(false);await s.api.refresh();assert.equal(s.el('waterBtn').disabled,false);assert.equal(s.timers.size,0);
});
test('lost POST response reconciles the exact persisted request identity',async()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.api.render(s.data);
 const request=s.api.createCommand({kind:'WATER',duration_ms:500});s.expire();await request;
 await s.api.createCommand({kind:'WATER',duration_ms:500});assert.equal(s.posts(),1);assert.equal(s.el('waterBtn').disabled,true);
 s.data.commands=[{command_seq:1,kind:'WATER',duration_ms:500,status:'ACKED',ack_result:'started'}];await s.api.refresh();
 assert.equal(s.el('waterBtn').disabled,false);assert.match(s.el('commandFeedback').textContent,/Lệnh #1/);
});
test('late WATER response cannot replace newer STOP tracking',async()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.api.render(s.data);
 const water=s.api.createCommand({kind:'WATER',duration_ms:500});
 const stop=s.api.createCommand({kind:'STOP'});
 s.requests[1].resolve();await stop;s.requests[0].resolve();await water;
 assert.match(s.el('commandFeedback').textContent,/#2/);
 s.data.commands=[{command_seq:2,kind:'STOP',status:'ACKED',ack_result:'stopped'}];s.api.render(s.data);
 assert.match(s.el('commandFeedback').textContent,/tắt đầu ra/);
});

test('uncertain WATER ignores unrelated commands and still permits STOP',async()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.api.render(s.data);
 const water=s.api.createCommand({kind:'WATER',duration_ms:500});s.expire();await water;
 s.data.commands=[{command_seq:2,kind:'SET_MODE',mode:'MANUAL',status:'ACKED',ack_result:'mode_set'}];await s.api.refresh();
 assert.equal(s.el('waterBtn').disabled,true);
 const stop=s.api.createCommand({kind:'STOP'});assert.equal(s.posts(),2);s.finish();await stop;
 assert.match(s.el('commandFeedback').textContent,/#2/);
});

test('reload and another tab retain pending identity without a second POST',async()=>{
 const first=setup();first.data.latest.mode='MANUAL';first.api.render(first.data);
 const request=first.api.createCommand({kind:'WATER',duration_ms:500});
 const id=first.requests[0].body.request_id;
 const reload=setup(first.sharedStorage);reload.data.latest.mode='MANUAL';reload.api.render(reload.data);
 await reload.api.createCommand({kind:'WATER',duration_ms:500});assert.equal(reload.posts(),0);
 // Same contents but another request identity must never unlock this request.
 reload.data.commands=[{command_seq:10,request_id:'other-request-id',kind:'WATER',duration_ms:500,status:'ACKED',ack_result:'started'}];
 await reload.api.refresh();assert.equal(reload.el('waterBtn').disabled,true);
 reload.data.commands=[{command_seq:11,request_id:id,kind:'WATER',duration_ms:500,status:'ACKED',ack_result:'started'}];
 await reload.api.refresh();assert.equal(reload.el('waterBtn').disabled,false);
 assert.equal(first.sharedStorage.size,0);
 first.finish();await request;
});


test('a STOP resolved in another tab clears the original tab uncertainty',async()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.api.render(s.data);
 const first=s.api.createCommand({kind:'WATER',duration_ms:500});s.expire();await first;
 assert.equal(s.el('waterBtn').disabled,true);
 // Another tab has reconciled STOP and removed the shared pending request.
 s.sharedStorage.clear();s.data.latest.mode='OFF';s.data.commands=[];
 await s.api.refresh();s.el('modeSelect').value='MANUAL';s.el('modeSelect').onchange();
 assert.equal(s.el('modeBtn').disabled,false);
});
test('mode-specific UI and actual AI model metadata',()=>{
 const s=setup();s.data.latest.mode='OFF';s.api.render(s.data);
 assert.equal(s.el('manualControls').hidden,true);assert.match(s.el('modeGuidance').textContent,/Đã tắt/);
 s.data.latest.mode='MANUAL';s.api.render(s.data);assert.equal(s.el('manualControls').hidden,false);
 s.data.latest.mode='AUTO';s.data.latest.payload={quota_limit_ms:20000,quota_reserved_ms:1000};
 s.data.latest_ai={status:'available',model:'random_forest',predicted_soil_pct:30,horizon_minutes:60};s.api.render(s.data);
 assert.equal(s.el('manualControls').hidden,true);assert.match(s.el('predictionReason').textContent,/Random Forest/);
 assert.doesNotMatch(s.el('predictionReason').textContent,/Linear Regression/);
 assert.match(s.el('modeGuidance').textContent,/19 giây/);
});

test('automatic session retries keep identity and finishing protects unsaved notes',async()=>{
 const shared=new Map(),calls=[];let lost=true;
 const row={session_id:'a'.repeat(32),device_id:'garden',revision:1,name:'W-auto',start:'2026-11-14T01:00:00Z',end:null,calibration_id:'cal',events:[],unknown_intervals:[],notes:'',history_complete:false};
 const s=setup(shared,async(url,options)=>{
   calls.push({url,body:JSON.parse(options.body)});
   if(lost){lost=false;throw new Error('NetworkError');}
   row.session_id=url.split('/').at(-2);
   if(url.endsWith('/finish')){row.end='2026-11-14T02:00:00Z';row.revision=2;}
   return {ok:true,status:200,json:async()=>({...row})};
 });
 await s.el('sessionAutoStart').onclick();
 await s.el('sessionAutoStart').onclick();
 assert.equal(calls[0].url,calls[1].url);
 assert.equal(s.el('sessionName').value,'W-auto');
 assert.equal(s.el('sessionAutoFinish').disabled,false);
 s.el('sessionNotes').value='unsaved hand watering';
 await s.el('sessionAutoFinish').onclick();assert.equal(calls.length,2);
 assert.match(s.el('sessionMessage').textContent,/Lưu các chỉnh sửa/);
 s.el('sessionNotes').value='';
 await s.el('sessionAutoFinish').onclick();assert.equal(calls[2].body.revision,1);
 assert.equal(s.el('sessionAutoFinish').disabled,true);
 assert.equal(s.el('sessionReviewed').checked,false);assert.equal(s.posts(),0);
});

test('light chart uses ADC, breaks gaps and suppresses stale or saturated trends',()=>{
 const s=setup();s.api.select('garden-01');
 const now=Date.now();s.data.history=Array.from({length:11},(_,i)=>({measured_at:new Date(now-(10-i)*30000).toISOString(),boot_id:'b',light_raw:600+i*10}));
 s.api.render(s.data);assert.match(s.el('lightTrend').textContent,/Biến thiên ADC/);
 assert.equal(s.lightChart().options.scales.y.max,4095);
 assert.match(s.lightChart().data.datasets[0].label,/ADC/);
 s.data.history.at(-1).light_raw=4095;s.api.render(s.data);assert.match(s.el('lightTrend').textContent,/bão hòa/);
 s.data.history.at(-1).light_raw=null;s.api.render(s.data);assert.match(s.el('lightTrend').textContent,/Chưa có/);
 s.data.history=[s.data.history[0],{...s.data.history.at(-1),light_raw:700}];s.api.render(s.data);
 assert.ok(s.lightChart().data.datasets[0].data.some(p=>p.y===null));assert.match(s.el('lightTrend').textContent,/khoảng thiếu/);
 s.data.history=s.data.history.map(p=>({...p,measured_at:new Date(Date.parse(p.measured_at)-600000).toISOString()}));s.api.render(s.data);assert.match(s.el('lightTrend').textContent,/đã cũ/);
});

test('dashboard HTML element IDs are unique',()=>{
  const html=fs.readFileSync('backend/static/index.html','utf8').split('<script>')[0];
  const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(match=>match[1]);
  const duplicates=ids.filter((id,index)=>ids.indexOf(id)!==index);
  assert.deepEqual(duplicates,[]);
  assert.equal(ids.filter(id=>id==='lightChart').length,1);
});

test('offline chart and source-aware evaluation caption',()=>{
 const html=fs.readFileSync('backend/static/index.html','utf8');
 assert.ok(html.includes('src="/static/vendor/chart.umd-4.4.7.min.js"'));
 assert.ok(!/<script[^>]+src="https?:/.test(html));
 assert.ok(fs.existsSync('backend/static/vendor/Chart.js-LICENSE.md'));
 const s=setup();
 for(const origin of ['real','synthetic',null]){
  s.data.model_evaluation=origin?{data_origin:origin,test_mae:{}}:null;
  s.api.render(s.data);
  assert.match(s.el('evaluationScope').textContent,origin==='real'?/thực nghiệm/:origin==='synthetic'?/giả lập/:/Chưa có/);
 }
});


test('manual UI uses lower backend cap and rejects direct oversized submission',async()=>{
 const s=setup();s.data.latest.mode='MANUAL';s.data.latest.payload={max_pulse_ms:3000};s.api.render(s.data);
 assert.equal(s.el('waterSeconds').max,1);assert.match(s.el('manualLimit').textContent,/0,1–1/);
 s.el('waterSeconds').value='3';s.el('waterSeconds').oninput();assert.equal(s.el('waterBtn').disabled,true);
 await s.api.createCommand({kind:'WATER',duration_ms:3000});assert.equal(s.posts(),0);
 assert.match(s.el('notice').textContent,/tối đa hiện tại là 1/);
 s.data.latest.payload.max_pulse_ms=300;s.api.render(s.data);assert.equal(s.el('waterSeconds').max,0.3);
});
test('missing limits fail closed and changing devices resets maximum',()=>{
 const s=setup();s.data.latest.mode='MANUAL';delete s.data.control_limits;s.api.render(s.data);
 assert.equal(s.el('waterBtn').disabled,true);assert.equal(s.el('waterSeconds').max,0);
 s.data.control_limits={manual_max_ms:1000};s.api.render(s.data);assert.equal(s.el('waterBtn').disabled,false);
});
test('AUTO explains known tank cooldown and insufficient pulse budget without inventing thresholds',()=>{
 const s=setup();s.data.latest.mode='AUTO';s.data.latest.water_ok=false;
 s.data.latest.payload={cooldown_remaining_ms:300000,quota_scope:'AUTO',quota_limit_ms:20000,quota_reserved_ms:18000,auto_pulse_ms:3000};
 s.api.render(s.data);const msg=s.el('modeGuidance').textContent;
 assert.match(msg,/phao/);assert.match(msg,/đang nghỉ/);assert.match(msg,/không đủ xung 3/);assert.match(msg,/chưa báo đủ/);
 s.data.latest.received_at=new Date(Date.now()-180000).toISOString();s.api.render(s.data);
 assert.match(s.el('modeGuidance').textContent,/Chưa có mẫu mới/);assert.doesNotMatch(s.el('modeGuidance').textContent,/đang nghỉ/);
});
test('pending event alone means syncing rather than failure',()=>{
 const s=setup();Object.assign(s.data.latest,{queued_events:1,storage_fault:false,clock_fault:false});s.api.render(s.data);
 assert.equal(s.el('syncStatus').textContent,'Đang đồng bộ');assert.doesNotMatch(s.el('syncStatus').className,/bad/);
 s.data.latest.storage_fault=true;s.api.render(s.data);assert.equal(s.el('syncStatus').textContent,'Cần kiểm tra');
});
test('soil jumps are advisory and null is not converted to zero',()=>{
 const s=setup();const now=Date.now();s.data.history=[{boot_id:'b',calibration_id:'c',soil_valid:true,soil_pct:0,measured_at:new Date(now-30000).toISOString()},{boot_id:'b',calibration_id:'c',soil_valid:true,soil_pct:55,measured_at:new Date(now).toISOString()}];
 s.api.render(s.data);assert.match(s.el('soilObservation').textContent,/đổi nhanh/);
 s.data.history[0].soil_pct=null;s.api.render(s.data);assert.equal(s.el('soilObservation').textContent,'');
});

test('offline OFF is historical, not a claim that physical output is off',()=>{
 const s=setup();s.data.device.connected=false;s.api.render(s.data);
 assert.match(s.el('modeGuidance').textContent,/không xác nhận trạng thái bơm/);
 assert.match(s.el('tankStatus').innerHTML,/đã cũ/);
});

test('float notification updates only float card with independent freshness and boot identity',()=>{
 const s=setup();s.data.latest.boot_id='b';s.data.latest.uptime_ms=100;
 s.data.latest.received_at=new Date(Date.now()-180000).toISOString();
 s.data.latest.measured_at=s.data.latest.received_at;
 s.data.float_status={boot_id:'b',uptime_ms:101,tank_ok:false,observed_at:new Date().toISOString()};
 s.api.render(s.data);assert.equal(s.el('tankValue').textContent,'Cảnh báo hết nước');
 assert.match(s.el('tankStatus').innerHTML,/Kiểm tra bình nước/);
 assert.match(s.el('soilStatus').innerHTML,/Chưa có mẫu mới/);
 s.data.float_status.observed_at=new Date(Date.now()-180000).toISOString();s.api.render(s.data);
 assert.match(s.el('tankStatus').innerHTML,/đã cũ/);
 s.data.float_status.boot_id='old';s.data.float_status.observed_at=new Date().toISOString();s.api.render(s.data);
 assert.equal(s.el('tankValue').textContent,'Đủ nước');
 assert.match(s.el('tankStatus').innerHTML,/đã cũ/);
});

function journalResponse(value){return {ok:true,status:200,json:async()=>value};}
function journalRow(){return {session_id:'b'.repeat(32),device_id:'garden',revision:1,name:'W08',start:'2026-11-24T02:50:01Z',end:null,calibration_id:'cal',events:[],unknown_intervals:[],observations:[],notes:'',history_complete:false};}
test('journal reload and selection preserve unsaved notes; dirty export is blocked',async()=>{
 const row=journalRow();let calls=0;
 const s=setup(new Map(),async()=>{calls++;return journalResponse([row]);});
 await s.el('sessionLoad').onclick();s.el('sessionNotes').value='watering at 10:00';
 await s.el('sessionLoad').onclick();assert.equal(calls,1);assert.equal(s.el('sessionNotes').value,'watering at 10:00');
 s.el('sessionSelect').value='';s.el('sessionSelect').onchange();assert.equal(s.el('sessionSelect').value,row.session_id);
 s.el('deviceSelect').value='other';s.el('deviceSelect').onchange();assert.equal(s.el('deviceSelect').value,'garden');
 await s.el('sessionExport').onclick();assert.equal(calls,1);assert.match(s.el('sessionMessage').textContent,/Lưu các chỉnh sửa/);
});
test('editing during a slow journal save retains the new draft and advances revision',async()=>{
 const row=journalRow();let complete;const bodies=[];
 const s=setup(new Map(),async(url,opts)=>{
  if(opts.method!=='PUT')return journalResponse([row]);
  const body=JSON.parse(opts.body);bodies.push(body);
  await new Promise(resolve=>complete=resolve);
  return journalResponse({...row,...body.document,revision:body.revision+1});
 });
 await s.el('sessionLoad').onclick();s.el('sessionNotes').value='first';
 const first=s.el('sessionSave').onclick();s.el('sessionNotes').value='second';complete();await first;
 assert.equal(s.el('sessionNotes').value,'second');assert.match(s.el('sessionMessage').textContent,/chỉnh sửa thêm/);
 const second=s.el('sessionSave').onclick();complete();await second;
 assert.equal(bodies[1].revision,2);assert.equal(bodies[1].document.notes,'second');
});
test('edits during a slow list request are not overwritten',async()=>{
 let complete;const s=setup(new Map(),async()=>{await new Promise(resolve=>complete=resolve);return journalResponse([journalRow()]);});
 const pending=s.el('sessionLoad').onclick();s.el('sessionName').value='W08 draft';complete();await pending;
 assert.equal(s.el('sessionName').value,'W08 draft');assert.match(s.el('sessionMessage').textContent,/giữ bản nháp/);
});
test('starting with edited fields gives explicit manual-save instructions',async()=>{
 let calls=0;const s=setup(new Map(),async()=>{calls++;return journalResponse([]);});
 await s.el('sessionLoad').onclick();s.el('sessionName').value='W08';
 await s.el('sessionAutoStart').onclick();assert.equal(calls,1);assert.match(s.el('sessionMessage').textContent,/Phiên mới chưa được bắt đầu/);
 const html=fs.readFileSync('backend/static/index.html','utf8');
 assert.ok(html.indexOf('id="sessionMessage"')<html.indexOf('id="sessionAutoStart"'));
});
test('explicit discard permits loading server journal after a revision conflict',async()=>{
 let calls=0;const s=setup(new Map(),async()=>{calls++;return journalResponse([journalRow()]);});
 await s.el('sessionLoad').onclick();s.el('sessionNotes').value='draft to discard';
 s.confirm(true);await s.el('sessionLoad').onclick();
 assert.equal(calls,2);assert.equal(s.el('sessionNotes').value,'');
});

test('real replay renders both horizons and never labels history as live',()=>{
 const s=setup();s.data.latest.data_origin='real';
 s.data.latest_ai={raw_output:{status:'available',data_origin:'real',mode:'replay',model:'persistence',available_at:new Date().toISOString(),forecasts:[{horizon_minutes:30,predicted_soil_pct:40},{horizon_minutes:60,predicted_soil_pct:40}],advice:'Kiểm tra đất trước khi tưới.'}};
 s.api.render(s.data);assert.match(s.el('predictionValue').textContent,/30 phút: 40%.*60 phút: 40%/);
 assert.match(s.el('aiState').textContent,/lịch sử/);assert.match(s.el('predictionReason').textContent,/Không phải dự báo hiện tại/);assert.doesNotMatch(s.el('academicLabel').textContent,/synthetic/);
 s.data.latest_ai.raw_output.mode='live';s.data.latest_ai.raw_output.available_at='2026-01-01T00:00:00Z';s.api.render(s.data);
 assert.match(s.el('aiState').textContent,/Kết quả cũ/);
});
test('real prediction submits saved session revision, mode and one-use review checkbox',async()=>{
 const row=journalRow();row.end='2026-11-24T14:26:53Z';
 const s=setup(new Map(),async()=>journalResponse([row]));s.data.latest.data_origin='real';s.api.render(s.data);
 await s.el('sessionLoad').onclick();s.el('sessionSelect').value=row.session_id;s.el('sessionSelect').onchange();
 s.el('historyComplete').checked=true;s.el('predictionMode').value='replay';
 const call=s.el('predictBtn').onclick();assert.equal(s.posts(),1);assert.equal(s.requests[0].body.mode,'replay');assert.equal(s.requests[0].body.session_id,row.session_id);assert.equal(s.requests[0].body.session_revision,1);assert.equal(s.requests[0].body.watering_history_complete,true);s.finish();await call;assert.equal(s.el('historyComplete').checked,false);
});


test('dashboard polling preserves explicit forecast review and never auto-confirms it',()=>{
 const s=setup();s.el('historyComplete').checked=true;
 s.data.device.watering_history_complete=false;
 for(let i=0;i<6;i++)s.api.render(s.data);
 assert.equal(s.el('historyComplete').checked,true);
 s.el('historyComplete').checked=false;s.data.device.watering_history_complete=true;
 s.api.render(s.data);assert.equal(s.el('historyComplete').checked,false);
});
test('switching prediction mode or reloading session clears the request review',async()=>{
 const row=journalRow();const s=setup(new Map(),async()=>journalResponse([row]));
 s.el('historyComplete').checked=true;s.el('predictionMode').onchange();
 assert.equal(s.el('historyComplete').checked,false);
 await s.el('sessionLoad').onclick();
 s.el('historyComplete').checked=true;s.el('sessionSelect').value=row.session_id;s.el('sessionSelect').onchange();
 assert.equal(s.el('historyComplete').checked,false);
});


test('real comparison labels fixed holdout and displays both MAE horizons without selecting a new model',()=>{
 const s=setup();s.data.device.device_id='garden-01';s.data.latest.data_origin='real';s.api.render(s.data);
 assert.match(s.el('modelMeta').textContent,/W08-R1.*338.*253/);
 assert.match(s.el('maeHead').innerHTML,/MAE 30 phút.*MAE 60 phút/);
 assert.match(s.el('maeBody').innerHTML,/0,377.*0,426/);
 assert.match(s.el('maeBody').innerHTML,/0,348.*0,515/);
 assert.match(s.el('evaluationScope').textContent,/không dùng để huấn luyện/);
 s.data.device.device_id='another-garden';s.api.render(s.data);
 assert.doesNotMatch(s.el('maeBody').innerHTML,/0,377/);
 s.data.latest.data_origin='synthetic';s.api.render(s.data);
 assert.doesNotMatch(s.el('maeHead').innerHTML,/MAE 60 phút/);
});

test('experimental model is separate from baseline and clears with history',()=>{
 const s=setup();s.data.latest_ai={raw_output:{data_origin:'real',mode:'replay',forecasts:[{horizon_minutes:30,predicted_soil_pct:40}],experimental:{status:'available',forecasts:[{horizon_minutes:30,predicted_soil_pct:38}],warning:'Chưa kiểm thử độc lập'}}};s.api.render(s.data);
 assert.match(s.el('experimentalResult').textContent,/Ridge AI thử nghiệm.*Dữ liệu lịch sử.*38/);
 assert.match(s.el('predictionValue').textContent,/40/);
 s.data.latest_ai=null;s.api.render(s.data);assert.equal(s.el('experimentalResult').textContent,'');
});

test('reloading a closed session preserves identity and watering journal',async()=>{
 const row=journalRow();row.end='2026-11-24T14:26:53Z';row.events=[{event_id:'water',started_at:'2026-11-24T04:00:00Z',ended_at:'2026-11-24T04:01:00Z',method:'hand',volume_ml:30}];
 const s=setup(new Map(),async()=>journalResponse([row]));
 await s.el('sessionLoad').onclick();s.el('sessionSelect').value=row.session_id;s.el('sessionSelect').onchange();
 await s.el('sessionLoad').onclick();assert.equal(s.el('sessionSelect').value,row.session_id);assert.equal(s.el('sessionName').value,row.name);
});
test('new draft cannot silently recreate an existing session without its events',async()=>{
 const row=journalRow();row.end='2026-11-24T14:26:53Z';let puts=0;
 const s=setup(new Map(),async(url,opts)=>{if(opts.method==='PUT')puts++;return journalResponse([row]);});
 await s.el('sessionLoad').onclick();s.el('sessionName').value=row.name;await s.el('sessionSave').onclick();
 assert.equal(puts,0);assert.match(s.el('sessionMessage').textContent,/trùng tên/);
});
