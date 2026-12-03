// Selected pure UI state/intent tests. No actual UI/browser/network/DB/provider calls.
const fs=require('fs'),path=require('path');const m=JSON.parse(fs.readFileSync(path.join(__dirname,'r04-independent-ui-ux-v01.json'),'utf8'));
function run(m){
 const out=[],add=(id,name,actual,expected)=>out.push({id,name,actual,expected,pass:JSON.stringify(actual)===JSON.stringify(expected)}),S=new Set(m.screens.map(x=>x.id)),P=new Set(m.shared_panels.map(x=>x.id)),R=new Set(m.api_consumption.map(x=>x.id));
 add("C01","8 logical screen shells and 4 reused panels",[S.size,P.size],[8,4]);
 add("C02","48 unique stories linked to a screen",m.story_trace.length===48&&new Set(m.story_trace.map(x=>x.id)).size===48&&m.story_trace.every(x=>x.screen_refs.length&&x.screen_refs.every(id=>S.has(id))),true);
 add("C03","349 actions traced; no internal/external fact as user action",m.action_trace.length===349&&m.action_trace.filter(x=>x.actor!=="U").every(x=>x.screens.length===0),true);
 add("C04","176 flows traced; all screen refs valid",m.flow_trace.length===176&&new Set(m.flow_trace.map(x=>x.id)).size===176&&m.flow_trace.every(x=>x.screen_refs.every(id=>S.has(id))),true);
 add("C05","all 43 candidate routes audited",m.api_consumption.length===43&&m.api_consumption.every(x=>x.ui_consumers.every(id=>S.has(id)||P.has(id))),true);
 add("C06","all screen/panel API references valid",[...m.screens,...m.shared_panels].every(x=>x.routes.every(id=>R.has(id))),true);
 add("C07","12 EP exact coverage",m.errors.length===12&&new Set(m.errors.map(x=>x.id)).size===12&&m.errors.every(x=>x.policy_name&&x.screens.every(id=>S.has(id))),true);
 add("C08","12 journeys use existing screens/panels and story refs",m.journeys.length===12&&m.journeys.every(x=>x.path.every(id=>S.has(id)||P.has(id))&&x.story_refs.every(id=>m.story_trace.some(s=>s.id===id))),true);
 add("C09","policy/inactive flows have no active execution control",m.flow_trace.filter(x=>["policy","inactive"].includes(x.status)).every(x=>["HOLD_NO_ACTIVE_CONTROL","CONDITIONAL_LOCAL_RECOVERY_INACTIVE"].includes(x.mode)),true);
 add("C10","DRAFT direct external basis excluded",m.action_trace.find(x=>x.id==="B-105").mode,"EXCLUDED");
 add("C11","H2/H3 legacy preserve no new direct UI",m.api_consumption.filter(x=>["H2","H3"].includes(x.id)).every(x=>x.judgment==="LEGACY_PRESERVE_NO_NEW_UI"&&!x.ui_consumers.length),true);
 add("C12","all gap refs valid",m.interface_gaps.every(x=>x.refs.every(id=>R.has(id))),true);
 // Selected pure view/interaction logic, synthetic states only.
 function saveView(s){if(s.conflict)return "CONFLICT";if(s.unknown)return "SAVE_UNKNOWN";if(s.error)return "SAVE_ERROR";if(s.pending)return "SAVING";if(s.localDirty)return "UNSAVED_LOCAL";if(s.exactLatestReceipt)return "LATEST_CONFIRMED";if(s.exactServerDraft)return "DRAFT_CONFIRMED";return "UNSAVED_LOCAL"}
 const sd={exactServerDraft:true,localDirty:false,pending:false,conflict:false,unknown:false,error:false,exactLatestReceipt:false};
 add("V01","server confirmed draft",saveView(sd),"DRAFT_CONFIRMED");
 add("V02","new local changes not shown saved",saveView({...sd,localDirty:true}),"UNSAVED_LOCAL");
 add("V03","pending save not shown confirmed",saveView({...sd,pending:true}),"SAVING");
 add("V04","response lost not success",saveView({...sd,unknown:true}),"SAVE_UNKNOWN");
 add("V05","conflict preserves non-success",saveView({...sd,conflict:true}),"CONFLICT");
 add("V06","exact explicit latest receipt",saveView({...sd,exactLatestReceipt:true}),"LATEST_CONFIRMED");
 function prepare(x){if(x.accepted)return "READ_ONLY_ACCEPTED";if(x.environment==="ACTUAL"||!x.support||!x.allowed)return "HELD";if(!x.exactTarget)return "NEED_TARGET";if(x.infoNeeded&&!x.latestConfirmed)return "NEED_LATEST";if(x.infoNeeded&&!x.ready)return "NEED_INPUT";if(x.authNeeded&&(!x.accountMatched||!x.permission))return "NEED_ACCESS";if(x.operation==="READ")return x.queryScope?"REQUEST_READ":"NEED_QUERY_SCOPE";return x.approved&&x.reviewCurrent?"REQUEST_ACCEPT":"REVIEW_ONLY"}
 const q={accepted:false,environment:"MOCK",support:true,allowed:true,exactTarget:true,infoNeeded:false,latestConfirmed:false,ready:false,authNeeded:false,accountMatched:false,permission:false,operation:"READ",queryScope:true,approved:false,reviewCurrent:false};
 add("V07","public read no unnecessary latest/auth/change approval",prepare(q),"REQUEST_READ");
 add("V08","missing query scope blocks",prepare({...q,queryScope:false}),"NEED_QUERY_SCOPE");
 add("V09","actual external operation stays held",prepare({...q,environment:"ACTUAL"}),"HELD");
 const x={...q,operation:"UPDATE",infoNeeded:true,latestConfirmed:true,ready:true,authNeeded:true,accountMatched:true,permission:true,approved:false,reviewCurrent:false};
 add("V10","ready is not approved/accepted",prepare(x),"REVIEW_ONLY");
 add("V11","login not permission",prepare({...x,permission:false}),"NEED_ACCESS");
 add("V12","unconfirmed latest cannot be external basis",prepare({...x,latestConfirmed:false}),"NEED_LATEST");
 add("V13","exact approval and current scope permits mock acceptance request",prepare({...x,approved:true,reviewCurrent:true}),"REQUEST_ACCEPT");
 add("V14","accepted goal read-only",prepare({...x,accepted:true,approved:true,reviewCurrent:true}),"READ_ONLY_ACCEPTED");
 add("V15","approved but changed exact scope requires review",prepare({...x,approved:true,reviewCurrent:false}),"REVIEW_ONLY");
 add("V16","unknown platform permission blocks",prepare({...x,allowed:false}),"HELD");
 function result(x){if(!x.accepted)return "NOT_ACCEPTED";if(x.phase!=="ENDED")return "RUNNING";return ["CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"].includes(x.verdict)?x.verdict:"INCONSISTENT"}
 add("V17","unaccepted not counted",result({accepted:false,phase:"ENDED",verdict:"CONFIRMED"}),"NOT_ACCEPTED");
 add("V18","ongoing never terminal confirmed",result({accepted:true,phase:"VERIFYING",verdict:"CONFIRMED"}),"RUNNING");
 for(const v of ["CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"])add("V-"+v,"terminal distinct "+v,result({accepted:true,phase:"ENDED",verdict:v}),v);
 add("V19","terminal invalid result safe block",result({accepted:true,phase:"ENDED",verdict:"UNDETERMINED"}),"INCONSISTENT");
 function next(x){if(!x.accepted)return x.guide?"GUIDE_ONLY":"PREPARE";if(x.phase!=="ENDED")return "VIEW_PROGRESS";if(x.verdict==="UNKNOWN")return x.readAllowed&&x.environment==="MOCK"?"NEW_READ_ONLY":"SHOW_UNRESOLVED";if(x.newDistinctGoal)return "NEW_PREPARATION";return "VIEW_RESULT"}
 add("V20","guide not accepted execution",next({accepted:false,guide:true}),"GUIDE_ONLY");
 add("V21","unknown permits only new scoped read in allowed mock",next({accepted:true,phase:"ENDED",verdict:"UNKNOWN",readAllowed:true,environment:"MOCK"}),"NEW_READ_ONLY");
 add("V22","unknown actual read hold",next({accepted:true,phase:"ENDED",verdict:"UNKNOWN",readAllowed:true,environment:"ACTUAL"}),"SHOW_UNRESOLVED");
 add("V23","unknown not write even distinct proposed goal without proof",next({accepted:true,phase:"ENDED",verdict:"UNKNOWN",newDistinctGoal:true,readAllowed:false}),"SHOW_UNRESOLVED");
 function observe(old,current){if(current.applicability==="NOT_APPLICABLE")return {value:old,display:"해당 없음(이번 조회)"};if(current.verdict==="UNKNOWN"||current.verdict==="NOT_CHECKED"||current.query!=="RETURNED")return {value:old,display:"이번 조회 미확인"};if(!current.qualified||!current.exact)return {value:old,display:"이번 조회 미확인"};return {value:current.verdict==="ABSENT"?{verdict:"ABSENT"}:{verdict:"PRESENT",value:current.value},display:"확인된 값"}}
 const old={verdict:"PRESENT",value:"보컬 레슨"};
 add("V24","unknown preserves confirmed fact",observe(old,{verdict:"UNKNOWN",query:"ERROR"}),{value:old,display:"이번 조회 미확인"});
 add("V25","confirmed absent distinct from missing",observe(old,{verdict:"ABSENT",query:"RETURNED",qualified:true,exact:true}).value,{verdict:"ABSENT"});
 add("V26","0 preserved",observe(old,{verdict:"PRESENT",value:0,query:"RETURNED",qualified:true,exact:true}).value,{verdict:"PRESENT",value:0});
 add("V27","false preserved",observe(old,{verdict:"PRESENT",value:false,query:"RETURNED",qualified:true,exact:true}).value,{verdict:"PRESENT",value:false});
 add("V28","wrong scope cannot overwrite",observe(old,{verdict:"PRESENT",value:"other",query:"RETURNED",qualified:true,exact:false}).value,old);
 function revoke(s){if(!s.blocked)return "ACCESS_NOT_CONFIRMED_BLOCKED";return s.disposed?"BLOCKED_AND_DISPOSED":"BLOCKED_CLEANUP_PENDING"}
 add("V29","blocked not disposed",revoke({blocked:true,disposed:false}),"BLOCKED_CLEANUP_PENDING");
 add("V30","verified cleanup",revoke({blocked:true,disposed:true}),"BLOCKED_AND_DISPOSED");
 function updateView(old,incoming){return old.id===incoming.id&&incoming.revision>=old.revision?incoming:old}
 const view={id:"G1",revision:5,phase:"ENDED"};
 add("V31","older H8 reply ignored",updateView(view,{id:"G1",revision:4,phase:"EXECUTING"}),view);
 add("V32","wrong goal reply ignored",updateView(view,{id:"G2",revision:6,phase:"ENDED"}),view);
 function deleteLabel(kind){return {DRAFT:"편집본만 폐기",LESSON:"내부 레슨 관리 종료",EXTERNAL:"외부 등록물 삭제",LINK:"연결 해제",ACCOUNT:"자체 계정 삭제",ACCESS:"외부 접근 철회"}[kind]}
 add("V33","distinct destructive actions",new Set(["DRAFT","LESSON","EXTERNAL","LINK","ACCOUNT","ACCESS"].map(deleteLabel)).size,6);
 return out;
}
const checks=run(m);console.log(JSON.stringify({total:checks.length,passed:checks.filter(x=>x.pass).length,results:checks},null,2));if(checks.some(x=>!x.pass))process.exitCode=1;
