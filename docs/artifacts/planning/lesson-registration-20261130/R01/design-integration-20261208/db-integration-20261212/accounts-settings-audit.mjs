// Source checks and synthetic account settings contract probes; not actual auth or storage.
import fs from 'node:fs';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8'));
function audit(design,schema,prior,v05,v09,v13,v16,sql){
 const cases=[],canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const test=(id,actual,expected,kind="SYNTHETIC")=>cases.push({id,kind,actual,expected,pass:eq(actual,expected)});
 const src=(id,a,e)=>test(id,a,e,"SOURCE");
 const d=schema.$defs.StoredSettings,op=v09.schema_registry.$defs,rows=v16.binding.service_inventory.rows,api=v16.binding.api_inventory.rows;
 const row=(a,t)=>rows.find(x=>x.action===a&&x.type===t),decision=id=>prior.r01_agreements.decisions.find(x=>x.id===id),rule=id=>v05.operations.find(x=>x.id===id);
 const defaults={auth_storage:"SERVER",auth_discard_at:null,auth_storage_ref:null};
 src("4 tables 33 columns",[design.physical.table_count,design.physical.column_count],[4,33]);
 src("account fields exact",design.physical.tables.accounts.map(x=>x[0]),["id","version","google_sub","settings","created_at","updated_at","retired_at"]);
 src("stored settings exact keys",d.oneOf.every(x=>eq(x.required.slice().sort(),["auth_discard_at","auth_storage","auth_storage_ref"])&&x.additionalProperties===false),true);
 src("default from accepted DBR09",decision("DBR-09").creation.default_settings,defaults);
 src("SQL default matches",sql.includes(JSON.stringify(defaults)),true);
 src("full google_sub unique retained",sql.includes('google_sub text COLLATE "C" NOT NULL UNIQUE'),true);
 src("DBR10 supersedes forced new ID",decision("DBR-10").decision.includes("기존 account_id"),true);
 src("SSO direct no own long sessions",decision("DBR-08").decision.includes("자체 장기 세션 저장소/테이블"),true);
 src("restore explicit no old auth",decision("DBR-10").constraints.some(s=>s.includes("삭제 전 인증/승인/대기 업무를 자동 재활성화하지 않는다")),true);
 src("restoration current collection cleared",rule("RESTORE_ACCOUNT@1.START").actions.semantic_rules.post.includes("auth_storage_ref=null"),true);
 src("deletion current collection cleared",rule("DELETE_ACCOUNT@1.START").actions.semantic_rules.post.includes("auth_storage_ref=null"),true);
 src("no implicit external deletion",rule("DELETE_ACCOUNT@1.START").actions.semantic_rules.post.includes("외부 등록물 삭제 없음"),true);
 src("settings old two-value request",rule("UPDATE_SETTINGS@1.START").actions.semantic_rules.request.includes("두 값 전체 교체"),true);
 src("historical V09 allows partial patch",op.ADMISSION_UPDATE_SETTINGS.minProperties,1);
 src("Q06 V16 API remains open",api.find(x=>x.action==="UPDATE_SETTINGS").recording_binding_status,"UPSTREAM_INPUT_OR_BINDING_OPEN");
 src("Q40 V16 API remains open",api.find(x=>x.action==="RESTORE_ACCOUNT").recording_binding_status,"UPSTREAM_INPUT_OR_BINDING_OPEN");
 src("local V05 success requires null collection",rule("PRESERVE_AUTH@1.END").data_schema.oneOf[0].properties.data.allOf[0].then.properties.collection_ref.type,"null");
 src("V09 preserve success requires nonempty string",op.END_PRESERVE_AUTH.oneOf[0].properties.result.properties.collection_ref.type,"string");
 src("V09 known STORED requires collection ref and evidence",op.END_PRESERVE_AUTH.allOf[0].then.properties.result.required.slice().sort(),["collection_ref","observation_ref"]);
 src("V13 notes LOCAL nullable",v13.entries.find(x=>x.action==="PRESERVE_AUTH").end_result_when_needed.collection_ref.includes("LOCAL nullable"),true);
 src("V16 did not replace preserve schema",Object.hasOwn(v16.replace_schema_defs,"END_PRESERVE_AUTH"),false);
 src("current identity scope includes platform, environment, actual external account",op.ExternalIdentity.required.slice().sort(),["environment","external_account_id","platform_id"]);
 src("retention scope has identity/purpose/expiry/location",op.RetentionScope.required.slice().sort(),["identity","location","purpose","valid_until"]);
 src("retention decision and identity provenance",row("PRESERVE_AUTH","TASK").record_refs.roles.map(x=>x.role).sort(),["identity","retention_decision"]);
 src("cleanup exact resource incarnation",row("DISPOSE_AUTH","TASK").data_fields,["resource_ref"]);
 src("termination SUCCESS omits redundant flag",v16.replace_success_metadata.TERMINATE_AUTHORITY.success_removed,["access_blocked"]);
 src("deletion SUCCESS omits redundant flag",v16.replace_success_metadata.DELETE_ACCOUNT.success_removed,["access_blocked"]);
 src("settings failure retains independent access effect",Object.hasOwn(op.END_UPDATE_SETTINGS.oneOf[1].properties.result.properties,"access_effects"),true);
 src("V16 sensitive projection excludes tokens",v16.retained_exceptions.find(x=>x.id==="E02").omit.includes("cookies"),true);
 src("SQL timestamp regex used",sql.includes("[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}"),true);
 // Targeted shape evaluation for the actual StoredSettings branches, not a general JSON Schema engine.
 function shape(x){if(!x||typeof x!=="object"||Array.isArray(x))return false;const keys=Object.keys(x).sort();if(!eq(keys,["auth_discard_at","auth_storage","auth_storage_ref"]))return false;return d.oneOf.filter(b=>Object.entries(b.properties).every(([k,s])=>{const z=x[k];if(Object.hasOwn(s,"const"))return z===s.const;if(s.type==="null")return z===null;if(s.type==="string")return typeof z==="string";if(s.oneOf)return s.oneOf.some(t=>t.type==="null"?z===null:typeof z==="string"&&z.length>=t.minLength&&z.length<=t.maxLength);return false;})).length===1;}
 const date="2027-01-04T12:00:00+09:00",later="2027-01-10T12:00:00+09:00",ref="private-collection-fixture";
 const local={...defaults,auth_storage:"LOCAL"},period={...defaults,auth_discard_at:date},saved={...period,auth_storage_ref:ref};
 test("default shape",shape(defaults),true);test("local shape",shape(local),true);test("period configured without stored ref",shape(period),true);test("period with ref",shape(saved),true);
 test("local with server deadline rejected",shape({...local,auth_discard_at:date}),false);
 test("local with server ref rejected",shape({...local,auth_storage_ref:ref}),false);
 test("temporary server with persistent ref rejected",shape({...defaults,auth_storage_ref:ref}),false);
 test("old connections map rejected",shape({...defaults,connections:{}}),false);
 test("secret additional field rejected",shape({...saved,cookie:"synthetic"}),false);
 test("blank ref rejected",shape({...saved,auth_storage_ref:""}),false);
 test("overlong ref rejected",shape({...saved,auth_storage_ref:"x".repeat(257)}),false);
 test("missing setting key rejected",shape({auth_storage:"SERVER"}),false);
 test("numeric expiry rejected",shape({...period,auth_discard_at:123}),false);
 // Extract the existing SQL expression's regex and prove its limitations.
 const match=sql.match(/\(v->>'auth_discard_at'\) ~ '([^']+)'/);
 const pattern=new RegExp(match[1]);
 test("SQL regex accepts impossible calendar date",pattern.test("2027-02-30T12:00:00Z"),true);
 test("SQL regex accepts impossible time and offset",pattern.test("2027-01-04T25:99:00+99:99"),true);
 test("SQL regex rejects no timezone",pattern.test("2027-01-04T12:00:00"),false);
 // Conservative sample validation of ordinary offset-aware timestamps. Actual engine format/precision policy open.
 function instant(t){if(typeof t!=="string")return null;const m=t.match(/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(Z|[+-](\d{2}):(\d{2}))$/);if(!m)return null;const [y,mo,da,hh,mi,se]=m.slice(1,7).map(Number);const days=[31,((y%4===0&&y%100!==0)||y%400===0)?29:28,31,30,31,30,31,31,30,31,30,31];if(mo<1||mo>12||da<1||da>days[mo-1]||hh>23||mi>59||se>59||Number(m[8]??0)>23||Number(m[9]??0)>59)return null;const x=Date.parse(t);return Number.isFinite(x)?x:null;}
 test("invalid calendar rejected",instant("2027-02-30T12:00:00Z"),null);
 test("invalid time rejected",instant("2027-01-04T25:99:00+99:99"),null);
 test("leap day valid",instant("2028-02-29T12:00:00Z")!==null,true);
 test("same instant different timezone",instant(date),instant("2027-01-04T03:00:00Z"));
 test("shape without format assertion accepts malformed time",shape({...period,auth_discard_at:"not-a-date"}),true);
 const now=instant("2026-12-12T12:00:00Z");
 function safeRef(x){return x===ref||x==="new-private-collection-fixture";}
 function semantic(s){return shape(s)&&(s.auth_discard_at===null||instant(s.auth_discard_at)!==null)&&(s.auth_storage_ref===null||safeRef(s.auth_storage_ref));}
 test("settings valid historical deadline remains representable",semantic({...saved,auth_discard_at:"2026-12-01T12:00:00Z"}),true);
 test("secret or bearer-looking value passes shape but rejected by trusted lookup",[shape({...saved,auth_storage_ref:"https://example.invalid/?token=synthetic"}),semantic({...saved,auth_storage_ref:"https://example.invalid/?token=synthetic"})],[true,false]);
 // Trusted resolved account/resource/authorization view; not persistent column definitions.
 function usable(s,a){if(!semantic(s)||a.retired||!a.currentActivation||!a.owner||!a.identity||!a.permission||!a.runtimeSafe||!a.validAccess||a.revoked||!a.validProvider)return false;if(a.location!==s.auth_storage)return false;if(a.mode==="TEMP")return a.actualJob&&a.deadline!==null&&a.now<a.deadline;if(!a.validRetention||!a.resourceExact||a.retentionUntil===null||a.now>=a.retentionUntil)return false;if(a.location==="LOCAL")return a.localVerified===true;if(s.auth_discard_at===null||s.auth_storage_ref===null||a.collection!==s.auth_storage_ref)return false;return a.now<instant(s.auth_discard_at);}
 const auth={retired:false,currentActivation:true,owner:true,identity:true,permission:true,runtimeSafe:true,validAccess:true,revoked:false,validProvider:true,location:"SERVER",mode:"RETAINED",validRetention:true,resourceExact:true,retentionUntil:instant(date),now,collection:ref};
 test("qualified retained server resource",usable(saved,auth),true);
 for(const [name,patch] of [["retired account",{retired:true}],["old lifecycle",{currentActivation:false}],["wrong owner",{owner:false}],["wrong external identity",{identity:false}],["no access decision",{validAccess:false}],["no retention grant",{validRetention:false}],["retention expired",{retentionUntil:now}],["expired provider authentication",{validProvider:false}],["revoked resource",{revoked:true}],["wrong collection",{collection:"other"}],["unsafe runtime",{runtimeSafe:false}],["wrong storage location",{location:"LOCAL"}]])test(name,usable(saved,{...auth,...patch}),false);
 test("at configured deadline blocked",usable(saved,{...auth,now:instant(date),retentionUntil:instant(later)}),false);
 test("extending settings cannot extend old grant",usable({...saved,auth_discard_at:later},{...auth,now:instant(date)}),false);
 test("configured period alone no authentication",usable(period,auth),false);
 test("temp server setting cannot restore retained source",usable(defaults,auth),false);
 const temp={...auth,mode:"TEMP",actualJob:true,deadline:now+1000,validRetention:false,collection:null};
 test("temporary actual task authorized",usable(defaults,temp),true);
 test("temporary after job ends",usable(defaults,{...temp,actualJob:false}),false);
 test("temporary at runtime expiry",usable(defaults,{...temp,now:temp.deadline}),false);
 test("local auth requires actual local proof",usable(local,{...auth,location:"LOCAL",localVerified:false}),false);
 test("local actual retained auth with separate permission",usable(local,{...auth,location:"LOCAL",localVerified:true,collection:null}),true);
 // Settings change: independent safety block and committed account state, not assumed physical disposal.
 function transition(s,n,c){if(!semantic(s)||!semantic(n)||!c.owner||!c.currentActivation||c.retired)return {status:"REJECT"};if(!c.impactKnown)return {status:"UNKNOWN"};const different=s.auth_storage!==n.auth_storage||(s.auth_discard_at===null)!==(n.auth_discard_at===null)||(s.auth_discard_at!==null&&n.auth_discard_at!==null&&instant(s.auth_discard_at)!==instant(n.auth_discard_at));if(!different)return c.requiredBlock&&!c.blocked?{status:"UNKNOWN"}:{status:"NO_CHANGE"};if(c.requiredBlock&&!c.blocked)return {status:"BLOCK_UNCONFIRMED"};if(c.commit==="UNKNOWN")return {status:"RECONCILE"};if(c.commit==="FAILED")return {status:"ROLLBACK",blocked:c.requiredBlock&&c.blocked};const cleared=n.auth_storage==="LOCAL"||n.auth_discard_at===null||s.auth_storage!==n.auth_storage;return {status:"APPLIED",ref:cleared?null:s.auth_storage_ref,oldCleanupProtected:!cleared||s.auth_storage_ref===null?false:c.cleanupProtected};}
 const ctx={owner:true,currentActivation:true,retired:false,impactKnown:true,requiredBlock:true,blocked:true,commit:"OK",cleanupProtected:true};
 test("same settings no new cleanup",transition(saved,saved,ctx),{status:"NO_CHANGE"});
 test("equivalent time no semantic change",transition(saved,{...saved,auth_discard_at:"2027-01-04T03:00:00Z"},ctx),{status:"NO_CHANGE"});
 test("server to local clears ref and protects old cleanup",transition(saved,local,ctx),{status:"APPLIED",ref:null,oldCleanupProtected:true});
 test("period to temporary clears ref",transition(saved,defaults,ctx),{status:"APPLIED",ref:null,oldCleanupProtected:true});
 test("local to server not auto transfer",transition(local,period,ctx),{status:"APPLIED",ref:null,oldCleanupProtected:false});
 test("unsafe block prevents settings success",transition(saved,local,{...ctx,blocked:false}),{status:"BLOCK_UNCONFIRMED"});
 test("unknown impact prevents change",transition(saved,local,{...ctx,impactKnown:false}),{status:"UNKNOWN"});
 test("known rollback preserves independent block result",transition(saved,local,{...ctx,commit:"FAILED"}),{status:"ROLLBACK",blocked:true});
 test("commit unknown reconcile",transition(saved,local,{...ctx,commit:"UNKNOWN"}),{status:"RECONCILE"});
 // Existing historical policy and current record shape conflict for LOCAL without collection reference.
 const preserveShape=op.END_PRESERVE_AUTH.oneOf[0].properties.result;
 function currentPreserveAccept(x){return preserveShape.required.every(k=>Object.hasOwn(x,k))&&typeof x.collection_ref==="string"&&x.collection_ref.length>0&&typeof x.observation_ref==="string"&&x.observation_ref.length>0&&(!Object.hasOwn(x,"storage_state")||x.storage_state==="STORED");}
 test("V09 local successful null ref not representable",currentPreserveAccept({collection_ref:null,observation_ref:"local-proof"}),false);
 test("V09 local successful omitted ref not representable",currentPreserveAccept({observation_ref:"local-proof"}),false);
 test("V09 server ref success representable",currentPreserveAccept({collection_ref:ref,observation_ref:"server-proof"}),true);
 test("V09 success cannot claim unknown storage",currentPreserveAccept({storage_state:"UNKNOWN",collection_ref:ref,observation_ref:"server-proof"}),false);
 function cleanup(s){if(!s.exact||!s.blocked||!s.fenced||s.activeResource)return "BLOCK";if(s.observed!=="DISPOSED"&&s.observed!=="ALREADY_ABSENT")return "UNKNOWN";return s.currentCollection===s.oldCollection&&!s.otherLiveEntries&&s.currentIncarnation===s.oldIncarnation?"CLEAR_EXACT_REF":"KEEP_CURRENT_REF";}
 const cl={exact:true,blocked:true,fenced:true,activeResource:false,observed:"DISPOSED",currentCollection:ref,oldCollection:ref,otherLiveEntries:false,currentIncarnation:"A",oldIncarnation:"A"};
 test("old exact collection final entry removed",cleanup(cl),"CLEAR_EXACT_REF");
 test("same collection with other active entry",cleanup({...cl,otherLiveEntries:true}),"KEEP_CURRENT_REF");
 test("new incarnation same locator protects new collection",cleanup({...cl,currentIncarnation:"B"}),"KEEP_CURRENT_REF");
 test("new locator after restore protected",cleanup({...cl,currentCollection:"new-private-collection-fixture"}),"KEEP_CURRENT_REF");
 test("unknown disposal not confirmed",cleanup({...cl,observed:"UNKNOWN"}),"UNKNOWN");
 test("active runtime cannot dispose",cleanup({...cl,activeResource:true}),"BLOCK");
 test("no fence prevents cleanup",cleanup({...cl,fenced:false}),"BLOCK");
 // Account lifecycle selection, no actual Google token verification in the model.
 function accountAction(a){if(!a.verifiedSubject)return "DENY";if(!a.exists)return a.explicitJoin&&a.termsApproved?"CREATE":"JOIN_REQUIRED";if(!a.retired)return "LOGIN_EXISTING";if(!a.explicitRestore)return "RESTORE_REQUIRED";if(!a.freshProof||!a.restoreSafe||!a.oldAuthorityIsolated)return "HOLD";return "RESTORE_SAME_ID_NEW_ACTIVATION";}
 const ac={verifiedSubject:true,exists:true,retired:true,explicitRestore:true,freshProof:true,restoreSafe:true,oldAuthorityIsolated:true};
 test("retired existing no ordinary login restoration",accountAction({...ac,explicitRestore:false}),"RESTORE_REQUIRED");
 test("restore same ID with new lifecycle",accountAction(ac),"RESTORE_SAME_ID_NEW_ACTIVATION");
 test("old token not fresh proof",accountAction({...ac,freshProof:false}),"HOLD");
 test("old authority not isolated",accountAction({...ac,oldAuthorityIsolated:false}),"HOLD");
 test("restore eligibility uncertain",accountAction({...ac,restoreSafe:false}),"HOLD");
 test("already active existing login no new account",accountAction({...ac,retired:false}),"LOGIN_EXISTING");
 test("no account, new explicit join",accountAction({...ac,exists:false,explicitJoin:true,termsApproved:true}),"CREATE");
 test("no account cannot pretend restore",accountAction({...ac,exists:false}),"JOIN_REQUIRED");
 test("unverified subject denied",accountAction({...ac,verifiedSubject:false}),"DENY");
 return {counts:{total:cases.length,passed:cases.filter(x=>x.pass).length,failed:cases.filter(x=>!x.pass).length,source:cases.filter(x=>x.kind==="SOURCE").length,synthetic:cases.filter(x=>x.kind==="SYNTHETIC").length},cases};
}
const r=audit(read('./design.json'),read('./lesson-content-v02/json-values.schema.json'),read('../db-independent-refinement-20261211.json'),read('../db-operations-review-v05.json'),read('../operations-review-v09.json'),read('../operations-task-end-projection-v13.json'),read('../operations-recording-contract-v16.json'),fs.readFileSync(new URL('./schema.sql',import.meta.url),'utf8'));
console.log(JSON.stringify(r,null,2));
if(r.counts.failed)process.exitCode=1;
