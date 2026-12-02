/* Focused regression probe; not a full JSON Schema implementation or PostgreSQL/HTTP test. */
const fs=require('node:fs');
const path=require('node:path');
function check(defs,ddl,c){
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function valid(s,v){
 if(s===true)return true;if(s===false)return false;
 if(s.$ref&&!valid(defs[s.$ref.split("/").pop()],v))return false;
 if(Object.hasOwn(s,"const")&&!equal(s.const,v))return false;
 if(s.enum&&!s.enum.some(x=>equal(x,v)))return false;
 const type=v===null?"null":Array.isArray(v)?"array":typeof v;
 if(s.type&&!(Array.isArray(s.type)?s.type:[s.type]).some(t=>t===type||t==="integer"&&Number.isInteger(v)))return false;
 if(s.allOf&&!s.allOf.every(x=>valid(x,v)))return false;
 if(s.anyOf&&!s.anyOf.some(x=>valid(x,v)))return false;
 if(s.oneOf&&s.oneOf.filter(x=>valid(x,v)).length!==1)return false;
 if(s.not&&valid(s.not,v))return false;
 if(s.if){const b=valid(s.if,v)?s.then:s.else;if(b&&!valid(b,v))return false;}
 if(typeof v==="string"){let n=Array.from(v).length;if(s.minLength!==undefined&&n<s.minLength||s.maxLength!==undefined&&n>s.maxLength||s.pattern&&!new RegExp(s.pattern).test(v))return false;}
 if(typeof v==="number"&&(s.minimum!==undefined&&v<s.minimum||s.maximum!==undefined&&v>s.maximum))return false;
 if(Array.isArray(v)){if(s.minItems!==undefined&&v.length<s.minItems||s.maxItems!==undefined&&v.length>s.maxItems||s.uniqueItems&&new Set(v.map(x=>JSON.stringify(x))).size!==v.length||s.items&&!v.every(x=>valid(s.items,x)))return false;}
 if(type==="object"){if(s.required&&!s.required.every(x=>Object.hasOwn(v,x)))return false;for(const [k,x] of Object.entries(v)){if(s.propertyNames&&!valid(s.propertyNames,k))return false;if(s.properties&&Object.hasOwn(s.properties,k)){if(!valid(s.properties[k],x))return false;}else if(s.additionalProperties===false||typeof s.additionalProperties==="object"&&!valid(s.additionalProperties,x))return false;}}
 return true;}
 const lesson="00000000-0000-4000-8000-000000000001",edit="00000000-0000-4000-8000-000000000002",content={schema_version:"v2",common:{"lesson.title":{presence:"VALUE",value:"Synthetic lesson"}},overrides:{}};
 const draft={lesson_id:lesson,base_revision:0,draft_generation:1,edit_id:edit,save_token:"token-1",content,current_latest_revision:0},legacy={...draft,save_token:null},closed={lesson_id:lesson,base_revision:0,draft_generation:2,edit_id:null,save_token:null,current_latest_revision:0},save={base_revision:0,draft_generation:1,edit_id:edit,content,save_token:"real-2",mode:"UPDATE",trigger:"EXPLICIT"};
 const {save_token:omit,...missing}=save,{content:omit2,...legacyNoContent}=legacy;
 const results=[];function expect(label,actual,expected){results.push({label,pass:actual===expected});if(actual!==expected)throw Error(label+" expected "+expected+" got "+actual)}function test(label,key,obj,expected){expect(label,valid(defs[key],obj),expected)}
 test("A10 native open","DraftRead",draft,true);test("A10 legacy open","DraftRead",legacy,true);test("A10 closed","DraftRead",closed,true);test("A10 legacy content required","DraftRead",legacyNoContent,false);test("A10 legacy positive generation","DraftRead",{...legacy,draft_generation:0},false);test("A10 closed content forbidden","DraftRead",{...closed,content},false);test("A10 closed token forbidden","DraftRead",{...closed,save_token:"x"},false);
 test("A11 strict projection native","Draft",draft,true);test("A11 strict projection rejects legacy","Draft",legacy,false);test("A11 strict projection closed","Draft",closed,true);
 test("A11 valid token","DraftSave",save,true);test("A11 null token","DraftSave",{...save,save_token:null},false);test("A11 missing token","DraftSave",missing,false);test("A11 empty token","DraftSave",{...save,save_token:""},false);test("A11 max token","DraftSave",{...save,save_token:"x".repeat(64)},true);test("A11 too long","DraftSave",{...save,save_token:"x".repeat(65)},false);
 test("DELETED without physical purge","LessonRetirementStatus",{lesson_id:lesson,lifecycle:"DELETED"},true);test("DELETING reason required","LessonRetirementStatus",{lesson_id:lesson,lifecycle:"DELETING"},false);
 expect("A10 read contract",c.routes.find(x=>x.id==="A10").response.success_schema,"DraftRead");expect("A11 write contract",c.routes.find(x=>x.id==="A11").input,"DraftSave");expect("DDL closed-token check",ddl.includes("CHECK ((copies ? 'DRAFT') OR last_save_token IS NULL)"),true);expect("DDL strict iff retired",ddl.includes("CHECK ((last_save_token IS NOT NULL) = (copies ? 'DRAFT'))"),false);
 return results;
}
const load=n=>fs.readFileSync(path.join(__dirname,n),'utf8');
const result=check(JSON.parse(load('exchange-v03.json')).$defs,load('native-schema-v03.sql'),JSON.parse(load('contract-v03.json')));
console.log(JSON.stringify({total:result.length,passed:result.filter(x=>x.pass).length,results:result},null,2));
