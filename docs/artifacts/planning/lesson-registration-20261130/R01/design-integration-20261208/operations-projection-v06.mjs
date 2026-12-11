// R01 V06 projection review: shape-level synthetic validation, NOT product execution.
// Run: node operations-projection-v06.mjs [--write-schemas]
import fs from "node:fs";
function review(source,contract,sql){
const cp=x=>JSON.parse(JSON.stringify(x)),own=(x,k)=>Object.hasOwn(x,k),obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
const canon=x=>Array.isArray(x)?"["+x.map(canon).join(",")+"]":obj(x)?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}":JSON.stringify(x),eq=(a,b)=>canon(a)===canon(b);
const supported=new Set(["$defs","$ref","$schema","additionalProperties","allOf","anyOf","const","contains","description","else","enum","format","if","items","maxItems","maxLength","maximum","minItems","minLength","minimum","minProperties","not","oneOf","pattern","properties","required","then","type","uniqueItems","x-error_rules","x-hold"]);
function walk(s,fn,p=[]){if(!obj(s))return;fn(s,p);for(const k of ["$defs","properties"])for(const [n,v] of Object.entries(s[k]??{}))walk(v,fn,[...p,k,n]);for(const k of ["oneOf","anyOf","allOf"])s[k]?.forEach((x,i)=>walk(x,fn,[...p,k,i]));for(const k of ["items","additionalProperties","contains","not","if","then","else"])walk(s[k],fn,[...p,k]);}
function dateValid(x){const m=x.match(/^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(?:\.\d+)?(Z|[+-]\d\d:\d\d)$/i);if(!m)return false;const [y,mo,d,h,mi,se]=m.slice(1,7).map(Number);return y>=1&&mo>=1&&mo<=12&&d>=1&&d<=new Date(Date.UTC(y,mo,0)).getUTCDate()&&h<24&&mi<60&&se<60&&Number.isFinite(Date.parse(x))&&(m[7].toUpperCase()==="Z"||(+m[7].slice(1,3)<24&&+m[7].slice(4)<60));}
function valid(s,v,root=s){
 if(s===true)return true;if(s===false)return false;if(!s)return true;
 if(s.$ref){const k=s.$ref.split("/").pop();if(!own(root.$defs??{},k)||!valid(root.$defs[k],v,root))return false;}
 if(own(s,"const")&&!eq(v,s.const)||s.enum&&!s.enum.some(x=>eq(v,x)))return false;
 if(s.type&&!(Array.isArray(s.type)?s.type:[s.type]).some(t=>({object:obj(v),array:Array.isArray(v),string:typeof v==="string",integer:Number.isSafeInteger(v),number:typeof v==="number"&&Number.isFinite(v),boolean:typeof v==="boolean",null:v===null})[t]))return false;
 if(s.oneOf&&s.oneOf.filter(x=>valid(x,v,root)).length!==1||s.anyOf&&!s.anyOf.some(x=>valid(x,v,root))||s.allOf&&!s.allOf.every(x=>valid(x,v,root))||s.not&&valid(s.not,v,root))return false;
 if(s.if){const q=valid(s.if,v,root)?s.then:s.else;if(q&&!valid(q,v,root))return false;}
 if(typeof v==="number"&&(s.minimum!==undefined&&v<s.minimum||s.maximum!==undefined&&v>s.maximum))return false;
 if(typeof v==="string"){const l=Array.from(v).length;if(s.minLength!==undefined&&l<s.minLength||s.maxLength!==undefined&&l>s.maxLength||s.pattern&&!new RegExp(s.pattern).test(v))return false;if(s.format==="date-time"&&!dateValid(v)||s.format==="uuid"&&!/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(v)||s.format==="uri"&&!/^[A-Za-z][A-Za-z0-9+.-]*:[^\s]+$/.test(v))return false;}
 if(Array.isArray(v)){if(s.minItems!==undefined&&v.length<s.minItems||s.maxItems!==undefined&&v.length>s.maxItems||s.uniqueItems&&new Set(v.map(canon)).size!==v.length||s.items&&!v.every(x=>valid(s.items,x,root))||s.contains&&!v.some(x=>valid(s.contains,x,root)))return false;}
 if(obj(v)){if(s.minProperties!==undefined&&Object.keys(v).length<s.minProperties||s.required&&!s.required.every(k=>own(v,k)))return false;for(const k of Object.keys(v)){if(s.properties&&own(s.properties,k)){if(!valid(s.properties[k],v[k],root))return false;}else if(s.additionalProperties===false)return false;else if(obj(s.additionalProperties)&&!valid(s.additionalProperties,v[k],root))return false;}}
 return true;
}
const tests=[],test=(group,id,pass,detail)=>tests.push({group,id,pass:!!pass,...(detail===undefined?{}:{detail})}),throws=fn=>{try{fn();return false;}catch{return true;}};
const by=new Map(source.operations.map(x=>[x.id,x])),reg=contract.registry.definitions,cat=contract.error_catalog,sourceSchema=id=>by.get(id).data_schema,resolve=(s,r)=>s.$ref?r.$defs[s.$ref.split("/").pop()]:s;
function remove(s,k){if(s.properties)delete s.properties[k];if(s.required)s.required=s.required.filter(x=>x!==k);}
function baseSchema(s){const out=cp(s);walk(out,(n,path)=>{if(n.properties?.code?.const&&own(cat,n.properties.code.const)&&n.properties?.message)remove(n,"message");if(path[0]==="$defs"&&path[1]==="AIUsage"&&n.properties?.call_count)remove(n,"call_count");});return out;}
function omitRoot(s,keys){const out=cp(s);for(const k of keys)remove(out,k);for(const q of ["oneOf","anyOf","allOf"])if(out[q])out[q]=out[q].map(x=>omitRoot(x,keys));for(const q of ["if","then","else","not"])if(out[q])out[q]=omitRoot(out[q],keys);return out;}
const refsProjection={"Q27@2.REQUEST":{preparation_end_id:{index:1,role:"preparation"}},"Q29@2.REQUEST":{preparation_end_id:{index:1,role:"prior_preparation"}},"Q32@2.REQUEST":{original_start_id:{index:1,role:"original_attempt"}}};
const sameResultProjection={"REMOVE_MATERIAL@2.TASK":{CONFIRMED:{removed:{from:"RESULT.changed"},cleanup_required:{from:"RESULT.changed"}}}};
const schemas={},plans={},fieldAudit=[],fixtures=[],missing=[];
const stats={raw_bytes:0,stored_bytes:0,removed_required_result_fields:0,removed_duplicate_request_fields:0,required_field_trials:0,optional_field_trials:0,global_exits:0,recordable_global_exits:0};
const keywords=new Set();for(const o of source.operations)walk(o.data_schema,n=>Object.keys(n).forEach(k=>keywords.add(k)));test("static","source-keywords-supported",[...keywords].every(k=>supported.has(k)),[...keywords].sort());
for(const [code,d] of Object.entries(reg)){
 const ss=baseSchema(sourceSchema(d.source_id));if(d.kind==="REQUEST"&&refsProjection[code]){
 const rr=by.get(d.source_id).ref_rules,root=resolve(ss,ss);
 for(const [k,p] of Object.entries(refsProjection[code])){test("static","fixed-reference-role:"+code+":"+k,root.required?.includes(k)&&rr.min===2&&rr.max===2&&rr.roles.length===2&&rr.roles[p.index].role===p.role&&rr.roles[p.index].min===1&&rr.roles[p.index].max===1);remove(root,k);}
 }
 schemas[code]=ss;if(d.kind!=="TASK")continue;
 const original=sourceSchema(d.end.source_id),reduced=baseSchema(original),rs=resolve(reduced,reduced),out={$schema:original.$schema,$defs:cp(reduced.$defs??{}),oneOf:[]};plans[code]={};
 for(const b of rs.oneOf){
 const p=b.properties,oc=p.outcome.const,derive={...cp(d.end.outcomes[oc].result_projection.omit_and_derive),...(sameResultProjection[code]?.[oc]??{})},rootResult=resolve(p.data,reduced),r=omitRoot(rootResult,Object.keys(derive)),props={outcome:{const:oc}},req=["outcome"];
 if(!valid(r,{},reduced))req.push("result");props.result={allOf:[r,{type:"object",minProperties:1}]};
 for(const k of ["errors","effects","evidence"]){if(p[k].maxItems===0)continue;props[k]={...cp(p[k]),minItems:Math.max(1,p[k].minItems??0)};if((p[k].minItems??0)>0)req.push(k);}
 out.oneOf.push({type:"object",properties:props,required:req,additionalProperties:false});plans[code][oc]=derive;
 }
 schemas[code+"=>END"]=out;
 for(const b of by.get(d.source_id).actions.global_exits??[]){stats.global_exits++;if(b.exit==="RECORD_END"){stats.recordable_global_exits++;test("global-exit",code+":"+b.outcome+":"+b.error,!!d.end.outcomes[b.outcome]&&d.end.outcomes[b.outcome].allowed_errors.includes(b.error));}else test("global-exit",code+":"+b.exit+":"+b.error,["DIAGNOSTIC_ONLY","NO_WORK","RECONCILE_WITHOUT_END"].includes(b.exit)&&!!cat[b.error]&&(b.exit!=="RECONCILE_WITHOUT_END"||b.error==="DB_RESULT_UNKNOWN"));}
}
function get(x,p){for(const k of p.split(".")){if(!obj(x)||!own(x,k))return undefined;x=x[k];}return x;}
function value(rule,ctx){if(own(rule,"const"))return cp(rule.const);const x=get(ctx,rule.from);return x===undefined?undefined:rule.map?rule.map[x]:x;}
function requestProject(code,raw,refs=[]){if(!reg[code]||!valid(sourceSchema(reg[code].source_id),raw))throw Error("invalid source");const out=cp(raw);for(const [k,p] of Object.entries(refsProjection[code]??{})){if(!Number.isSafeInteger(refs[p.index])||refs[p.index]!==raw[k])throw Error("reference mismatch");delete out[k];}if(!valid(schemas[code],out))throw Error("invalid projected");return out;}
function requestRead(code,stored,refs=[]){if(!reg[code]||!valid(schemas[code],stored))throw Error("invalid stored");const out=cp(stored);for(const [k,p] of Object.entries(refsProjection[code]??{})){if(!Number.isSafeInteger(refs[p.index]))throw Error("missing ref");out[k]=refs[p.index];}if(!valid(sourceSchema(reg[code].source_id),out))throw Error("invalid reconstructed");return out;}
function projectValue(s,root,v,path=[]){
 if(!obj(s))return cp(v);if(s.$ref){const k=s.$ref.split("/").pop();return projectValue(root.$defs[k],root,v,["$defs",k]);}
 // A schema can have sibling properties and oneOf (e.g. REMOVE_MATERIAL). Process both.
 let out=cp(v);if(s.oneOf){const a=s.oneOf.filter(x=>valid(x,v,root));if(a.length===1)out=projectValue(a[0],root,out,path);}else if(s.anyOf){const a=s.anyOf.find(x=>valid(x,v,root));if(a)out=projectValue(a,root,out,path);}
 if(Array.isArray(v)&&s.items)return v.map(x=>projectValue(s.items,root,x,path));if(!obj(v))return out;
 for(const [k,x] of Object.entries(s.properties??{}))if(own(v,k))out[k]=projectValue(x,root,v[k],path);
 if(s.properties?.code?.const&&own(cat,s.properties.code.const)&&s.properties?.message)delete out.message;if(path[0]==="$defs"&&path[1]==="AIUsage"&&s.properties?.call_count)delete out.call_count;return out;
}
function validEnd(code,stored,ctx={}){
 if(!schemas[code+"=>END"]||!valid(schemas[code+"=>END"],stored))return false;const oc=stored.outcome,plan=plans[code]?.[oc];if(!plan)return false;const data=cp(stored.result??{});
 for(const [k,r] of Object.entries(plan)){if(own(data,k))return false;const v=value(r,{...ctx,RESULT:data});if(v===undefined)return false;data[k]=v;}
 return valid(baseSchema(sourceSchema(reg[code].end.source_id)),{outcome:oc,errors:stored.errors??[],effects:stored.effects??[],evidence:stored.evidence??[],data});
}
function projectEnd(code,raw,ctx={}){
 if(reg[code]?.kind!=="TASK")throw Error("unknown task");const src=sourceSchema(reg[code].end.source_id),rs=resolve(src,src);if(!valid(src,raw))throw Error("invalid actual result");const p=rs.oneOf.find(x=>x.properties.outcome.const===raw.outcome)?.properties;if(!p)throw Error("invalid outcome");const out={outcome:raw.outcome},result=projectValue(p.data,src,raw.data);
 for(const [k,r] of Object.entries(plans[code][raw.outcome])){const v=value(r,{...ctx,RESULT:raw.data});if(v===undefined||!eq(raw.data[k],v))throw Error("derived value mismatch:"+k);delete result[k];}
 if(Object.keys(result).length)out.result=result;for(const k of ["errors","effects","evidence"])if(raw[k].length)out[k]=projectValue(p[k],src,raw[k]);if(!validEnd(code,out,ctx))throw Error("invalid projected record");return out;
}
const L="00000000-0000-4000-8000-000000000001",U="https://fixture.invalid/object",T="2026-12-11T00:00:00Z",H="a".repeat(64),frame=(data,outcome="CONFIRMED",errors=[],effects=[],evidence=[])=>({outcome,errors,effects,evidence,data});
function witness(s,root=s,seed=0,depth=0){
 if(depth>40)throw Error("depth");if(s===false)throw Error("false");if(!obj(s))return null;
 if(s.$ref){const v=witness(root.$defs[s.$ref.split("/").pop()],root,seed,depth+1);if(valid(s,v,root))return v;if(obj(v)&&s.minProperties&&Object.keys(v).length<s.minProperties){v.fixture="value";if(valid(s,v,root))return v;}throw Error("ref");}
 if(own(s,"const"))return cp(s.const);if(s.enum)return cp(s.enum[seed%s.enum.length]);
 if((s.oneOf||s.anyOf)&&!s.properties&&!s.required){const al=s.oneOf??s.anyOf;for(let i=0;i<al.length;i++){try{const v=witness(al[(seed+i)%al.length],root,Math.floor(seed/al.length),depth+1);if(valid(s,v,root))return v;}catch{}}throw Error("alternative");}
 if(s.type==="array"||s.items||s.contains){const n=Math.max(s.minItems??0,s.contains?1:0),arr=[];for(let i=0;i<n;i++){const q=witness(i===0&&s.contains?s.contains:s.items??{},root,seed+i,depth+1);if(!valid(s.items??{},q,root))throw Error("item");arr.push(q);}if(valid(s,arr,root))return arr;throw Error("array");}
 if(s.type==="object"||s.properties||s.required||s.allOf||s.minProperties){
 let req=new Set(s.required??[]),props={...s.properties},v={};for(let round=0;round<5;round++){
 for(const k of req)if(!own(v,k))v[k]=props[k]?witness(props[k],root,seed,depth+1):"fixture";
 const choices=[...(s.allOf??[])];if(s.oneOf)choices.push(s.oneOf[seed%s.oneOf.length]);if(s.anyOf)choices.push(s.anyOf[seed%s.anyOf.length]);
 for(const q of choices){const branch=q.if?(valid(q.if,v,root)?q.then:q.else):q;if(!branch)continue;for(const k of branch.required??[])req.add(k);for(const [k,p] of Object.entries(branch.properties??{})){if(own(v,k)&&!valid(p,v[k],root)){if(own(p,"const"))v[k]=cp(p.const);else if(p.enum||p.type==="null"||!p.properties)v[k]=witness(p,root,seed,depth+1);}if(!props[k])props[k]=p;}}
 if(s.minProperties&&Object.keys(v).length<s.minProperties&&s.additionalProperties!==false)v.fixture="value";if(valid(s,v,root))return v;}
 throw Error("object");}
 if(s.type==="string"||s.pattern||s.format){if(s.format==="uuid")return L;if(s.format==="uri"||s.pattern?.includes("https"))return U;if(s.format==="date-time")return T;if(s.pattern==="^/")return "/fixture";if(s.pattern?.includes("{64}"))return H;return "fixture".padEnd(s.minLength??1,"x").slice(0,s.maxLength??256);}
 if(s.type==="integer"||s.type==="number")return Math.min(s.maximum??9007199254740991,(s.minimum??0)+(seed%3));if(s.type==="boolean")return !!(seed%2);if(s.type==="null")return null;return null;
}
function find(s,root=s){for(let seed=0;seed<120;seed++){try{const v=witness(s,root,seed);if(valid(s,v,root))return v;}catch{}}return undefined;}
for(const [code,d] of Object.entries(reg)){
 const ss=sourceSchema(d.source_id),v=find(ss);if(v===undefined){missing.push(code);continue;}const refs=[100,101];for(const [k,p] of Object.entries(refsProjection[code]??{}))refs[p.index]=v[k];
 let stored;try{stored=requestProject(code,v,refs);}catch(e){missing.push(code+":"+e.message);continue;}
 test("request/task","roundtrip:"+code,eq(requestRead(code,stored,refs),v));test("request/task","unknown-extra:"+code,!valid(schemas[code],{...stored,_raw_trace:"secret"}));
 for(const k of Object.keys(stored)){const q=cp(stored);delete q[k];const required=!valid(schemas[code],q);stats[required?"required_field_trials":"optional_field_trials"]++;fieldAudit.push({code,field:k,required_for_shape:required});}
 for(const [k,p] of Object.entries(refsProjection[code]??{})){stats.removed_duplicate_request_fields++;test("minimality","duplicate-ref-rejected:"+code+":"+k,!valid(schemas[code],{...stored,[k]:v[k]}));const bad=cp(refs);bad[p.index]=v[k]+1;test("minimality","wrong-ref:"+code+":"+k,throws(()=>requestProject(code,v,bad)));}
 fixtures.push({code,kind:d.kind,actual:v,stored,refs});if(d.kind!=="TASK")continue;
 const os=sourceSchema(d.end.source_id),rs=resolve(os,os);
 for(const br of rs.oneOf){
 const oc=br.properties.outcome.const,pl=plans[code][oc];let raw=find(br,os);
 if(raw===undefined&&code==="REMOVE_MATERIAL@2.TASK"&&oc==="CONFIRMED")raw=frame({lesson_id:L,url:U,changed:true,removed:true,cleanup_required:true,removal_kind:"ATTACHED"});
 if(raw===undefined||!valid(br,raw,os)){missing.push(code+"=>"+oc);continue;}
 // Synthetic causal facts for shape testing. These are NOT real runtime evidence.
 const ctx={REQUEST:{code:"Q10@2.REQUEST",data:{lesson_id:L,url:U,decision:"APPROVE"}},TASK:{data:{lesson_id:L,url:U,reserved_url:U,resource_ref:"fixture",location:"LOCAL"}}};
 for(const [k,r] of Object.entries(pl)){if(r.from==="REQUEST.code")ctx.REQUEST.code=raw.data[k]==="LATEST"?"Q11@2.REQUEST":"Q10@2.REQUEST";else if(r.from&&r.from!=="RESULT.changed"){const q=r.from.split(".");ctx[q[0]].data[q[2]]=raw.data[k];}}
 let out;try{out=projectEnd(code,raw,ctx);}catch(e){missing.push(code+"=>"+oc+":"+e.message);continue;}
 stats.raw_bytes+=JSON.stringify(raw).length;stats.stored_bytes+=JSON.stringify(out).length;stats.removed_required_result_fields+=Object.keys(pl).length;
 test("end","project:"+code+":"+oc,validEnd(code,out,ctx));test("end","invalid-outcome:"+code+":"+oc,!validEnd(code,{...out,outcome:"RUNNING"},ctx));test("end","forbid-extra:"+code+":"+oc,!validEnd(code,{...out,trace:"raw"},ctx));test("end","forbid-empty-result:"+code+":"+oc,!validEnd(code,{...out,result:{}},ctx));
 for(const k of ["errors","effects","evidence"])if(!own(out,k))test("minimality","forbid-empty-array:"+code+":"+oc+":"+k,!validEnd(code,{...out,[k]:[]},ctx));
 for(const [k,r] of Object.entries(pl)){test("minimality","duplicate-derived:"+code+":"+oc+":"+k,!validEnd(code,{...out,result:{...(out.result??{}),[k]:raw.data[k]}},ctx));if(r.from&&r.from!=="RESULT.changed"){const bad=cp(ctx),q=r.from.split(".");if(q.length===3)delete bad[q[0]].data[q[2]];else delete bad.REQUEST.code;test("minimality","missing-derivation:"+code+":"+oc+":"+k,!validEnd(code,out,bad));}}
 for(const k of Object.keys(out.result??{})){const q=cp(out);delete q.result[k];if(!Object.keys(q.result).length)delete q.result;const required=!validEnd(code,q,ctx);stats[required?"required_field_trials":"optional_field_trials"]++;fieldAudit.push({code,outcome:oc,field:k,required_for_shape:required});}
 if(oc!=="CONFIRMED"){const q=cp(out);delete q.errors;test("end","missing-errors:"+code+":"+oc,!validEnd(code,q,ctx));test("end","commit-unknown-is-not-END:"+code+":"+oc,!validEnd(code,{...out,errors:[{code:"DB_RESULT_UNKNOWN"}]},ctx));}
 fixtures.push({kind:"END",code,actual:raw,stored:out,context:ctx});
 }
}
const C={REQUEST:{code:"Q10@2.REQUEST",data:{lesson_id:L}},TASK:{data:{}}},save="SAVE_LESSON@2.TASK",saveRaw=frame({lesson_id:L,copy:"DRAFT",changed:true,attached_urls:[]});
test("counterexample","save-no-duplicate",eq(projectEnd(save,saveRaw,C),{outcome:"CONFIRMED",result:{changed:true,attached_urls:[]}}));
test("counterexample","wrong-request-copy",throws(()=>projectEnd(save,{...saveRaw,data:{...saveRaw.data,copy:"LATEST"}},C)));
test("counterexample","wrong-lesson",throws(()=>projectEnd(save,{...saveRaw,data:{...saveRaw.data,lesson_id:"00000000-0000-4000-8000-000000000002"}},C)));
test("counterexample","save-noop-needs-changed",!validEnd(save,{outcome:"CONFIRMED",result:{attached_urls:[]}},C));
const invalid=frame({changed:false},"NOT_REACHED",[{code:"INPUT_INVALID",message:"fixture",field:"/title"}]);
test("counterexample","input-error-minimal",eq(projectEnd(save,invalid,C),{outcome:"NOT_REACHED",errors:[{code:"INPUT_INVALID",field:"/title"}]}));
test("counterexample","input-error-missing-field",!validEnd(save,{outcome:"NOT_REACHED",errors:[{code:"INPUT_INVALID"}]},C));
test("counterexample","wrong-task-error",!validEnd(save,{outcome:"FAILED",errors:[{code:"EXTERNAL_REJECT"}]},C));
test("counterexample","confirmed-error",!validEnd(save,{outcome:"CONFIRMED",result:{changed:true,attached_urls:[]},errors:[{code:"INPUT_INVALID",field:"/title"}]},C));
test("counterexample","error-message-redundant",!validEnd(save,{outcome:"NOT_REACHED",errors:[{code:"INPUT_INVALID",field:"/title",message:"fixture"}]},C));
const deny="ACCEPT_AUTH_DECISION@2.TASK",dc={REQUEST:{code:"Q24@2.REQUEST",data:{decision:"DENY"}},TASK:{data:{}}};test("counterexample","deny-is-normal",eq(projectEnd(deny,frame({accepted:true,decision:"DENY"}),dc),{outcome:"CONFIRMED"}));test("counterexample","deny-not-approve",throws(()=>projectEnd(deny,frame({accepted:true,decision:"APPROVE"}),dc)));
const conv="CONVERT_LESSON@2.TASK",cv=frame({content:{title:"abc",arbitrary:{code:"AUTH_INVALID",message:"legitimate value",call_count:2}},grounding:[],issues:[],status:"READY",usage:{method:"AI",actual_model:"fixture@1",call_count:3}}),cvp=projectEnd(conv,cv,{});
test("counterexample","technical-count-removed",!own(cvp.result.usage,"call_count")&&cvp.result.usage.actual_model==="fixture@1");test("counterexample","business-content-not-redacted",eq(cvp.result.content,cv.data.content));test("counterexample","technical-count-rejected",!validEnd(conv,{...cvp,result:{...cvp.result,usage:{...cvp.result.usage,call_count:3}}},{}));
const obs="EXECUTE_EXTERNAL@2.TASK",unknown={outcome:"UNKNOWN",result:{effect_disposition:"POSSIBLE",confirmed_facts:[]},errors:[{code:"EFFECT_UNKNOWN"}]};test("counterexample","unknown-effect-retained",validEnd(obs,unknown));test("counterexample","unknown-without-effect-disposition",!validEnd(obs,{outcome:"UNKNOWN",errors:[{code:"EFFECT_UNKNOWN"}]}));
const rm="REMOVE_MATERIAL@2.TASK",rmctx={REQUEST:{data:{lesson_id:L,url:U}},TASK:{data:{}}};
for(const changed of [true,false]){const raw=frame({lesson_id:L,url:U,changed,removed:changed,cleanup_required:changed,removal_kind:"ATTACHED"});test("counterexample","material-remove-"+changed,eq(projectEnd(rm,raw,rmctx),{outcome:"CONFIRMED",result:{changed,removal_kind:"ATTACHED"}}));test("counterexample","material-remove-mismatch-"+changed,throws(()=>projectEnd(rm,{...raw,data:{...raw.data,cleanup_required:!changed}},rmctx)));}
test("counterexample","material-removal-kind-retained",!validEnd(rm,{outcome:"CONFIRMED",result:{changed:true}},rmctx));
test("counterexample","actual-preparation-approval-id-required",throws(()=>requestRead("Q27@2.REQUEST",{item_indices:[0],decision:"APPROVE"},[2])));
function refRoles(code,refs,rows,account){
 const rules=by.get(reg[code].source_id).ref_rules;
 if(!Array.isArray(refs)||new Set(refs).size!==refs.length||refs.length<(rules.min??0)||rules.max!=null&&refs.length>rules.max)return false;
 const ids=refs.map(id=>{const r=rows[id];if(!r||r.account_id!==account)return null;if(r.operation_code!=="END")return reg[r.operation_code]?.source_id??null;if(r.record_refs.length!==1)return null;const t=rows[r.record_refs[0]];return t&&t.account_id===account&&reg[t.operation_code]?.kind==="TASK"?reg[t.operation_code].end.source_id:null;});if(ids.some(x=>!x))return false;
 let i=0;for(const role of rules.roles??[]){let n=0;const min=role.min??(role.position!=null?1:0),max=role.max===undefined?(role.position!=null?1:Infinity):role.max??Infinity;while(i<ids.length&&n<max&&role.allowed_ops_ids.includes(ids[i])){n++;i++;}if(n<min)return false;}return i===ids.length;
}
const rows={1:{account_id:1,operation_code:"CREATE_ACCOUNT@2.TASK",record_refs:[]},2:{account_id:1,operation_code:"END",record_refs:[1]},3:{account_id:1,operation_code:"PREPARE@2.TASK",record_refs:[]},4:{account_id:1,operation_code:"END",record_refs:[3]},5:{account_id:2,operation_code:"PREPARE@2.TASK",record_refs:[]},6:{account_id:2,operation_code:"END",record_refs:[5]},7:{account_id:1,operation_code:"EXECUTE_EXTERNAL@2.TASK",record_refs:[]}};
for(const code of ["Q27@2.REQUEST","Q29@2.REQUEST","Q32@2.REQUEST"]){const right=code.startsWith("Q32")?7:4;test("reference",code+":exact-role",refRoles(code,[2,right],rows,1));for(const [n,refs] of [["wrong-order",[right,2]],["cross-account",[2,6]],["duplicate",[2,2]],["missing",[2,9]],["missing-role",[2]]])test("reference",code+":"+n,!refRoles(code,refs,rows,1));}
for(const [code,s] of Object.entries(schemas)){let ok=true;walk(s,n=>{if(n.$ref&&!own(s.$defs??{},n.$ref.split("/").pop()))ok=false;});test("static","closed:"+code,ok);}
test("static","four-tables",(sql.match(/CREATE TABLE /g)||[]).length===4&&!sql.includes("CREATE TABLE operation_records"));test("static","known-code-list",Object.keys(reg).every(k=>sql.includes("'"+k+"'")));
return {schemas,plans,refsProjection,sameResultProjection,fixtures,fieldAudit,stats,tests,missing};
}
const read=f=>fs.readFileSync(new URL(f,import.meta.url),"utf8");
const r=review(JSON.parse(read("db-operations-review-v05.json")),JSON.parse(read("operations-single-table-contract-v06.json")),read("db-physical-review-v06.sql"));
if(process.argv.includes("--write-schemas")) fs.writeFileSync(new URL("operations-projected-schemas-v06.json",import.meta.url),JSON.stringify({schemas:r.schemas,plans:r.plans,refsProjection:r.refsProjection,sameResultProjection:r.sameResultProjection},null,2)+"\n");
console.log(JSON.stringify({stats:r.stats,tests:r.tests,missing:r.missing,fieldAudit:r.fieldAudit},null,2));
if(r.tests.some(t=>!t.pass)||r.missing.length)process.exitCode=1;
