// Limited independent reference model/shape review; run from repository root. No product calls.
const fs=require("node:fs"),path=require("node:path");
const read=p=>JSON.parse(fs.readFileSync(p,"utf8"));
const model=read(path.join(__dirname,"composition-review-v01.json"));
const src=Object.fromEntries(Object.entries(model.sources).map(([k,v])=>[k,read(v.path)]));
const next=read(path.join(__dirname,"internal-io-v02.schema.json"));
const fixtures=read(path.join(__dirname,"composition-fixtures-v01.json")).cases;
function verify(comp,v1,v2,e,c,t,d,lineage,oldfx,fixtures){
 const checks=[],results=[],unhandled=new Set();
 const ck=(id,ok,detail)=>checks.push({id,verdict:ok?"pass":"fail",detail});
 const eq=(a,b)=>{if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;let k=Object.keys(a);return k.length===Object.keys(b).length&&k.every(x=>Object.hasOwn(b,x)&&eq(a[x],b[x]));};
 const exact=(a,b)=>a.length===b.length&&new Set(a).size===a.length&&new Set(b).size===b.length&&a.every(k=>b.includes(k));
 const supported=new Set("$ref type const enum properties required additionalProperties propertyNames minProperties maxProperties items minItems maxItems uniqueItems contains minContains maxContains minLength maxLength pattern minimum maximum exclusiveMinimum exclusiveMaximum oneOf anyOf allOf not if then else description title format $comment default examples $schema $id $defs".split(" "));
 function valid(s,v,root,depth=0){if(depth>120)throw Error("ref recursion");if(s===true)return true;if(s===false)return false;if(!s||typeof s!=="object")throw Error("bad schema");for(const k of Object.keys(s))if(!supported.has(k))unhandled.add(k);const test=(s,x=v,r=root)=>valid(s,x,r,depth+1);
  if(s.$ref){let [uri,frag]=s.$ref.split("#"),r=uri===""?root:uri===e.$id?e:uri===v1.$id?v1:uri===v2.$id?v2:null;if(!r||!frag?.startsWith("/"))throw Error("unresolved "+s.$ref);let x=frag.split("/").slice(1).reduce((o,k)=>o?.[k.replace(/~1/g,"/").replace(/~0/g,"~")],r);if(!test(x,v,r))return false}
  if(Object.hasOwn(s,"const")&&!eq(s.const,v)||s.enum&&!s.enum.some(x=>eq(x,v)))return false;
  const o=v!==null&&typeof v==="object"&&!Array.isArray(v);const typ=t=>t==="null"?v===null:t==="object"?o:t==="array"?Array.isArray(v):t==="integer"?Number.isInteger(v):t==="number"?typeof v==="number"&&Number.isFinite(v):typeof v===t;
  if(s.type&&!(Array.isArray(s.type)?s.type:[s.type]).some(typ))return false;
  if(typeof v==="string"){let n=[...v].length;if(s.minLength!==undefined&&n<s.minLength||s.maxLength!==undefined&&n>s.maxLength||s.pattern!==undefined&&!new RegExp(s.pattern,"u").test(v))return false}
  if(typeof v==="number"&&(s.minimum!==undefined&&v<s.minimum||s.maximum!==undefined&&v>s.maximum||s.exclusiveMinimum!==undefined&&v<=s.exclusiveMinimum||s.exclusiveMaximum!==undefined&&v>=s.exclusiveMaximum))return false;
  if(Array.isArray(v)){if(s.minItems!==undefined&&v.length<s.minItems||s.maxItems!==undefined&&v.length>s.maxItems||s.uniqueItems&&v.some((x,i)=>v.slice(0,i).some(y=>eq(x,y)))||s.items!==undefined&&!v.every(x=>test(s.items,x)))return false;if(s.contains!==undefined){let n=v.filter(x=>test(s.contains,x)).length;if(n<(s.minContains??1)||s.maxContains!==undefined&&n>s.maxContains)return false}}
  if(o){let k=Object.keys(v);if(s.minProperties!==undefined&&k.length<s.minProperties||s.maxProperties!==undefined&&k.length>s.maxProperties||s.required&&!s.required.every(x=>Object.hasOwn(v,x))||s.propertyNames&&!k.every(x=>test(s.propertyNames,x)))return false;for(let x of k){if(Object.hasOwn(s.properties??{},x)){if(!test(s.properties[x],v[x]))return false}else if(s.additionalProperties!==undefined&&!test(s.additionalProperties,v[x]))return false}}
  if(s.allOf&&!s.allOf.every(x=>test(x))||s.anyOf&&!s.anyOf.some(x=>test(x))||s.oneOf&&s.oneOf.filter(x=>test(x)).length!==1||s.not!==undefined&&test(s.not))return false;
  if(s.if!==undefined){if(test(s.if)){if(s.then!==undefined&&!test(s.then))return false}else if(s.else!==undefined&&!test(s.else))return false}return true
 }
 const routes=c.routes.map(x=>x.id),storyIds=t.api_stories.map(x=>x.id),actionIds=t.actions.map(x=>x.id),fids=d.tables.flatMap(x=>x.fields.map(y=>x.name+"."+y.name));
 ck("CO01",exact(comp.coverage.routes.map(x=>x.id),routes),"all existing route IDs indexed");
 ck("CO02",exact(comp.coverage.stories.map(x=>x.id),storyIds)&&comp.coverage.stories.every(x=>x.route_refs.every(k=>routes.includes(k))),"all 48 story route references");
 ck("CO03",exact(comp.coverage.actions.map(x=>x.id),actionIds)&&comp.coverage.actions.every(x=>x.api_refs.every(k=>routes.includes(k))&&x.stories.every(k=>storyIds.includes(k))),"all 349 action route/story references; not action semantics");
 ck("CO04",exact(comp.coverage.fields,lineage.fields.map(x=>x.id))&&exact(comp.coverage.fields,fids),"97 field indexes retained; not minimality");
 ck("CO05",comp.bridges.length===16&&new Set(comp.bridges.map(x=>x.id)).size===16&&comp.bridges.every(x=>x.status!=="PASS"),"bridge obligations without unearned proof");
 ck("CO06",comp.findings.every(x=>x.fixture_refs.every(y=>fixtures.some(z=>z.id===y))),"all counterexample references resolve");
 ck("CO07",v2.$defs.I4Request.oneOf.length===5&&v2.$defs.I4Response.oneOf.length===5&&!Object.hasOwn(v2.$defs.DiscoveryReadRequest.properties,"query"),"necessary read variant and duplicate query removed");
 ck("CO08",exact(comp.coverage.transactions,c.transactions.map(x=>x.id))&&exact(comp.coverage.components,c.components.map(x=>x.id)),"TX and logical component inventory retained");
 let refs=[];function scan(x){if(!x||typeof x!=="object")return;if(x.$ref)refs.push(x.$ref);for(const v of Object.values(x))scan(v)}scan(v2.$defs);
 ck("CO09",refs.every(r=>{let [u,f]=r.split("#"),src=u===""?v2:u===e.$id?e:null;return src&&f?.startsWith("/")&&f.split("/").slice(1).reduce((x,k)=>x?.[k],src)!==undefined}),"candidate v02 refs resolve to v02 or existing exchange");
 for(const f of fixtures){try{let old=valid(v1.$defs[f.schema],f.value,v1),next=valid(v2.$defs[f.schema],f.value,v2);results.push({id:f.id,old,next,expected_old:f.old,expected_next:f.next,verdict:old===f.old&&next===f.next?"pass":"fail"})}catch(err){results.push({id:f.id,verdict:"fail",error:String(err)})}}
 let regression=oldfx.cases.map(f=>{try{let run=(s)=>valid(s.$defs[f.input_schema],f.request,s)&&(!f.output_schema||valid(s.$defs[f.output_schema],f.response,s));let old=run(v1),next=run(v2);return {id:f.id,old,next,expected:f.expect_shape,verdict:old===f.expect_shape&&next===f.expect_shape?"pass":"fail"}}catch(err){return {id:f.id,verdict:"fail",error:String(err)}}});
 ck("CO10",results.every(x=>x.verdict==="pass"),"targeted v01/v02 shape counterexamples");
 ck("CO11",regression.every(x=>x.verdict==="pass"),"all prior 35 fixture shape expectations preserved; semantic rerun separate");
 const by=id=>fixtures.find(x=>x.id===id).value,copy=x=>JSON.parse(JSON.stringify(x)),cases=[];
 function test(id,expected,fn){try{let actual=fn();cases.push({id,expected,actual,verdict:eq(actual,expected)?"pass":"fail"})}catch(err){cases.push({id,verdict:"fail",error:String(err)})}}
 // Small independent reference guards and state models; not product implementation or provider proof.
 const prep=by("CE10"),out=by("CE11"),basis=out.values.latest_basis;
 function retainedBasis(q,r,trustedEquivalence){let b=r.values.latest_basis;if(!b||!q.source.latest||b.lesson_id!==q.source.lesson_id||!eq(b.profile_ref,q.rule.profile))return false;if(b.lesson_revision===q.source.latest.revision)return true;return !!trustedEquivalence&&eq(q.current_preparation?.i2_basis,b)&&q.current_preparation?.prep_token===r.values.prep_token&&trustedEquivalence.lesson_id===b.lesson_id&&trustedEquivalence.original_revision===b.lesson_revision&&trustedEquivalence.current_revision===q.source.latest.revision&&trustedEquivalence.relevant_digest===b.input_digest&&trustedEquivalence.proof_ref!==undefined&&q.evidence_refs.includes(trustedEquivalence.proof_ref);}
 const syntheticProof={lesson_id:basis.lesson_id,original_revision:basis.lesson_revision,current_revision:prep.source.latest.revision,relevant_digest:basis.input_digest,proof_ref:prep.evidence_refs[0]};
 test("S01-v01-revision-rule-counterexample",false,()=>basis.lesson_revision===prep.source.latest.revision);
 test("S02-retained-source-qualified",true,()=>retainedBasis(prep,out,syntheticProof));
 test("S03-retained-source-no-proof",false,()=>retainedBasis(prep,out,null));
 test("S04-retained-source-different-digest",false,()=>retainedBasis(prep,out,{...syntheticProof,relevant_digest:"c".repeat(64)}));
 function compose(q,r,ctx){const v=r.values;if(r.kind!=="EVALUATED"||!eq(q.scope,r.scope)||!exact(Object.keys(v.apply_values),Object.keys(v.provenance??{})))return null;if(!ctx.qualified||ctx.rule_ref!==q.rule.rule_ref)return null;const p={rule_ref:ctx.rule_ref,apply_values:v.apply_values,issues:v.issues,ready:v.ready,eligible:v.eligible,shared_impact:ctx.shared_impact,effect_plan:ctx.effect_plan,consents:ctx.consents};for(const [a,b] of [["provenance","provenance"],["latest_basis","i2_basis"],["prep_token","prep_token"]])if(v[a]!==undefined)p[b]=v[a];if(ctx.answers!==undefined)p.answers=ctx.answers;return valid(e.$defs.Store_preparation,p,e)?p:null}
 const ctx={rule_ref:prep.rule.rule_ref,qualified:true,shared_impact:[],effect_plan:{},consents:[]};
 test("S05-prepare-review-bridge",true,()=>eq(compose(prep,out,ctx),by("CE13").preparation));
 test("S06-prepare-missing-effect-context",null,()=>compose(prep,out,{...ctx,qualified:false}));
 // The trusted scope/permission and allowed path facts below are synthetic assumptions, never authority.
 function allowRead(q,state){const op=q.goal.selection.operation;if(!state.allowed||state.phase==="ENDED")return false;if(q.kind==="ACCEPTED_READ")return op==="READ"&&eq(q.goal.selection.query,q.query);if(q.kind!=="VERIFICATION_READ"||op==="READ"||!["EXECUTING","VERIFYING"].includes(state.phase)||!state.exactReadDispatch)return false;const z=q.query.prior_effect;if(q.query.purpose==="EFFECT")return z?.work_id===q.goal.scope.work_id&&z?.goal_id===q.goal.scope.goal_id&&Object.hasOwn(q.goal.accepted.effect_plan,z.effect_id);return q.query.purpose==="STATUS"&&state.exactStatusScope}
 const vr=by("CE01"),readState={allowed:true,phase:"VERIFYING",exactReadDispatch:true,exactStatusScope:true};
 test("S07-mutation-verification-allowed-by-model",true,()=>allowRead(vr,readState));
 test("S08-no-fake-accepted-read",false,()=>allowRead(by("CE14"),readState));
 test("S09-old-ended-goal-cannot-dispatch",false,()=>allowRead(vr,{...readState,phase:"ENDED"}));
 test("S10-wrong-prior-effect",false,()=>allowRead({...vr,query:{...vr.query,prior_effect:{...vr.query.prior_effect,effect_id:"foreign"}}},readState));
 test("S11-authorization-loss",false,()=>allowRead(vr,{...readState,allowed:false}));
 function discoverAllowed(q,proof){const s=q.request.scope,a=q.access,k=q.request.request.query;return !!proof&&proof.qualified&&proof.owner===q.authority.owner_id&&proof.rule===q.rule.rule_ref&&s.kind==="STANDALONE"&&s.platform_id===q.rule.platform_id&&s.environment===q.rule.environment&&k.purpose==="DISCOVERY"&&k.route==="MANAGEMENT"&&a.kind==="STANDALONE_MANAGEMENT"&&s.external_account_id===a.external_account_id&&s.access_id===a.access_id&&s.generation===a.generation&&proof.account===a.external_account_id&&proof.generation===a.generation&&eq(proof.query,k)&&a.permission_evidence_refs.includes(proof.ref)}
 const dr=by("CE03"),dp={qualified:true,owner:dr.authority.owner_id,rule:dr.rule.rule_ref,account:dr.access.external_account_id,generation:dr.access.generation,query:dr.request.request.query,ref:dr.access.permission_evidence_refs[0]};
 test("S12-standalone-qualified-read",true,()=>discoverAllowed(dr,dp));
 test("S13-standalone-wrong-account",false,()=>discoverAllowed(dr,{...dp,account:"foreign"}));
 test("S14-standalone-no-proof",false,()=>discoverAllowed(dr,null));
 function evidenceRefs(items,trusted,q){const ids=[];for(const x of items){let k=trusted[x.correlation?.occurrence_id];if(!k||!k.independentlyQualified||!eq(k.scope,x.scope)||!eq(k.facts,x.facts)||x.scope.work_id!==q.goal.scope.work_id||x.scope.goal_id!==q.goal.scope.goal_id||x.correlation.prior_record_id!==q.query_ref)continue;if(!ids.includes(k.record_id))ids.push(k.record_id)}return ids}
 const ob=by("CE06"),record="synthetic-record",known={[ob.correlation.occurrence_id]:{independentlyQualified:true,scope:ob.scope,facts:ob.facts,record_id:record}};
 test("S15-no-self-qualification",[],()=>evidenceRefs([ob],{},vr));
 test("S16-qualified-exact-occurrence", [record],()=>evidenceRefs([ob,ob],known,vr));
 test("S17-foreign-scope-evidence",[],()=>evidenceRefs([{...ob,scope:{...ob.scope,goal_id:"foreign"}}],known,vr));
 function freshFence(){return {phase:"RESERVED",currentAccess:true,sent:0,claim:"RESERVED",attempt:"NOT_ATTEMPTED"}}
 function consume(s){if(s.phase==="CONSUMED")return "ALREADY_CONSUMED";if(s.phase!=="RESERVED"||!s.currentAccess)return "NOT_AUTHORIZED";s.phase="CONSUMED";s.claim="UNRESOLVED";s.attempt="UNKNOWN";return "CONSUMED"}
 function send(s,response,liveExclusive){if(response!=="CONSUMED"||s.phase!=="CONSUMED"||!s.currentAccess||!liveExclusive||s.sent!==0)return false;s.sent++;return true}
 test("S18-one-shot-duplicate-consume",["CONSUMED",true,"ALREADY_CONSUMED",false,1,"UNKNOWN","UNRESOLVED"],()=>{let s=freshFence(),a=consume(s),b=send(s,a,true),c=consume(s),d=send(s,c,true);return [a,b,c,d,s.sent,s.attempt,s.claim]});
 test("S19-revoke-between-consume-egress",[false,0,"UNRESOLVED"],()=>{let s=freshFence(),a=consume(s);s.currentAccess=false;return [send(s,a,true),s.sent,s.claim]});
 test("S20-lost-response-never-resends",["ALREADY_CONSUMED",false,0,"UNKNOWN"],()=>{let s=freshFence();consume(s);let a=consume(s);return [a,send(s,a,true),s.sent,s.attempt]});
 function saveState(){return {generation:0,draft:"",latest:"L",applied:"A",receipts:{}}}
 function save(s,key,digest,base,value){let r=s.receipts[key];if(r)return r.digest===digest?{kind:"REPLAY",receipt:r,current:s.draft}:{kind:"CONFLICT"};if(base!==s.generation)return {kind:"STALE"};s.generation++;s.draft=value;r={digest,generation:s.generation,value};s.receipts[key]=r;return {kind:"COMMIT",receipt:r}}
 test("S21-old-receipt-current-draft-distinct",["REPLAY","20","22",2,"L","A"],()=>{let s=saveState();save(s,"k1","d1",0,"20");save(s,"k2","d2",1,"22");let x=save(s,"k1","d1",0,"20");return [x.kind,x.receipt.value,x.current,s.generation,s.latest,s.applied]});
 test("S22-stale-and-key-conflict-no-mutation",["STALE","CONFLICT",1,"20"],()=>{let s=saveState();save(s,"k1","d1",0,"20");let a=save(s,"k2","d2",0,"22"),b=save(s,"k1","other",1,"99");return [a.kind,b.kind,s.generation,s.draft]});
 function admission(s){if(s.retired||s.reservedRetirement||!s.rights||s.accepted)return false;s.accepted={frozen:s.latest};return true}
 function retire(s,expectedAccepted){if(!!s.accepted!==expectedAccepted)return "STALE_IMPACT";s.retired=true;return "RETIRED"}
 test("S23-retire-before-admit",["RETIRED",false],()=>{let s={retired:false,rights:true,latest:"20",accepted:null};return [retire(s,false),admission(s)]});
 test("S24-admit-before-retire",[true,"STALE_IMPACT","RETIRED","20"],()=>{let s={retired:false,rights:true,latest:"20",accepted:null};let a=admission(s);s.latest="22";let b=retire(s,false),c=retire(s,true);return [a,b,c,s.accepted.frozen]});
 function judge(effects){const req=effects.filter(x=>x.required);if(!req.length)return "UNKNOWN";if(req.every(x=>x.verdict==="CONFIRMED"&&x.proof))return "CONFIRMED";if(req.some(x=>x.verdict==="FAILED"&&x.attempted&&x.proof))return "FAILED";if(effects.every(x=>x.verdict==="NOT_REACHED"&&x.proof&&!x.attempted))return "NOT_REACHED";return "UNKNOWN"}
 const effectA={required:true,verdict:"CONFIRMED",attempted:true,proof:true,claim:"RELEASED"},effectB={required:true,verdict:"UNKNOWN",attempted:false,proof:false,claim:"UNRESOLVED"};
 test("S25-partial-effect-not-whole-success",["UNKNOWN","CONFIRMED","UNRESOLVED"],()=>{let es=[effectA,effectB];return [judge(es),es[0].verdict,es[1].claim]});
 test("S26-failed-required-with-other-unknown",["FAILED","UNRESOLVED"],()=>{let es=[{required:true,verdict:"FAILED",attempted:true,proof:true,claim:"RELEASED"},effectB];return [judge(es),es[1].claim]});
 test("S27-no-absence-from-timeout","UNKNOWN",()=>judge([{required:true,verdict:"NOT_REACHED",attempted:false,proof:false}]));
 function patch(s,x){if(s.retired||s.binding!==x.binding||!x.qualified||!x.orderComparable||x.order<=s.order)return false;s.value=x.value;s.order=x.order;return true}
 test("S28-older-different-binding-observation",[false,false,"240000",3],()=>{let s={retired:false,binding:"B",order:3,value:"240000"};let x={binding:"B",order:2,qualified:true,orderComparable:true,value:"200000"};return [patch(s,x),patch(s,{...x,binding:"old",order:4}),s.value,s.order]});
 test("S29-retired-historical-only",[false,"240000"],()=>{let s={retired:true,binding:"B",order:3,value:"240000"};return [patch(s,{binding:"B",order:4,qualified:true,orderComparable:true,value:"250000"}),s.value]});
 test("S30-newer-exact-independent-observation",[true,"250000",4],()=>{let s={retired:false,binding:"B",order:3,value:"240000"};return [patch(s,{binding:"B",order:4,qualified:true,orderComparable:true,value:"250000"}),s.value,s.order]});
 ck("CO12",cases.every(x=>x.verdict==="pass"),"synthetic reference guard and state-model scenarios");
 ck("CO13",unhandled.size===0,"limited checker encountered no unsupported keyword on tested paths; format annotation only");
 return {checks,counterexamples:results,regression,scenarios:cases,unsupported:[...unhandled]};
}
const out=verify(model,src.schema,next,src.exchange,src.contract,src.trace,src.dictionary,src.lineage,src.fixtures,fixtures);
console.log(JSON.stringify(out,null,2));process.exitCode=out.checks.some(x=>x.verdict==="fail")?1:0;
