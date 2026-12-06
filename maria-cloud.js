// Maria cloud adapter: phone talks to Gemini directly using a short-lived token from Apps Script.
window.MARIA_API = window.MARIA_API || "";
async function mariaApi(body){const r=await fetch(window.MARIA_API,{method:'POST',body:JSON.stringify(body)});return r.json()}
async function agentsApi(body){const u=window.AGENTS_API||localStorage.getItem('agents_api');if(!u)return{ok:false,msg:'NO_API'};
 try{const r=await fetch(u,{method:'POST',body:JSON.stringify(body)});return await r.json()}catch(e){return{ok:false,msg:'Internet ya server ka masla'}}}
class MariaSocket{
 constructor(pin,extra,opts){this.pin=pin;this.extra=extra||{};this.opts=opts||{};this.readyState=0;this.binaryType='arraybuffer';setTimeout(()=>this._go(),0)}
 _text(o){this.onmessage&&this.onmessage({data:JSON.stringify(o)})}
 async _go(){let r;try{r=await mariaApi({...this.extra,action:'start',pin:this.pin})}catch(e){r={ok:false,msg:'Internet ya server ka masla'}}
  if(!r.ok){this.readyState=3;this._text({type:'error',msg:r.msg||'Error'});this.onclose&&this.onclose();return}
  const g=new WebSocket('wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1alpha.GenerativeService.BidiGenerateContentConstrained?access_token='+encodeURIComponent(r.token));
  this.g=g;
  let setup=r.setup;this._custom=false;
  if(this.opts.setup&&!this._fallback){try{setup=this.opts.setup(JSON.parse(JSON.stringify(r.setup)));this._custom=true}catch(x){setup=r.setup}}
  g.onopen=()=>g.send(JSON.stringify({setup}));this.role=r.role;
  g.onmessage=async e=>{const t=typeof e.data==='string'?e.data:await e.data.text();let m;try{m=JSON.parse(t)}catch(x){return}
   if(m.setupComplete){this.readyState=1;g.send(JSON.stringify({clientContent:{turns:[{role:'user',parts:[{text:this.opts.start?this.opts.start(r.start):r.start}]}],turnComplete:true}}));this.onopen&&this.onopen();return}
   const sc=m.serverContent;
   if(sc){if(sc.interrupted)this._text({type:'interrupt'});if(sc.turnComplete)this._text({type:'turn'});
    ((sc.modelTurn&&sc.modelTurn.parts)||[]).forEach(p=>{if(p.inlineData&&p.inlineData.data){const b=atob(p.inlineData.data),u=new Uint8Array(b.length);
     for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);this.onmessage&&this.onmessage({data:u.buffer})}})}
   if(m.toolCall){const res=[];for(const fc of (m.toolCall.functionCalls||[])){let o;
     if(this.opts.tools&&this.opts.tools[fc.name]){let v;try{v=await this.opts.tools[fc.name](fc.args||{})}catch(x){v='error: '+x.message}res.push({id:fc.id,name:fc.name,response:{result:v===undefined?'ok':v}});continue}
     if(fc.name==='open_media'){this._text({type:'media',kind:(fc.args||{}).kind||'',query:(fc.args||{}).query||''});res.push({id:fc.id,name:fc.name,response:{result:'button shown'}});continue}
     try{o=(await mariaApi({...this.extra,action:'tool',pin:this.pin,name:fc.name,args:fc.args})).response}catch(x){o={result:'error'}}
     if(fc.name==='save_report')this._text({type:'saved'});res.push({id:fc.id,name:fc.name,response:o||{result:'ok'}})}
    if(g.readyState===1)g.send(JSON.stringify({toolResponse:{functionResponses:res}}))}};
  g.onclose=e=>{const was=this.readyState;if(was!==1&&this._custom&&!this._fallback&&!this._closed){this._fallback=true;this._text({type:'fallback'});this._go();return}this.readyState=3;if(was!==1)this._text({type:'error',msg:((e.reason||'Gemini se rabta nahi hua')+' ('+e.code+')').slice(0,140)});this.onclose&&this.onclose()};
  this._timer=setTimeout(()=>this.close(),5*60*1000)}
 send(buf){if(this.readyState!==1||!this.g||this.g.readyState!==1)return;const u=new Uint8Array(buf);let s='';
  for(let i=0;i<u.length;i+=0x8000)s+=String.fromCharCode.apply(null,u.subarray(i,i+0x8000));
  this.g.send(JSON.stringify({realtimeInput:{audio:{data:btoa(s),mimeType:'audio/pcm;rate=16000'}}}))}
 sendText(t){if(this.readyState===1&&this.g&&this.g.readyState===1)this.g.send(JSON.stringify({clientContent:{turns:[{role:'user',parts:[{text:t}]}],turnComplete:true}}))}
 close(){this._closed=true;clearTimeout(this._timer);try{this.g&&this.g.close()}catch(e){}this.readyState=3}
}
