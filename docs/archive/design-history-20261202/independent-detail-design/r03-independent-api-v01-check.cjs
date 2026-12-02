// selected logical API invariants only; no HTTP, DB, browser or provider calls
const fs=require('fs'),path=require('path');const m=JSON.parse(fs.readFileSync(path.join(__dirname,'r03-independent-api-v01.json'),'utf8'));
function run(m){
 const out=[],eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),add=(id,name,actual,expected)=>out.push({id,name,actual,expected,pass:eq(actual,expected)});
 const paths=m.routes.map(r=>r.method+" "+r.path);add("C01","unique method/path",new Set(paths).size,paths.length);
 add("C02","all 48 stories linked",m.story_trace.length,48);
 add("C03","every story references existing route ids",m.story_trace.every(x=>x.route_refs.length&&x.route_refs.every(id=>m.routes.some(r=>r.id===id))),true);
 add("C04","349 action rows traced; none unmapped",m.action_trace.length===349&&!m.action_trace.some(x=>x.mode==="UNMAPPED"),true);
 add("C05","no internal/external facts turned into client calls",m.action_trace.filter(x=>x.actor!=="U").every(x=>x.route_refs.length===0),true);
 add("C06","all user action refs valid",m.action_trace.every(x=>x.route_refs.every(id=>m.routes.some(r=>r.id===id))),true);
 add("C07","DRAFT direct external use excluded",m.action_trace.find(x=>x.id==="B-105").mode,"EXCLUDED");
 add("C08","local recovery not server endpoint",m.action_trace.find(x=>x.id==="B-104").route_refs.length,0);
 add("C09","original nine route preserved",m.routes.filter(x=>x.status==="PRESERVE_EXISTING_WIRE").length,9);
 add("C10","15 R03 operations compared",m.comparison.length,15);
 add("C11","R03 comparison has no unmapped route",m.comparison.every(x=>x.logical_route!=="UNMAPPED"),true);
 add("C12","all 5 ports and 8 external responsibilities included",[m.existing_ports.length,m.external_interfaces.length],[5,8]);
 add("C13","no per-platform endpoint or generic execute any URL",m.routes.every(x=>!/(kmong|taling|soomgo|execute-url)/.test(x.path)),true);
 const owner=(o,r)=>o===r.owner?200:404;
 add("V01","foreign resource not visible",owner("U1",{owner:"U2"}),404);
 function draft(s,r){if(s.owner!==r.owner)return "404";if(s.edit_id!==r.edit_id)return "409";if(s.base_revision!==r.base_revision)return "409";if(s.generation===r.generation)return "WRITE";if(s.generation===r.generation+1&&eq(s.content,r.content))return "REPLAY";return "409"}
 const d={owner:"U",edit_id:"E1",generation:3,base_revision:1,content:{title:"lesson"}};
 add("V02","exact draft generation",draft(d,d),"WRITE");
 add("V03","same content next generation replay",draft(d,{...d,generation:2}),"REPLAY");
 add("V04","same content old edit incarnation cannot replay",draft(d,{...d,generation:2,edit_id:"old"}),"409");
 add("V05","base revision conflict",draft(d,{...d,base_revision:0}),"409");
 function cmd(saved,r,now){if(!saved)return "ADMIT_IF_VALID";if(saved.owner!==r.owner||saved.kind!==r.kind||saved.key!==r.key)return "ADMIT_IF_VALID";if(saved.state==="reserved")return saved.digest===r.digest?"202":"409";if(saved.state==="expired"||now>=saved.expires_at)return "410_NO_LESSON_ID";if(saved.digest!==r.digest)return "409";return "200_REPLAY"}
 const c={owner:"U",kind:"lesson.commit",key:"k",digest:"d",state:"committed",expires_at:30};
 add("V06","replay before stale checks",cmd(c,{...c,stale:true},20),"200_REPLAY");
 add("V07","same key different payload conflict",cmd(c,{...c,digest:"other"},20),"409");
 add("V08","expiration independent of cleanup",cmd(c,c,30),"410_NO_LESSON_ID");
 add("V09","unresolved reservation remains",cmd({...c,state:"reserved"},c,31),"202");
 function accept(r){if(r.environment==="ACTUAL")return "HOLD_ACTUAL";if(!r.exact||!r.allowed||!r.current)return "BLOCK";if(r.operation==="READ")return r.explicit_read&&r.query&&!r.mutation?"ACCEPT_MOCK_READ":"BLOCK";return r.approved&&r.review_digest&&r.frozen&&r.permission?"ACCEPT_MOCK_WRITE":"BLOCK"}
 const q={environment:"MOCK",exact:true,allowed:true,current:true,operation:"READ",explicit_read:true,query:true,mutation:false,approved:false,latest:false};
 add("V10","explicit read without LATEST or change approval",accept(q),"ACCEPT_MOCK_READ");
 add("V11","stored view GET is not explicit read admission",accept({...q,explicit_read:false}),"BLOCK");
 add("V12","read request cannot carry mutation",accept({...q,mutation:true}),"BLOCK");
 add("V13","actual read path unverified remains HOLD",accept({...q,environment:"ACTUAL"}),"HOLD_ACTUAL");
 const mutation={...q,operation:"UPDATE",mutation:true,approved:true,review_digest:"digest",frozen:true,permission:true};
 add("V14","approved exact mock mutation",accept(mutation),"ACCEPT_MOCK_WRITE");
 add("V15","login alone not permission",accept({...mutation,permission:false}),"BLOCK");
 add("V16","actual mutation HOLD",accept({...mutation,environment:"ACTUAL"}),"HOLD_ACTUAL");
 function summary(items){const ac=items.filter(i=>i.accepted),done=ac.filter(i=>i.phase==="ENDED"),counts={confirmed:0,failed:0,unknown:0,not_reached:0};for(const i of done){const k=i.result.toLowerCase();if(!Object.hasOwn(counts,k))return "INVALID_TERMINAL";counts[k]++}return {accepted_count:ac.length,running_count:ac.length-done.length,terminal_count:done.length,not_accepted_count:items.length-ac.length,all_accepted_terminal:ac.length>0&&done.length===ac.length,verdict_counts:counts}}
 const items=[{accepted:true,phase:"ENDED",result:"FAILED"},{accepted:true,phase:"ENDED",result:"NOT_REACHED"},{accepted:true,phase:"VERIFYING",result:"UNDETERMINED"},{accepted:false,phase:"PREPARING",result:null}];
 add("V17","failed and not reached separate, unaccepted excluded",summary(items),{accepted_count:3,running_count:1,terminal_count:2,not_accepted_count:1,all_accepted_terminal:false,verdict_counts:{confirmed:0,failed:1,unknown:0,not_reached:1}});
 add("V18","empty not vacuously all complete",summary([]).all_accepted_terminal,false);
 add("V19","terminal missing determinate result rejected",summary([{accepted:true,phase:"ENDED",result:"UNDETERMINED"}]),"INVALID_TERMINAL");
 function legacyApplied(facts){if(!facts.length)return "EMPTY";if(facts.some(x=>!x.anchor||x.verdict!=="PRESENT"||!x.registration_id||!Number.isInteger(x.lesson_revision)||!x.confirmed_at))return "HOLD_LOSSY";const k=facts.map(x=>[x.registration_id,x.lesson_revision,x.confirmed_at]);return k.every(x=>eq(x,k[0]))?"HOMOGENEOUS_CANDIDATE":"HOLD_LOSSY"}
 const f={anchor:true,verdict:"PRESENT",registration_id:"R1",lesson_revision:1,confirmed_at:"T1"};
 add("V20","mixed provenance not fabricated",legacyApplied([f,{...f,lesson_revision:2}]),"HOLD_LOSSY");
 add("V21","same provenance candidate",legacyApplied([f,f]),"HOMOGENEOUS_CANDIDATE");
 add("V22","verified absent not omitted as mere missing",legacyApplied([f,{...f,verdict:"ABSENT"}]),"HOLD_LOSSY");
 add("V23","missing anchor not invented",legacyApplied([{...f,anchor:false}]),"HOLD_LOSSY");
 function progress(view){return ["current_step","completed_steps","total_steps"].every(k=>Object.hasOwn(view,k))&&Number.isInteger(view.completed_steps)&&Number.isInteger(view.total_steps)&&view.completed_steps>=0&&view.completed_steps<=view.total_steps}
 add("V24","H8 progress shape",progress({current_step:"VERIFY",completed_steps:2,total_steps:3}),true);
 add("V25","invalid H8 progress counts",progress({current_step:"VERIFY",completed_steps:4,total_steps:3}),false);
 function authResponse(cmd,g){return (["open","refresh"].includes(cmd)&&g.current&&g.owner&&g.unused&&!g.expired)?"GRANT_IN_MEMORY_ONLY":"NO_GRANT"}
 add("V26","open current grant",authResponse("open",{current:true,owner:true,unused:true,expired:false}),"GRANT_IN_MEMORY_ONLY");
 add("V27","finish no grant",authResponse("finish",{current:true,owner:true,unused:true,expired:false}),"NO_GRANT");
 add("V28","stale grant blocked",authResponse("refresh",{current:false,owner:true,unused:true,expired:false}),"NO_GRANT");
 function removal(r){if(!r.owner||!r.approved)return "BLOCK";if(!r.sameImpact||r.blockers)return "409";return r.cleanup?"DELETED":"DELETING"}
 add("V29","changed impact rejected",removal({owner:true,approved:true,sameImpact:false,blockers:false,cleanup:true}),"409");
 add("V30","required cleanup pending distinct",removal({owner:true,approved:true,sameImpact:true,blockers:false,cleanup:false}),"DELETING");
 add("V31","active work blocker not completed",removal({owner:true,approved:true,sameImpact:true,blockers:true,cleanup:true}),"409");
 function late(state,proof){return state.phase==="ENDED"&&state.result==="UNKNOWN"&&proof.qualified&&proof.exact?{phase:"ENDED",result:"CONFIRMED"}:state}
 add("V32","late exact evidence no lifecycle reopen",late({phase:"ENDED",result:"UNKNOWN"},{qualified:true,exact:true}),{phase:"ENDED",result:"CONFIRMED"});
 add("V33","unqualified evidence no change",late({phase:"ENDED",result:"UNKNOWN"},{qualified:false,exact:true}),{phase:"ENDED",result:"UNKNOWN"});
 return out;
}
const checks=run(m);console.log(JSON.stringify({total:checks.length,passed:checks.filter(x=>x.pass).length,results:checks},null,2));if(checks.some(x=>!x.pass))process.exitCode=1;
