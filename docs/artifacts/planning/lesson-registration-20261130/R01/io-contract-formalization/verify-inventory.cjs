// Run from repository root; read-only structural checks; does not run product code.
const fs = require("node:fs");
const path = require("node:path");
const model = JSON.parse(fs.readFileSync(path.join(__dirname,"io-model-v01.json"),"utf8"));
const docs = Object.fromEntries(Object.entries(model.sources).map(([k,s])=>[k,JSON.parse(fs.readFileSync(s.path,"utf8"))]));
function verify(model,docs) {
 const out=[]; const check=(id,ok,detail)=>out.push({id,verdict:ok?"pass":"fail",detail});
 const {contract:c,exchange:e,dictionary:d,trace:t,common:m,proposal:f}=docs;
 const exact=(a,b)=>a.length===b.length&&new Set(a).size===a.length&&new Set(b).size===b.length&&a.every(x=>b.includes(x));
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const pointer=(o,p)=>p.split("/").slice(1).reduce((v,k)=>v?.[k.replace(/~1/g,"/").replace(/~0/g,"~")],o);
 const schema=(s)=>s==null||s==="none"||String(s)==="204"||Object.hasOwn(e.$defs,s);
 check("V01",exact(model.inventory.routes.map(x=>x.id),c.routes.map(x=>x.id)),"exact route set");
 check("V02",model.inventory.routes.every(r=>{const s=c.routes.find(x=>x.id===r.id);return s&&["method","path","input","output","request","response","transaction","providers","consumers","stories"].every(k=>eq(r[k],s[k]))}),"route signature unchanged");
 check("V03",model.inventory.routes.every(r=>[r.input,r.output,r.request?.path,r.request?.query,r.request?.body,r.response?.success_schema,r.response?.error_schema].every(schema)),"route schema names resolve or explicit empty/204");
 check("V04",exact(model.inventory.ports.map(x=>x.id),c.ports.map(x=>x.id))&&model.inventory.ports.every(x=>{let s=c.component_integration.ports.find(y=>y.id===x.id);return s&&x.requester===s.requester&&x.provider===s.provider&&x.delegate===(s.delegated??null)}),"ports and existing authority");
 check("V05",exact(model.inventory.interfaces.map(x=>x.id),m.interfaces.map(x=>x.id))&&model.inventory.interfaces.every(x=>{let s=m.interfaces.find(y=>y.id===x.id);return s&&x.provider===s.provider&&x.consumers===s.consumers}),"IF identity and authority");
 check("V06",exact(model.inventory.components.map(x=>x.id),c.components.map(x=>x.id))&&model.inventory.components.every(x=>exact(x.route_refs,model.inventory.routes.filter(r=>r.providers?.includes(x.id)).map(r=>r.id))&&exact(x.provided_ports,model.inventory.ports.filter(p=>p.provider===x.id||p.delegate===x.id).map(p=>p.id))&&exact(x.requested_ports,model.inventory.ports.filter(p=>p.requester===x.id).map(p=>p.id))),"component inventory and route/port indexes");
 check("V07",exact(model.inventory.storage.map(x=>x.table),d.tables.map(x=>x.name))&&model.inventory.storage.every(x=>{const t=d.tables.find(y=>y.name===x.table);return t&&exact(x.fields,t.fields.map(y=>y.name))&&exact(x.transaction_refs,c.transactions.filter(t=>t.tables.includes(x.table)).map(t=>t.id))}),"all table/column and transaction membership");
 check("V08",exact(model.system.groups.flatMap(x=>x.routes),c.routes.map(x=>x.id))&&model.inventory.routes.every(r=>model.system.groups.find(g=>g.id===r.group)?.routes.includes(r.id)),"each route assigned exactly once to a boundary group");
 check("V09",exact(model.system.feature_index.map(x=>x.id),f.core_features.map(x=>x.id))&&model.system.feature_index.every(x=>x.group_refs.length>0&&exact(x.group_refs,model.system.groups.filter(g=>g.features.includes(x.id)).map(g=>g.id))),"all F01~29 allocated (not behavior proof)");
 check("V10",exact(model.system.excluded_extensions.map(x=>x.id),f.conditional_extensions.map(x=>x.id))&&model.system.excluded_extensions.every(x=>x.status==="P2_DISABLED_NOT_IN_CURRENT_CONTRACT"),"P2 excluded");
 check("V11",model.flows.every(x=>x.schema_fragments.every(schema)&&x.boundaries.every(id=>model.system.groups.some(g=>g.id===id))&&x.units.every(id=>model.inventory.routes.some(r=>r.id===id)||model.inventory.ports.some(p=>p.id===id))),"flow schema and boundary/unit references");
 check("V12",model.pilots.every(x=>model.method.contract_fields.every(k=>Object.hasOwn(x,k))&&x.input.existing_schema_fragments.every(schema)&&x.output.existing_schema_fragments.every(schema)&&x.fixtures.length>0),"pilot sections and existing schema references");
 check("V13",model.pilots.filter(x=>x.kind.startsWith("pure")).every(x=>x.state.writes.length===0&&x.effects.external==="none"),"pure pilot declares no durable/external writes");
 const unitIDs=[...model.inventory.routes,...model.inventory.ports,...model.inventory.transactions].map(x=>x.id);
 check("V14",model.composition_obligations.every(x=>unitIDs.includes(x.producer)&&unitIDs.includes(x.consumer)&&x.status!=="PASS"),"composition refs and no unearned proof");
 let refs=[];function scan(x){if(!x||typeof x!=="object")return;if(x.source&&typeof x.pointer==="string")refs.push(x);for(const v of Object.values(x))scan(v)}scan(model);
 check("V15",refs.length>0&&refs.every(r=>docs[r.source]&&pointer(docs[r.source],r.pointer)!==undefined),"JSON pointer refs resolve");
 check("V16",Object.values(model.sources).every(x=>x.blob===x.pin_blob),"observed pin/main blob match (recorded metadata)");
 check("V17",model.inventory.component_handoffs.length===c.component_integration.boundaries.length&&model.inventory.component_handoffs.every(x=>{let b=pointer(c,x.source_ref.pointer);return b&&eq(x.from,b.from)&&eq(x.to,b.to)}),"existing logical handoffs retained");
 check("V18",exact(model.inventory.transactions.map(x=>x.id),c.transactions.map(x=>x.id))&&model.inventory.transactions.every(x=>eq(x.tables,c.transactions.find(t=>t.id===x.id)?.tables)),"transaction index preserved");
 check("V19",model.system.feature_index.every(x=>exact(x.trace_links,t.contract_links.filter(z=>z.refs?.features?.includes(x.id)).map(z=>z.id))),"feature trace links reproduce source without claiming completeness");
 check("V20",model.inventory.interfaces.every(x=>exact(x.related_trace_links,t.contract_links.filter(z=>z.refs?.interfaces?.includes(x.id)).map(z=>z.id))),"IF trace links reproduce source");
 return out;
}
const checks=verify(model,docs);
console.log(JSON.stringify({scope:"structural only; source blobs must be separately checked",checks},null,2));
process.exitCode=checks.some(x=>x.verdict==="fail")?1:0;
