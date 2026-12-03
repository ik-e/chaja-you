// Reproduce source checks and candidate branch oracle; no product/SQL execution.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');
const read=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),'utf8'));
const n=read('structure-necessity-review-v01.json'),h=read('missing-handoffs-v01.json'),v=read('structure-handoff-validation-v01.json'),f=read('structure-handoff-fixtures-v01.json');
const s=Object.fromEntries(Object.entries(v.sources).map(([k,x])=>{assert.equal(cp.execFileSync('git',['rev-parse',x.ref+':'+x.path],{encoding:'utf8'}).trim(),x.blob);const raw=cp.execFileSync('git',['show',x.ref+':'+x.path],{encoding:'utf8',maxBuffer:64*1024*1024});return [k,k==='sql'?raw:JSON.parse(raw)];}));
function audit(s,missingRead,tableWitness,handoffs){
 const {dictionary:d,contract:c,physical:v,lineage:l,inventory:m,internal:i,actions:a,exchange:e,sql}=s;
 const defs=e.$defs,match=(arr,k)=>arr.some(x=>x===k||x.startsWith(k+"/")),byId=new Map(l.fields.map(f=>[f.id,f])),groups=new Map(l.field_groups.map(g=>[g.id,g])),actions=new Set(a.rows.map(x=>x.id)),findings=new Set(a.findings.map(x=>x.id));
 const fields=d.tables.flatMap(t=>t.fields.map(f=>{
 const k=t.name+"."+f.name,lf=byId.get(k),g=groups.get(lf?.group);
 const read=v.branches.filter(q=>match([...q.reads,...q.conditional_reads],k)).map(q=>q.id),write=v.branches.filter(q=>match([...q.writes,...q.conditional_writes,...q.insert_defaults],k)).map(q=>q.id);
 const commonRead=match([...v.common.command.read,...v.common.history.read],k),commonWrite=match([...v.common.command.stages.flatMap(q=>q.writes),...v.common.history.insert_fields],k);
 const status=missingRead[k]?.class??(k==="external_accounts.access_restriction"?"MISSING_ACTIVE_SET_CLEAR_WRITER":k==="materials.cleanup"?"HELD_TRANSITION_CONDITIONAL":"CANDIDATE_USE_NOT_MINIMUM_PROVEN");
 return {field:k,group:lf?.group,meaning:f.meaning,type:f.type,requiredness:f.requiredness,change_rule:f.change_contract,source_ref:lf?.source_ref,candidate_producer:g?.producer,candidate_consumers:g?.consumers,branch_read_refs:read,branch_write_or_default_refs:write,common_read:commonRead,common_write_or_default:commonWrite,assessment:status,reason:missingRead[k]?.basis??(k==="external_accounts.access_restriction"?"Existing schema requires qualified set/clear; V02 only default insert. MB03.":k==="materials.cleanup"?"General cleanup H04 held, current null/default and held transition are not proof of active need.":"Existing source purpose and candidate read/write trace; verify actual required operand, authority, scope, alternative representation and measured workload."),next:missingRead[k]?.next??(k==="external_accounts.access_restriction"?"MB03 exact scope set/clear candidate, current qualified proof, owner/actual test.":"No removal or new field justified; owner exact access/minimum proof pending.")};
 }));
 const noRead=fields.filter(f=>!f.branch_read_refs.length&&!f.common_read).map(f=>f.field);
 const tableRows=d.tables.map(t=>({table:t.name,field_count:t.fields.length,role:t.role_and_meaning,necessity_witness:tableWitness[t.name][0],physical_choice:tableWitness[t.name][1],index_names:t.indexes.map(x=>x.name),workload_status:t.workload.measurement_status,assessment:"KEEP_LOGICAL_DISTINCTION_PHYSICAL_MINIMUM_NOT_PROVEN"}));
 const routeRows=c.routes.map(q=>({id:q.id,method:q.method,transaction:q.transaction,purpose:q.purpose,necessity_source:q.necessity,contract_status:q.status,assessment:q.id==="A35"?"OPTIONAL_STATELESS_USE_ONLY":q.status.includes("HOLD")?"CONDITIONAL_EXISTING_CONTRACT_NO_ACTIVATION":q.id==="W03"?"ONE_DISCRIMINATED_AUTH_CONTRACT_STATUS_READ_ONLY":q.method==="GET"?"KEEP_DISTINCT_PROJECTION_REUSE_QUERY":"KEEP_EXISTING_SEMANTIC_COMMAND_REUSE_WRITER",note:"No new route or mandatory call; existing wire unchanged. Exact shared contract change only via owner ACK."}));
 const componentRows=c.components.map(q=>({id:q.id,name:q.name,authority:q.authority,placement:q.placement,assessment:"KEEP_LOGICAL_RESPONSIBILITY_NO_REQUIRED_SERVICE_OR_CLASS_SPLIT"}));
 const ports=c.ports.map(q=>({id:q.id,input:q.input,output:q.output,assessment:"KEEP_LOGICAL_IO_NOT_MANDATORY_NETWORK_BOUNDARY"}));
 const units=i.units.map(q=>({id:q.id,purpose:q.purpose,provider:q.provider,interfaces:q.interfaces,assessment:"COMPOSE_INSIDE_EXISTING_OWNER_NO_NEW_API_SERVICE_STORE"}));
 const transforms=i.transformations.map(q=>({id:q.id,parent:q.parent,name:q.name,owner:q.owner,assessment:"LOGICAL_TRANSFORM_NOT_MANDATED_IMPLEMENTATION_SPLIT"}));
 const interfaces=m.inventory.interfaces.map(q=>({id:q.id,title:q.title,provider:q.provider,consumers:q.consumers,assessment:"EXISTING_IF_DIRECT_ACK_SEPARATE"}));
 const tx=c.transactions.map(q=>({id:q.id,name:q.name,tables:q.tables,assessment:"EXISTING_ATOMIC_AUTHORITY_NOT_UNION_OF_TABLE_WRITES"}));
 const semanticGroups=l.payload_semantic_groups.map(q=>({id:q.id,path:q.path,definitions:q.definitions,flow:q.flow,guard:q.guard,assessment:"PRESERVE_MEANING_REUSE_CANONICAL_REPRESENTATION_NESTED_MINIMUM_PENDING"}));
 const checks=[
 ["349 reviewed action rows",a.rows.length===349],
 ["9 tables/97 fields",tableRows.length===9&&fields.length===97],
 ["97 unique fields with lineage and group",new Set(fields.map(f=>f.field)).size===97&&fields.every(f=>!!f.group&&!!f.candidate_producer&&!!f.source_ref)],
 ["dictionary fields equal lineage field IDs",l.fields.length===97&&l.fields.every(f=>fields.some(x=>x.field===f.id))],
 ["each column has candidate write/default (not necessarily active writer)",fields.every(f=>f.branch_write_or_default_refs.length||f.common_write_or_default)],
 ["11 missing explicit read operands",noRead.length===11&&JSON.stringify(noRead.slice().sort())===JSON.stringify(Object.keys(missingRead).sort())],
 ["MaterialView required media_type/size_bytes",["media_type","size_bytes"].every(x=>defs.MaterialView.required.includes(x))],
 ["context generation uniqueness",sql.includes("UNIQUE (owner_id, environment, platform_id, context_key, generation)")],
 ["account restriction only V02 default, no explicit update",v.branches.filter(q=>match([...q.writes,...q.conditional_writes],"external_accounts.access_restriction")).length===0&&v.branches.some(q=>match(q.insert_defaults,"external_accounts.access_restriction"))],
 ["account restriction qualified clear rule",defs.Store_access_restriction.description.includes("Clear only independent current proof")],
 ["work updated_at not wire current/list",!defs.WorkView.properties.updated_at&&!defs.WorkListItem.properties.updated_at&&defs.WorkListItem.required.includes("created_at")],
 ["account/material/external timestamp not wire",!defs.AccountView.properties.created_at&&!defs.MaterialView.properties.created_at&&!defs.ExternalAccountView.properties.updated_at],
 ["retention policy fields exist",["retention_class","retention_policy_ref","retention_until"].every(x=>d.tables.find(t=>t.name==="history").fields.some(f=>f.name===x))],
 ["40 routes, 11 components, 5 ports, 8 IF, 13 units, 14 transforms, 7 TX",routeRows.length===40&&componentRows.length===11&&ports.length===5&&interfaces.length===8&&units.length===13&&transforms.length===14&&tx.length===7],
 ["17 JSON roots/19 payload groups",l.storage_roots.length===17&&semanticGroups.length===19],
 ["all handoff action/finding refs exist",handoffs.every(h=>h.actions.every(x=>actions.has(x))&&h.finding_refs.every(x=>findings.has(x)))],
 ["official preview current token typed",defs.Store_facts_QUERY.properties.preview_prep_token&&defs.Store_facts_QUERY.description.includes("zero-mutation")],
 ["typed response delivery only",defs.Store_facts_RESPONSE.description.includes("delivery event only")],
 ["child retirement independently conditional",c.deletion_access_cleanup_boundary.bindings.lesson.includes("상위")===false?c.deletion_access_cleanup_boundary.bindings.lesson.includes("일률 제거하지 않는다"):c.deletion_access_cleanup_boundary.bindings.lesson.includes("일률 제거하지 않는다")],
 ["history exact typed cleanup proof",defs.Store_facts_CLEANUP.allOf.some(x=>x.if?.properties?.verdict?.const==="DISPOSED"&&x.then.required.includes("verification_ref"))]
 ].map(([name,pass])=>({name,pass:!!pass}));
 return {fields,tableRows,routeRows,componentRows,ports,units,transforms,interfaces,tx,semanticGroups,noRead,checks};
}
function decide(x){
 if(x.kind==="link"){if(!x.exact||!x.proof)return "NO_LINK";if(!x.activeLesson||!x.approved||!x.currentSafe||!x.priorSafe)return "HISTORICAL_ONLY";return x.shared?"SHARED_ONLY":"EXCLUSIVE_ONLY";}
 if(x.kind==="preview"){if(!x.explicit||!x.zeroMutation||!x.exact||x.protected&&!x.permission)return "NO_READ";if(!x.tokenCurrent)return "HISTORY_ONLY";return "CANDIDATE_ONLY";}
 if(x.kind==="fence"){if(x.clear)return x.accountWide&&x.restored&&x.exact?"CLEAR_RESTRICTION_ONLY":"KEEP_BLOCK";if(!x.exact)return "BLOCK_POSSIBLE_SCOPE";if(x.accountWide&&x.qualified)return "ACCOUNT_RESTRICTION";if(x.generationLoss)return "GENERATION_FENCE";if(x.goalPermissionLoss&&x.qualified)return "PAIR_PERMISSION_FENCE";return "EXACT_RUNTIME_STOP";}
 if(x.kind==="record"){if(!x.exact||!x.qualified)return "NO_ATTACH";if(x.sameOccurrence)return "REUSE_OCCURRENCE";return x.delivery?"DELIVERY_ONLY":"QUALIFIED_FACT_ONLY";}
 if(x.kind==="child"){if(!x.parentAccepted||!x.exact||!x.necessary)return "PRESERVE";if(x.protected||!x.approved)return "HOLD";if(x.slot==="DRAFT"&&x.deltaProven)return "EXACT_DRAFT_REMOVE";if(x.slot==="RELATION"&&x.deltaProven)return "EXACT_RELATION_END";return "OWNER_PROOF";}
 if(x.kind==="refs"){if(!x.complete||x.protected)return "NOT_SAFE";return x.allowedCleanup&&x.exactProof?"QUALIFIED_CLEANUP_ONLY":"NO_PURGE";}
 throw Error("unknown kind");
}
const a=audit(s,n.missing_read_assessments,n.table_witness,h.handoffs);assert.deepEqual(a.checks,v.checks);assert(a.checks.every(x=>x.pass));assert.deepEqual(a.fields,n.fields);assert.deepEqual(a.tableRows,n.tables);assert.deepEqual(a.routeRows,n.routes);const actual=f.map(x=>({id:x.id,expected:x.expected,actual:decide(x.input),pass:decide(x.input)===x.expected}));assert.deepEqual(actual,v.fixtures);assert(actual.every(x=>x.pass));console.log(JSON.stringify({status:v.status,counts:v.counts}));
