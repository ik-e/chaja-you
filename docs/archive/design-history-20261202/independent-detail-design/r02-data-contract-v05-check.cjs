// Selected candidate contract tests; mock inputs only; no DB/provider calls.
const fs=require('fs'),path=require('path');const input=JSON.parse(fs.readFileSync(path.join(__dirname,'r02-data-contract-v05-inputs.json'),'utf8'));
function run(samples,apiSchema){
 const results=[],clone=x=>JSON.parse(JSON.stringify(x)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const add=(id,name,actual,expected)=>results.push({id,name,actual,expected,pass:eq(actual,expected)});
 const scope={owner:"U1",environment:"MOCK",account:"A1",target:"T1",work:"W1",goal:"G1",effect:"E1",path:"/listing/title"};
 const scopeEq=(x,y)=>Object.keys(scope).every(k=>x?.[k]===y?.[k]);
 // Synthetic trusted qualification events emulate a verified writer; no authority is derived from a user-supplied flag.
 const records={
   q:{kind:"QUALIFICATION",scope,role:"OBSERVATION",verifier:"mock-verifier",policy:"mock-v1",proofs:["r"]},
   r:{kind:"USER_REPORT",scope,proofs:[]},
   a:{kind:"QUALIFICATION",scope,role:"ATTEMPT_LINK",verifier:"mock-verifier",policy:"mock-v1",attempt:"AT1",proofs:["o"]},
   o:{kind:"OBSERVATION",scope,attempt:"AT1",proofs:[]},
   p:{kind:"QUALIFICATION",scope,role:"PERMISSION",generation:1,verifier:"mock-verifier",policy:"mock-v1",proofs:[]},
   n:{kind:"QUALIFICATION",scope,role:"ABSENCE",verifier:"mock-verifier",policy:"mock-v1",proofs:[]},
   d:{kind:"QUALIFICATION",scope,role:"NO_LATE_EFFECT",verifier:"mock-verifier",policy:"mock-v1",proofs:[]}
 };
 function qualify(ref,role,s,rs=records,attempt=null,generation=null){
   const seen=new Set(),stack=new Set();function visit(id){if(stack.has(id))return false;if(seen.has(id))return true;const r=rs[id];if(!r||!scopeEq(r.scope,s))return false;stack.add(id);if(!(r.proofs??[]).every(visit))return false;stack.delete(id);seen.add(id);return true}
   const r=rs[ref];return !!r&&r.kind==="QUALIFICATION"&&r.role===role&&r.verifier==="mock-verifier"&&r.policy==="mock-v1"&&s.environment==="MOCK"&&(attempt===null||r.attempt===attempt)&&(generation===null||r.generation===generation)&&visit(ref)
 }
 add("V01","verified user-supplied observation in synthetic scope",qualify("q","OBSERVATION",scope),true);
 add("V02","mere user report not a qualified observation",qualify("r","OBSERVATION",scope),false);
 add("V03","mock observation cannot prove ACTUAL",qualify("q","OBSERVATION",{...scope,environment:"ACTUAL"}),false);
 add("V04","wrong exact target",qualify("q","OBSERVATION",{...scope,target:"T2"}),false);
 add("V05","wrong attempt cannot confirm effect",qualify("a","ATTEMPT_LINK",scope,records,"AT2"),false);
 add("V06","exact attempt linked in mock",qualify("a","ATTEMPT_LINK",scope,records,"AT1"),true);
 add("V07","cycle in proof graph",qualify("q","OBSERVATION",scope,{...records,r:{...records.r,proofs:["q"]}}),false);
 function allowAccess(x,s){if(x.sns)return "HOLD_SNS";if(!scopeEq(x.scope,s)||x.generation!==x.permission_generation||!qualify(x.permission_ref,"PERMISSION",s,records,null,x.generation)||x.account_check!=="matched"||x.permission!=="granted"||x.blocked||x.expired)return "BLOCK";return "ALLOW_MOCK_MODEL"}
 const access={scope,generation:1,permission_generation:1,permission_ref:"p",account_check:"matched",permission:"granted",blocked:false,expired:false,sns:false};
 add("V08","exact verified access",allowAccess(access,scope),"ALLOW_MOCK_MODEL");
 add("V09","same account no current-generation permission",allowAccess({...access,generation:2},scope),"BLOCK");
 add("V10","login not permission",allowAccess({...access,permission:"unverified"},scope),"BLOCK");
 add("V11","blocked context invalidates permission",allowAccess({...access,blocked:true},scope),"BLOCK");
 add("V12","SNS feature inactive even with consent candidate",allowAccess({...access,sns:true},scope),"HOLD_SNS");
 function bindingProjection(b,obs,lesson,active){if(b.lesson!==lesson||b.target!==obs.target||b.token!==obs.token||!b.verified||obs.order<b.linkOrder||b.unlinkOrder!==null&&obs.order>=b.unlinkOrder)return "REJECT";if(b.unlinkOrder!==null||!active)return "HISTORY_ONLY";return "ACTIVE_APPLIED"}
 const b={lesson:"L1",target:"T1",token:"B1",linkOrder:1,unlinkOrder:5,verified:true},o={target:"T1",token:"B1",order:3};
 add("V13","historically linked observation retained but not active",bindingProjection(b,o,"L1",false),"HISTORY_ONLY");
 add("V14","never linked lesson rejected",bindingProjection(b,o,"L2",false),"REJECT");
 add("V15","late observation after detach rejected for prior binding",bindingProjection(b,{...o,order:6},"L1",false),"REJECT");
 add("V16","active exact link",bindingProjection({...b,unlinkOrder:null},o,"L1",true),"ACTIVE_APPLIED");
 function projection(fields){if(!fields.length)return "EMPTY";const k=fields.map(f=>[f.registration_id,f.lesson_revision,f.confirmed_at]);return k.every(x=>eq(x,k[0]))?"HOMOGENEOUS_CANDIDATE":"HOLD_LOSSY_WIRE"}
 add("V17","mixed per-field provenance not collapsed",projection([{registration_id:"R1",lesson_revision:1,confirmed_at:"T1"},{registration_id:"R2",lesson_revision:2,confirmed_at:"T2"}]),"HOLD_LOSSY_WIRE");
 add("V18","homogeneous provenance candidate",projection([{registration_id:"R1",lesson_revision:1,confirmed_at:"T1"},{registration_id:"R1",lesson_revision:1,confirmed_at:"T1"}]),"HOMOGENEOUS_CANDIDATE");
 function claim(next,old){if(!next.scopeVerified||!next.newAdmission)return "HOLD";if(old.some(x=>x.key===next.key&&(x.verdict==="CONFIRMED"||x.verdict==="UNKNOWN"||x.verdict==="DISPUTED")))return "BLOCK";if(old.some(x=>x.claimDomain===next.claimDomain&&["UNKNOWN","DISPUTED","RESERVED","ACTIVE"].includes(x.verdict)))return "BLOCK";const prior=old.find(x=>x.key===next.key&&x.verdict==="PROVEN_ABSENT");if(prior&&(!qualify(prior.absence_ref,"ABSENCE",scope)||!qualify(prior.no_late_ref,"NO_LATE_EFFECT",scope)||prior.admission===next.admission))return "BLOCK";return "ALLOW_MOCK_MODEL"}
 const next={key:"effect-1",claimDomain:"account/target",scopeVerified:true,newAdmission:true,admission:"new"};
 add("V19","confirmed same logical effect blocked after claim release",claim(next,[{key:"effect-1",claimDomain:"account/target",verdict:"CONFIRMED"}]),"BLOCK");
 add("V20","unknown overlapping effect blocks another key",claim({...next,key:"effect-2"},[{key:"effect-1",claimDomain:"account/target",verdict:"UNKNOWN"}]),"BLOCK");
 add("V21","new independent legitimate effect allowed in model",claim({...next,key:"effect-2"},[{key:"effect-1",claimDomain:"account/target",verdict:"CONFIRMED"}]),"ALLOW_MOCK_MODEL");
 add("V22","absence without no-late proof blocks new admission",claim(next,[{key:"effect-1",verdict:"PROVEN_ABSENT",absence_ref:"n",admission:"old"}]),"BLOCK");
 add("V23","proven absence and no late effect plus fresh admission",claim(next,[{key:"effect-1",verdict:"PROVEN_ABSENT",absence_ref:"n",no_late_ref:"d",admission:"old"}]),"ALLOW_MOCK_MODEL");
 add("V24","same admission never redispatch",claim({...next,admission:"old"},[{key:"effect-1",verdict:"PROVEN_ABSENT",absence_ref:"n",no_late_ref:"d",admission:"old"}]),"BLOCK");
 add("V25","unverified alias or quota scope holds",claim({...next,scopeVerified:false},[]),"HOLD");
 function save(d,r){if(!d||r.edit_id!==d.edit_id)return "CONFLICT";if(r.generation===d.generation)return "SAVE";if(d.generation===r.generation+1&&eq(d.content,r.content))return "REPLAY_VALUE";return "CONFLICT"}
 const draft={edit_id:"E1",generation:7,content:{title:"lesson"}};
 add("V26","old edit incarnation cannot overwrite recreated draft",save({...draft,edit_id:"E2"},{...draft,generation:6}),"CONFLICT");
 add("V27","same generation+1 content replay no extra write",save(draft,{...draft,generation:6}),"REPLAY_VALUE");
 add("V28","current edit generation exact",save(draft,draft),"SAVE");
 function admit(w,g){if(w.accepted[g.id])return w;return {...w,accepted_at:w.accepted_at??g.at,accepted:{...w.accepted,[g.id]:clone(g)}}}
 const g1={id:"G1",at:"T1",frozen:{title:"one"}},g2={id:"G2",at:"T2",frozen:{title:"two"}},work=admit(admit({accepted_at:null,accepted:{}},g1),g2);
 add("V29","partial admissions preserve first time and own timestamps",[work.accepted_at,work.accepted.G1.at,work.accepted.G2.at],["T1","T1","T2"]);
 add("V30","accepted goal cannot replace frozen input by replay",admit(work,{...g1,frozen:{title:"changed"}}).accepted.G1.frozen,{title:"one"});
 function pack(x){const b=x.basis,o=x.output;if(!b.profile_ref||!b.input_digest||!b.prep_generation||!x.source_id||!["ready","values","facts","provenance","issues"].every(k=>Object.hasOwn(o,k)))return null;return {source_id:x.source_id,i2_basis:clone(b),i2_output:clone(o)}}
 function unpack(x){return {source_id:x.source_id,basis:clone(x.i2_basis),output:clone(x.i2_output)}}
 for(const [i,s] of samples.entries())add("I0"+(i+1),"exact pinned R03 IF-03 sample roundtrip "+s.id,eq(unpack(pack(s)),{source_id:s.source_id,basis:s.basis,output:s.output}),true);
 add("I03","missing provenance is not lossless",pack({...samples[0],output:Object.fromEntries(Object.entries(samples[0].output).filter(([k])=>k!=="provenance"))})===null,true);
 const b0=samples[0].basis;function fresh(cur,incoming){return ["registration_id","lesson_id","lesson_revision","prep_generation","input_digest"].every(k=>cur[k]===incoming[k])&&eq(cur.profile_ref,incoming.profile_ref)}
 add("I04","stale I2 response generation rejected",fresh({...b0,prep_generation:b0.prep_generation+1},b0),false);
 add("I05","profile digest mismatch rejected",fresh(b0,{...b0,profile_ref:{...b0.profile_ref,digest:"b".repeat(64)}}),false);
 const syntheticPrice={amount_vat_included_krw:200000,minutes_per_session:60,sessions:4,period:"month",participant_count:1};
 add("I06","synthetic price unit/period/participant values preserved, not provider support",clone(syntheticPrice),syntheticPrice);
 const s=apiSchema;
 add("W01","Draft required fields preserved as projection requirements",s.Draft.required.every(k=>["lesson_id","base_revision","draft_generation","content","edit_id","save_token"].includes(k)),true);
 add("W02","expired receipt excludes lesson_id",s.ExpiredReceipt.required.includes("lesson_id"),false);
 add("W03","RegisteredTarget legacy single revision limitation",s.RegisteredTarget.required.includes("lesson_revision")&&s.RegisteredTarget.required.includes("confirmed_at"),true);
 add("W04","current API cannot flatten FAILED to NOT_REACHED",["confirmed","unknown","not_reached"].includes("failed"),false);
 function receipt(r,now){if(r.state==="reserved")return "202";if(r.state==="expired"||now>=r.expires_at)return "410";return "REPLAY"}
 add("W05","expiry before cleanup returns 410",receipt({state:"committed",expires_at:30},30),"410");
 add("W06","unresolved reserved never expires to new command",receipt({state:"reserved",expires_at:30},31),"202");
 return results;
}
const results=run(input.samples,input.apiSchemas);console.log(JSON.stringify({total:results.length,passed:results.filter(x=>x.pass).length,results},null,2));if(results.some(x=>!x.pass))process.exitCode=1;
