// Logical architecture/abstract broker checks only, no real DB/browser/network/threads.
const fs=require('fs'),path=require('path');const m=JSON.parse(fs.readFileSync(path.join(__dirname,'r01-independent-architecture-v01.json'),'utf8'));
function run(m){
 const out=[],eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),add=(id,name,actual,expected)=>out.push({id,name,actual,expected,pass:eq(actual,expected)}),ids=new Set(m.components.map(c=>c.id));
 add("C01","unique logical component ids",ids.size,11);
 add("C02","all edges use exact boundaries",m.edges.every(e=>ids.has(e.from)&&(ids.has(e.to)||["EXTERNAL","MODEL"].includes(e.to))),true);
 add("C03","43 route ownership and no GET runtime calls",m.route_ownership.length===43&&m.route_ownership.filter(r=>r.read_only).every(r=>!r.providers.includes("AC08")&&!r.providers.includes("AC09")),true);
 add("C04","12 service and 8 external responsibilities",[m.service_responsibilities.length,m.external_responsibilities.length],[12,8]);
 add("C05","responsibility refs valid",[...m.service_responsibilities,...m.external_responsibilities].every(x=>x.components.every(id=>ids.has(id))),true);
 add("C06","I1-I5, RT01-04 and 7 TX preserved",[m.ports.length,m.runtime_calls.length,m.transaction_boundaries.length],[5,4,7]);
 add("C07","all TX use single STORE writer",m.transaction_boundaries.every(x=>x.writer==="AC07"),true);
 add("C08","all eight UI gaps assigned without false closure",m.ui_gap_resolution.length===8&&m.ui_gap_resolution.every(g=>g.status==="BOUNDARY_ASSIGNED_NOT_INTERFACE_CLOSED"&&g.components.every(id=>ids.has(id))),true);
 add("C09","existing PD/IB direction refs preserved",[m.physical.base_direction.length,m.physical.implementation.length],[8,5]);
 add("C10","PG target not declared adopted",m.physical.candidates.find(p=>p.id==="P02").status,"CANDIDATE_PHYSICAL_HOLD");
 // Abstract single authoritative broker. dispatch is a linearized bounded call-start event, not a real remote send or transaction.
 const initial=()=>({env:"MOCK",owner:"U1",generation:1,accepted:false,verified:false,permission:false,lease:false,fenced:false,db:true,human:false,grant:false,permit:false,consumed:false,intent:false,called:0,inflight:false,result:"UNDETERMINED",blocked:false,disposed:false,closed:false,unknown:false});
 function step(s,event){
  s={...s};switch(event){
   case"auth_open":if(s.db&&!s.blocked&&!s.accepted&&!s.closed){s.human=true;s.grant=true}break;
   case"attach":if(s.grant&&s.human&&!s.blocked)s.grant=false;break;
   case"finish":if(s.human&&!s.blocked&&s.db){s.human=false;s.grant=false;s.verified=true}break;
   case"permit_permission":if(s.verified&&!s.blocked)s.permission=true;break;
   case"accept":if(s.db&&s.verified&&s.permission&&!s.human&&!s.fenced&&!s.blocked&&s.env==="MOCK"&&!s.closed)s.accepted=true;break;
   case"lease":if(s.accepted&&!s.fenced&&!s.blocked&&s.db&&!s.closed)s.lease=true;break;
   case"reserve":if(s.accepted&&s.lease&&s.db&&!s.fenced&&!s.blocked&&!s.closed&&!s.intent&&!s.consumed){s.permit=true;s.intent=true}break;
   case"dispatch":if(s.env==="MOCK"&&s.accepted&&s.lease&&s.permission&&s.db&&!s.human&&!s.fenced&&!s.blocked&&!s.closed&&s.permit&&!s.consumed){s.consumed=true;s.permit=false;s.called++;s.inflight=true}break;
   case"fence":s.fenced=true;s.permit=false;s.lease=false;if(s.intent)s.unknown=true;break;
   case"revoke":s.blocked=true;s.fenced=true;s.human=false;s.grant=false;s.permit=false;s.lease=false;if(s.intent)s.unknown=true;break;
   case"db_loss":s.db=false;s.fenced=true;s.permit=false;s.lease=false;s.human=false;s.grant=false;if(s.intent)s.unknown=true;break;
   case"crash":s.fenced=true;s.lease=false;s.permit=false;s.grant=false;s.human=false;s.blocked=true;if(s.intent)s.unknown=true;s.closed=s.accepted;if(s.accepted)s.result=s.intent?"UNKNOWN":"NOT_REACHED_CANDIDATE";break;
   case"detach":break;
   case"response_loss":if(s.inflight){s.unknown=true;s.fenced=true;s.permit=false;s.lease=false;s.inflight=false;s.closed=true;s.result="UNKNOWN"}break;
   case"qualified_read":if(s.closed&&s.result==="UNKNOWN"){s.result="CONFIRMED";s.unknown=false}break;
   case"disposal_proof":if(s.blocked)s.disposed=true;break;
  }return s;
 }
 const seq=(events,s=initial())=>events.reduce(step,s);
 const auth=["auth_open","attach","finish","permit_permission"],ready=[...auth,"accept","lease","reserve"];
 add("V01","normal mock one dispatch",seq([...ready,"dispatch"]).called,1);
 add("V02","same permit cannot dispatch twice",seq([...ready,"dispatch","dispatch"]).called,1);
 add("V03","fence before reserve prevents dispatch",seq([...auth,"accept","lease","fence","reserve","dispatch"]).called,0);
 add("V04","fence after reserve before dispatch prevents start",seq([...ready,"fence","dispatch"]).called,0);
 const post=seq([...ready,"dispatch","fence","dispatch"]);
 add("V05","already started effect not rolled back by fence",[post.called,post.inflight,post.unknown],[1,true,true]);
 add("V06","DB loss before dispatch fails closed",seq([...ready,"db_loss","dispatch"]).called,0);
 add("V07","actual env no accepted external call",seq([...ready,"dispatch"],{...initial(),env:"ACTUAL"}).called,0);
 add("V08","human viewer gate excludes acceptance before finish",seq(["auth_open","accept","lease","reserve","dispatch"]).called,0);
 add("V09","viewer detach does not cancel accepted job",seq([...ready,"detach","dispatch"]).called,1);
 add("V10","revoke blocks permit, not proves disposal",(()=>{let s=seq([...ready,"revoke","dispatch"]);return [s.called,s.blocked,s.disposed]})(),[0,true,false]);
 add("V11","proof required for disposal",seq([...ready,"revoke","disposal_proof"]).disposed,true);
 add("V12","crash after intent even before call -> UNKNOWN",seq([...ready,"crash"]).result,"UNKNOWN");
 add("V13","crash after actual call -> UNKNOWN, no redispatch",(()=>{let s=seq([...ready,"dispatch","crash","lease","reserve","dispatch"]);return [s.result,s.called]})(),["UNKNOWN",1]);
 add("V14","no admitted intent is only not-reached candidate",seq([...auth,"accept","crash"]).result,"NOT_REACHED_CANDIDATE");
 add("V15","late read does not reopen ended job",(()=>{let s=seq([...ready,"dispatch","response_loss","qualified_read","lease","reserve","dispatch"]);return [s.result,s.closed,s.called]})(),["CONFIRMED",true,1]);
 // Enumerate permutations of four competing abstract events after same verified reservation.
 function perms(a){if(!a.length)return [[]];return a.flatMap((x,i)=>perms(a.filter((_,j)=>j!==i)).map(y=>[x,...y]))}
 const schedules=perms(["dispatch","fence","revoke","db_loss"]);
 for(let i=0;i<schedules.length;i++){const events=schedules[i],s=seq([...ready,...events,"dispatch"]);add("R"+String(i+1).padStart(2,"0"),"abstract broker ordering "+events.join("→"),[s.called,s.fenced,s.blocked,s.db],[events[0]==="dispatch"?1:0,true,true,false])}
 function selectLock(keys){return [...new Set(keys)].sort()}
 add("V16","canonical lock ordering stable",selectLock(["acctB","acctA","acctB"]),["acctA","acctB"]);
 function protectData(current,patch){return {...current,...patch}} 
 const copies={DRAFT:{title:"edit"},LATEST:{title:"saved"},APPLIED:{target:"old"}};
 add("V17","scoped logical patch preserves other copies",protectData(copies,{APPLIED:{target:"new"}}),{DRAFT:copies.DRAFT,LATEST:copies.LATEST,APPLIED:{target:"new"}});
 return out;
}
const checks=run(m);console.log(JSON.stringify({total:checks.length,passed:checks.filter(x=>x.pass).length,results:checks},null,2));if(checks.some(x=>!x.pass))process.exitCode=1;
