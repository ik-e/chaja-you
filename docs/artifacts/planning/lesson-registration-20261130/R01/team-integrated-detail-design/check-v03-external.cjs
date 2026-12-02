/* Focused subset evaluator and synthetic schema regression, not full JSON Schema or provider execution. */
const fs=require('node:fs');const path=require('node:path');
function check(defs){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function valid(s,v){
 if(s===true)return true;if(s===false)return false;
 if(s.$ref&&!valid(defs[s.$ref.split("/").pop()],v))return false;
 if(Object.hasOwn(s,"const")&&!eq(s.const,v))return false;
 if(s.enum&&!s.enum.some(x=>eq(x,v)))return false;
 const type=v===null?"null":Array.isArray(v)?"array":typeof v;
 if(s.type&&!(Array.isArray(s.type)?s.type:[s.type]).some(t=>t===type||t==="integer"&&Number.isInteger(v)))return false;
 if(s.allOf&&!s.allOf.every(x=>valid(x,v)))return false;
 if(s.anyOf&&!s.anyOf.some(x=>valid(x,v)))return false;
 if(s.oneOf&&s.oneOf.filter(x=>valid(x,v)).length!==1)return false;
 if(s.not&&valid(s.not,v))return false;
 if(s.if){const b=valid(s.if,v)?s.then:s.else;if(b&&!valid(b,v))return false;}
 if(typeof v==="string"){let n=Array.from(v).length;if(s.minLength!==undefined&&n<s.minLength||s.maxLength!==undefined&&n>s.maxLength||s.pattern&&!new RegExp(s.pattern).test(v))return false;}
 if(typeof v==="number"&&(s.minimum!==undefined&&v<s.minimum||s.maximum!==undefined&&v>s.maximum))return false;
 if(Array.isArray(v)){if(s.minItems!==undefined&&v.length<s.minItems||s.maxItems!==undefined&&v.length>s.maxItems||s.uniqueItems&&new Set(v.map(x=>JSON.stringify(x))).size!==v.length||s.items&&!v.every(x=>valid(s.items,x))||s.contains&&!v.some(x=>valid(s.contains,x)))return false;}
 if(type==="object"){let n=Object.keys(v).length;if(s.minProperties!==undefined&&n<s.minProperties||s.maxProperties!==undefined&&n>s.maxProperties||s.required&&!s.required.every(x=>Object.hasOwn(v,x)))return false;for(const[k,x]of Object.entries(v)){if(s.propertyNames&&!valid(s.propertyNames,k))return false;if(s.properties&&Object.hasOwn(s.properties,k)){if(!valid(s.properties[k],x))return false;}else if(s.additionalProperties===false||typeof s.additionalProperties==="object"&&!valid(s.additionalProperties,x))return false;}}
 return true;
 }
 const tests=[];function test(key,label,v,expected){const actual=valid(defs[key],v);tests.push({key,label,expected,actual,pass:actual===expected});}
 const id="00000000-0000-4000-8000-000000000001",target="00000000-0000-4000-8000-000000000002";
 const attempts=["NOT_ATTEMPTED","ATTEMPTED","UNKNOWN"],outcomes=["UNDETERMINED","RETURNED","BLOCKED","ERROR","UNKNOWN","NOT_REACHED"];
 for(const attempt of attempts)for(const outcome of outcomes)test("ReadExecution",attempt+"/"+outcome,{attempt,outcome},outcome==="RETURNED"?attempt==="ATTEMPTED":outcome==="NOT_REACHED"?attempt==="NOT_ATTEMPTED":true);
 const initial={phase:"ACCEPTED",result:"UNDETERMINED",effects:{},dispatches:{},query_result:"UNDETERMINED",attempt_verdict:"NOT_ATTEMPTED"};
 const end={phase:"ENDED",result:"CONFIRMED",effects:{},dispatches:{},ended_at:"2026-12-02T04:00:00Z",result_evidence_id:id,query_result:"RETURNED",attempt_verdict:"ATTEMPTED"};
 test("Store_goal_state","initial READ",initial,true);
 test("Store_goal_state","confirmed returned attempted",end,true);
 test("Store_goal_state","returned without attempt",{...end,attempt_verdict:"NOT_ATTEMPTED"},false);
 test("Store_goal_state","confirmed unknown outcome",{...end,query_result:"UNKNOWN"},false);
 test("Store_goal_state","confirmed blocked outcome",{...end,query_result:"BLOCKED"},false);
 test("Store_goal_state","not reached positive nonreach",{...end,result:"NOT_REACHED",query_result:"NOT_REACHED",attempt_verdict:"NOT_ATTEMPTED"},true);
 test("Store_goal_state","not reached after attempt",{...end,result:"NOT_REACHED"},false);
 test("Store_goal_state","blocked without implying nonreach",{...end,result:"UNKNOWN",query_result:"BLOCKED",attempt_verdict:"UNKNOWN"},true);
 test("Store_goal_state","returned incomplete coverage not automatic success",{...end,result:"UNKNOWN"},true);
 const w={item:{work_id:id,goal_id:target,phase:"ENDED",accepted:true,result:"CONFIRMED"},intent:{platform_id:"PL01",goal_key:"PL01-Q01",operation:"READ",query:{purpose:"STATUS",route:"PUBLIC",paths:["/title"],collection_key:"products"}},disposition:"ACCEPTED",access:{availability:"NOT_REQUIRED"},read_execution:{attempt:"ATTEMPTED",outcome:"RETURNED"}};
 test("WorkGoalView","valid confirmed READ",w,true);
 test("WorkGoalView","confirmed query error",{...w,read_execution:{attempt:"ATTEMPTED",outcome:"ERROR"}},false);
 test("WorkGoalView","confirmed query non-attempt",{...w,read_execution:{attempt:"NOT_ATTEMPTED",outcome:"RETURNED"}},false);
 test("WorkGoalView","unknown returned query",{...w,item:{...w.item,result:"UNKNOWN"}},true);
 test("WorkGoalView","not reached positive nonreach",{...w,item:{...w.item,result:"NOT_REACHED"},read_execution:{attempt:"NOT_ATTEMPTED",outcome:"NOT_REACHED"}},true);
 test("WorkGoalView","not reached attempted",{...w,item:{...w.item,result:"NOT_REACHED"}},false);
 return tests;
}
const tests=check(JSON.parse(fs.readFileSync(path.join(__dirname,'exchange-v03.json'),'utf8')).$defs);console.log(JSON.stringify({total:tests.length,passed:tests.filter(x=>x.pass).length,failed:tests.filter(x=>!x.pass)},null,2));if(tests.some(x=>!x.pass))process.exitCode=1;
