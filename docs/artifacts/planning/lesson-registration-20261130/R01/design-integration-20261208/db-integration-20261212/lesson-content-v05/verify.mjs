import fs from "node:fs";
function verify(schema,crosswalk,fields){
 const defs=schema.$defs,own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k),deref=s=>s?.$ref?deref(defs[s.$ref.split("/").pop()]):s,tests=[],clone=x=>JSON.parse(JSON.stringify(x));
 const can=x=>x===undefined?"undefined":x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(can).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+can(x[k])).join(",")+"}";
 const check=(name,actual,expected=true)=>tests.push({name,actual,expected,pass:can(actual)===can(expected)});
 function valid(x,s){s=deref(s);if(!s)return false;const o=x!==null&&typeof x==="object"&&!Array.isArray(x);
 if(s.type&&!(s.type==="object"?o:s.type==="array"?Array.isArray(x):s.type==="integer"?Number.isSafeInteger(x):s.type==="null"?x===null:typeof x===s.type))return false;
 if(s.enum&&!s.enum.includes(x)||own(s,"const")&&s.const!==x)return false;
 if(typeof x==="number"&&(own(s,"minimum")&&x<s.minimum||own(s,"maximum")&&x>s.maximum))return false;
 if(typeof x==="string"&&(s.minLength&&x.length<s.minLength||s.pattern&&!new RegExp(s.pattern).test(x)))return false;
 if(Array.isArray(x)&&(s.uniqueItems&&new Set(x.map(can)).size!==x.length||s.items&&!x.every(v=>valid(v,s.items))))return false;
 if(o){if(s.required?.some(k=>!own(x,k))||s.minProperties&&Object.keys(x).length<s.minProperties)return false;for(const [k,v] of Object.entries(x)){if(s.properties?.[k]&&!valid(v,s.properties[k]))return false;if(s.additionalProperties===false&&!own(s.properties||{},k))return false;}}
 return !(s.anyOf&&!s.anyOf.some(c=>valid(x,c))||s.allOf&&!s.allOf.every(c=>valid(x,c))||s.if&&valid(x,s.if)&&s.then&&!valid(x,s.then));}
 function ptr(o,p){if(!/^\/(profile|lesson)(\/([^~/]|~[01])*)*$/.test(p))return undefined;for(const k of p.slice(1).split("/").map(s=>s.replace(/~1/g,"/").replace(/~0/g,"~"))){if(o===null||typeof o!=="object"||!own(o,k)||Array.isArray(o)&&!/^(0|[1-9][0-9]*)$/.test(k))return undefined;o=o[k];}return o;}
 function semantic(x){if(!valid(x,schema))return false;
 for(const e of x.profile?.credentials||[])if(e.start_month&&e.end_month&&e.start_month>e.end_month||e.ongoing===true&&own(e,"end_month"))return false;
 for(const m of x.material_links||[])if(ptr(x,m.target)===undefined||!/^https?:\/\/[^\/?#@\s]+(?:[/?#][^\s]*)?$/.test(m.url))return false;
 for(const p of x.lesson?.packages||[]){const n=p.participants,c=p.curriculum;if(n?.min!=null&&n?.max!=null&&n.min>n.max)return false;for(const g of c?.groups||[])if(g.item_indices.some(i=>i>=(c.items||[]).length))return false;
 for(const s of p.schedule||[]){const a=s.availability||[];for(let i=0;i<a.length;i++){if(a[i].start>=a[i].end)return false;for(let j=i+1;j<a.length;j++)if(a[i].day===a[j].day&&a[i].start<a[j].end&&a[j].start<a[i].end)return false;}}}return true;}
 function pathExists(p){let s=deref(schema);for(const part of p.split(".")){s=deref(s?.properties?.[part.replace(/\[\]$/,"")]);if(part.endsWith("[]"))s=deref(s?.items);if(!s)return false;}return true;}
 const key=f=>JSON.stringify([f.platform,f.screen,f.field??f.name,f.type,f.required]);
 check("reference keys/types/requiredness",can(fields.map(key).sort())===can(crosswalk.mapping.map(key).sort()));
 check("175 unique rows",new Set(crosswalk.mapping.map(key)).size,175);
 check("all candidate paths resolve",crosswalk.mapping.every(m=>m.paths.every(pathExists)));
 check("127 common paths",crosswalk.mapping.filter(m=>["SOURCE","TRANSFORM"].includes(m.category)&&m.paths.length>0).length,127);
 check("4 HOLDs",crosswalk.mapping.filter(m=>m.category==="HOLD").length,4);
 const p={title:"기타 2회",description:"상담 후 2회 수업. 수정 0회. 작업 기간 30일.",curriculum:{items:[{title:"상담",description:"수강 목적과 수준을 확인합니다."},{title:"기초 코드",description:"기본 코드의 손가락 위치와 올바른 자세를 익히고 박자에 맞추어 정확한 소리가 나도록 반복 연습합니다."},{title:"곡 연주",description:"앞에서 익힌 코드를 바탕으로 목표 곡의 리듬과 표현을 연습하고 수업 마지막에 전체 곡을 연주합니다."}],groups:[{type:"PROCEDURE",title:"상담과 수업",item_indices:[0,1,2]},{type:"STAGE",title:"기초",item_indices:[1]},{type:"STAGE",title:"응용",item_indices:[2]},{type:"CLASS",title:"1회차",item_indices:[1]},{type:"CLASS",title:"2회차",item_indices:[1,2]}]},participants:{description:"성인 입문자",min:1,max:1},schedule:[{location:{mode:"IN_PERSON",venue_type:"INSTRUCTOR_SITE",region:"서울",address:"가상 주소",address_visibility:"REGION_ONLY"},availability:[{day:"MON",start:"10:00",end:"12:00"}]}],preparations:["필기도구"],pricing:{minutes_per_class:120,class_count:2,amount:120000,charge_basis:"PER_PERSON",tax_included:true}};
 const x={profile:{display_name:"강사",credentials:[{type:"경력",description:"레슨 지도",start_month:"2022-03",ongoing:true}]},lesson:{title:"기타 기본 코드 및 곡 연주 레슨",keywords:["기타"],packages:[p]},material_links:[{url:"https://example.invalid/cover.jpg",target:"/lesson/title"},{url:"https://example.invalid/lesson2.pdf",target:"/lesson/packages/0/curriculum/groups/4"},{url:"https://example.invalid/chord.pdf",target:"/lesson/packages/0/curriculum/items/1"}]};
 check("full synthetic storage",semantic(x));check("partial storage",semantic({lesson:{packages:[{pricing:{amount:10000},participants:{max:null}}]}}));
 const mut=(name,fn,expected=false)=>{const z=clone(x);fn(z,z.lesson.packages[0]);check(name,semantic(z),expected);};
 mut("removed basis rejected",(z,p)=>p.pricing.price_basis="CLASS");mut("removed count basis rejected",(z,p)=>p.pricing.count_basis="MONTH");mut("removed role rejected",z=>z.material_links[0].role="cover");mut("removed policies rejected",(z,p)=>p.policies=[]);
 mut("index out of range",(z,p)=>p.curriculum.groups[0].item_indices.push(7));mut("negative index",(z,p)=>p.curriculum.groups[0].item_indices.push(-1));mut("same item repeated across classes",(z,p)=>p.curriculum.groups[3].item_indices=[1,1],true);
 mut("online with venue rejected",(z,p)=>p.schedule[0].location.mode="ONLINE");mut("in person unknown venue allowed",(z,p)=>delete p.schedule[0].location.venue_type,true);mut("online without venue allowed",(z,p)=>{p.schedule[0].location.mode="ONLINE";delete p.schedule[0].location.venue_type;},true);
 mut("venue without mode rejected",(z,p)=>delete p.schedule[0].location.mode);mut("old travel rejected",(z,p)=>p.schedule[0].location.mode="TRAVEL");mut("bad visibility rejected",(z,p)=>p.schedule[0].location.address_visibility="PUBLIC");
 mut("negative price",(z,p)=>p.pricing.amount=-1);mut("zero price",(z,p)=>p.pricing.amount=0,true);mut("fractional price",(z,p)=>p.pricing.amount=1.5);mut("zero count",(z,p)=>p.pricing.class_count=0);mut("zero duration",(z,p)=>p.pricing.minutes_per_class=0);mut("reversed participants",(z,p)=>{p.participants.min=4;p.participants.max=2;});mut("unbounded participants",(z,p)=>p.participants.max=null,true);
 mut("orphan target",z=>z.material_links[1].target="/lesson/packages/0/curriculum/groups/99");mut("duplicate url+target",z=>z.material_links.push({...z.material_links[0]}));mut("same url different target",z=>z.material_links.push({url:z.material_links[0].url,target:"/lesson"}),true);
 mut("reversed career",z=>{z.profile.credentials[0].ongoing=false;z.profile.credentials[0].end_month="2020-01";});mut("time overlap",(z,p)=>p.schedule[0].availability.push({day:"MON",start:"11:00",end:"13:00"}));
 function groups(c,type){return (c.groups||[]).filter(g=>g.type===type).map(g=>({title:g.title||"",text:g.item_indices.map(i=>[c.items[i].title,c.items[i].description].filter(Boolean).join(": ")).join("\n")}));}
 check("procedure group content",groups(p.curriculum,"PROCEDURE")[0].text.includes("상담"));
 check("stage group order",groups(p.curriculum,"STAGE").map(g=>g.title),["기초","응용"]);
 const classes=groups(p.curriculum,"CLASS");check("class count and content",classes.length===p.pricing.class_count&&classes.every(g=>g.text.length>=50&&g.text.length<=500));check("item reused without duplicate storage",classes.every(g=>g.text.includes("기초 코드")));
 const stageOnly=clone(p.curriculum);stageOnly.groups=stageOnly.groups.filter(g=>g.type!=="CLASS");check("stage is not class",groups(stageOnly,"CLASS").length,0);
 check("class specific material target",ptr(x,x.material_links[1].target).type,"CLASS");
 const reorder=clone(x),c=reorder.lesson.packages[0].curriculum;[c.items[0],c.items[1]]=[c.items[1],c.items[0]];
 check("item reorder changes unresolved group",groups(c,"CLASS")[0].text===classes[0].text,false);
 for(const g of c.groups)g.item_indices=g.item_indices.map(i=>i===0?1:i===1?0:i);reorder.material_links[2].target="/lesson/packages/0/curriculum/items/0";
 check("atomic remap restores groups",groups(c,"CLASS"),classes);check("atomic remap restores material",ptr(reorder,reorder.material_links[2].target),ptr(x,x.material_links[2].target));
 function price(q,to,charge){if(q.charge_basis!==charge||q.tax_included!==true||![q.amount,q.class_count,q.minutes_per_class].every(Number.isSafeInteger)||q.amount<0||q.class_count<=0||q.minutes_per_class<=0)return null;let n=BigInt(q.amount),d=1n;if(to==="HOUR"){n*=60n;d*=BigInt(q.class_count)*BigInt(q.minutes_per_class);}else if(to==="CLASS")d*=BigInt(q.class_count);return n%d===0n&&n/d<=BigInt(Number.MAX_SAFE_INTEGER)?Number(n/d):null;}
 check("kmong total",price(p.pricing,"PACKAGE","PER_PERSON"),120000);check("taling hourly",price(p.pricing,"HOUR","PER_PERSON"),30000);check("prompie class",price(p.pricing,"CLASS","PER_PERSON"),60000);
 check("price fraction blocks",price({...p.pricing,amount:120001},"HOUR","PER_PERSON"),null);check("tax unknown blocks",price({...p.pricing,tax_included:undefined},"PACKAGE","PER_PERSON"),null);check("charge mismatch blocks",price(p.pricing,"CLASS","PER_GROUP"),null);
 function normalize(a,unit,m,n,recurring=false){if(recurring||!Number.isSafeInteger(n)||n<=0||!Number.isSafeInteger(m)||m<=0)return null;let num=BigInt(a),den=1n;if(unit==="CLASS")num*=BigInt(n);if(unit==="HOUR"){num*=BigInt(m)*BigInt(n);den=60n;}return num%den===0n&&num/den<=BigInt(Number.MAX_SAFE_INTEGER)?Number(num/den):null;}
 check("hourly to total",normalize(30000,"HOUR",120,2),120000);check("per class to total",normalize(60000,"CLASS",120,2),120000);check("unknown count not guessed",normalize(50000,"CLASS",60,undefined),null);check("recurring not flattened",normalize(120000,"PACKAGE",60,4,true),null);check("fractional won not rounded",normalize(50001,"HOUR",45,1),null);
 function mode(l,platform){if(platform==="kmong")return l.mode==="ONLINE"?"온라인":l.mode==="IN_PERSON"?"오프라인":null;if(l.mode==="ONLINE")return "온라인 화상";if(l.mode!=="IN_PERSON")return null;return l.venue_type==="INSTRUCTOR_SITE"?"전문가 위치 방문":l.venue_type==="PARTICIPANT_SITE"?"의뢰인 위치 이동":null;}
 check("kmong in person",mode(p.schedule[0].location,"kmong"),"오프라인");check("prompie instructor",mode(p.schedule[0].location,"prompie"),"전문가 위치 방문");check("prompie 출장",mode({mode:"IN_PERSON",venue_type:"PARTICIPANT_SITE"},"prompie"),"의뢰인 위치 이동");check("prompie online",mode({mode:"ONLINE"},"prompie"),"온라인 화상");check("third place not misclassified",mode({mode:"IN_PERSON",venue_type:"OTHER_SITE"},"prompie"),null);
 function disclose(l){return l.address_visibility==="FULL_ADDRESS"?l.address??null:l.address_visibility==="REGION_ONLY"?l.region??null:null;}
 check("region-only disclosure",disclose(p.schedule[0].location),"서울");check("unknown disclosure blocks",disclose({address:"가상 주소"}),null);

 mut("explicitly undecided class count",(z,p)=>p.pricing.class_count=null,true);
 mut("undisclosed class count",(z,p)=>delete p.pricing.class_count,true);
 mut("undecided count with unknown total",(z,p)=>{p.pricing.class_count=null;delete p.pricing.amount;},true);
 mut("invalid negative class count",(z,p)=>p.pricing.class_count=-1);
 mut("null amount prohibited",(z,p)=>p.pricing.amount=null);
 check("undecided count hourly conversion blocked",price({...p.pricing,class_count:null},"HOUR","PER_PERSON"),null);
 check("undecided count per class conversion blocked",price({...p.pricing,class_count:null},"CLASS","PER_PERSON"),null);
 check("undecided count total conversion readiness blocked",price({...p.pricing,class_count:null},"PACKAGE","PER_PERSON"),null);
 check("undecided count not replaced by curriculum group count",groups(p.curriculum,"CLASS").length===null,false);
 return {counts:{total:tests.length,pass:tests.filter(t=>t.pass).length,fail:tests.filter(t=>!t.pass).length},tests,example:x,limitations:["Custom subset checker, not full JSON Schema engine or DB writer.","127 mapped sources are candidates, not verified AI extraction or complete live platform conversions.","Uniform-duration package domain; explicit undecided counts may be stored but cannot be guessed for price/class-list conversion. Recurring billing, noninteger normalized totals and mixed-duration packages are not automatically representable.","Actual platform input/branch acceptance, storage bytes/permissions, immutable snapshot edits, applied reconciliation and E2E remain unverified."]};
}
const read=f=>JSON.parse(fs.readFileSync(new URL(f,import.meta.url),"utf8"));
const result=verify(read("json-values.schema.json"),read("field-crosswalk.json"),read("reference-fields.json"));
console.log(JSON.stringify(result,null,2));if(result.counts.fail)process.exitCode=1;
