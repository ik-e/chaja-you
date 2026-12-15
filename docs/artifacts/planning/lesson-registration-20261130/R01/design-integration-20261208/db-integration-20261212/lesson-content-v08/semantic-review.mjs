// Offline review prototype; not product runtime.
function model(){
 const own=(o,k)=>o!=null&&Object.prototype.hasOwnProperty.call(o,k),copy=x=>JSON.parse(JSON.stringify(x)),positive=x=>Number.isSafeInteger(x)&&x>0,nonnegative=x=>Number.isSafeInteger(x)&&x>=0,bases=["PACKAGE","SESSION","HOUR"];
 const esc=x=>String(x).replaceAll("~","~0").replaceAll("/","~1");
 const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 const hold=code=>({hold:code});
 function pointer(x,p){if(typeof p!=="string"||!/^\/(profile|lesson)(\/([^~/]|~[01])*)*$/.test(p))return {found:false};for(const k of p.slice(1).split("/").map(s=>s.replaceAll("~1","/").replaceAll("~0","~"))){if(x===null||typeof x!=="object"||!own(x,k)||Array.isArray(x)&&!/^(0|[1-9]\d*)$/.test(k))return {found:false};x=x[k];}return {found:true,value:x};}
 function safeUrl(v,httpsOnly=false){if(typeof v!=="string")return false;const m=v.match(/^(https?):\/\/([^/?#\s\\]+)(?:[/?#][^\s\\]*)?$/);if(!m||httpsOnly&&m[1]!=="https"||/[@%\x00-\x1f\x7f]/.test(m[2]))return false;const h=m[2].match(/^([A-Za-z0-9.-]+)(?::([0-9]{1,5}))?$/);return Boolean(h&&h[1].split(".").every(s=>/^[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?$/.test(s))&&(!h[2]||Number(h[2])>0&&Number(h[2])<=65535)&&!(/[\x00-\x1f\x7f]/.test(v)));}
 // Schema validation is a separate mandatory caller gate. This function only covers cross-field semantics.
 function semantic(content){
   const errors=[],add=(code,path)=>errors.push({code,path});
   for(const [i,c] of (content.profile?.credentials??[]).entries()){const p=`/profile/credentials/${i}`;if(c.start_month&&c.end_month&&c.start_month>c.end_month)add("CREDENTIAL_DATE_ORDER",p);if(c.ongoing===true&&own(c,"end_month"))add("ONGOING_WITH_END",p);}
   for(const [i,p] of (content.lesson?.packages??[]).entries()){
     const k=`/lesson/packages/${i}`,n=p.participants,c=p.curriculum;
     if(n?.min!=null&&n?.max!=null&&n.min>n.max)add("PARTICIPANT_RANGE",k+"/participants");
     for(const [j,g] of (c?.groups??[]).entries())if(g.item_indices.some(x=>!Number.isSafeInteger(x)||x<0||x>=(c.items??[]).length))add("DANGLING_CURRICULUM_INDEX",k+`/curriculum/groups/${j}/item_indices`);
     for(const [j,s] of (p.schedule??[]).entries()){const a=s.availability??[],q=k+`/schedule/${j}/availability`;for(let l=0;l<a.length;l++){if(a[l].start>=a[l].end)add("TIME_ORDER",q+`/${l}`);for(let m=l+1;m<a.length;m++)if(a[l].day===a[m].day&&a[l].start<a[m].end&&a[m].start<a[l].end)add("TIME_OVERLAP",q+`/${l},${m}`);}}
   }
   const seen=new Set();for(const [i,m] of (content.material_links??[]).entries()){const p=`/material_links/${i}`,k=canonical([m.url,m.target]);if(seen.has(k))add("DUPLICATE_MATERIAL_ASSIGNMENT",p);seen.add(k);if(!safeUrl(m.url))add("UNSAFE_OR_UNSUPPORTED_URL",p+"/url");if(!pointer(content,m.target).found)add("ORPHAN_MATERIAL_TARGET",p+"/target");}
   return errors;
 }
 function price(p,target,policy={}){
   if(!bases.includes(target))return hold("TARGET_BASIS");
   if(!p||!nonnegative(p.amount)||!bases.includes(p.amount_basis))return hold("MISSING_OR_INVALID_PRICE");
   if(own(p,"class_count")&&p.class_count!==null&&!positive(p.class_count)||own(p,"minutes_per_class")&&!positive(p.minutes_per_class)||own(p,"tax_included")&&typeof p.tax_included!=="boolean"||own(p,"charge_basis")&&!["PER_PERSON","PER_GROUP"].includes(p.charge_basis))return hold("INVALID_PRICE_FACT");
   if(policy.tax!==undefined&&p.tax_included!==policy.tax)return hold("TAX_UNCONFIRMED_OR_DIFFERENT");
   if(policy.charge!==undefined&&p.charge_basis!==policy.charge)return hold("CHARGE_UNCONFIRMED_OR_DIFFERENT");
   if(policy.min!==undefined&&!nonnegative(policy.min)||policy.max!==undefined&&!nonnegative(policy.max)||policy.step!==undefined&&!positive(policy.step)||policy.min!==undefined&&policy.max!==undefined&&policy.min>policy.max||policy.stepBase!==undefined&&(!nonnegative(policy.stepBase)||policy.step===undefined))return hold("INVALID_TARGET_CONSTRAINT");
   let n=BigInt(p.amount),d=1n;
   if(p.amount_basis!==target){
      if(policy.sameOffer!==true)return hold("OFFER_EQUIVALENCE_UNCONFIRMED");
      if((p.amount_basis==="PACKAGE"||target==="PACKAGE")&&!positive(p.class_count))return hold("COUNT_UNCONFIRMED");
      if((p.amount_basis==="HOUR"||target==="HOUR")&&!positive(p.minutes_per_class))return hold("DURATION_UNCONFIRMED");
      if(p.amount_basis==="PACKAGE")d*=BigInt(p.class_count);
      if(p.amount_basis==="HOUR"){n*=BigInt(p.minutes_per_class);d*=60n;}
      if(target==="PACKAGE")n*=BigInt(p.class_count);
      if(target==="HOUR"){n*=60n;d*=BigInt(p.minutes_per_class);}
   }
   if(n%d!==0n)return hold("NONINTEGER_KRW");
   n/=d;if(n>BigInt(Number.MAX_SAFE_INTEGER))return hold("OVERFLOW");
   const v=Number(n),offset=policy.stepBase??0;
   if(policy.min!==undefined&&v<policy.min||policy.max!==undefined&&v>policy.max||policy.step!==undefined&&(BigInt(v)-BigInt(offset))%BigInt(policy.step)!==0n)return hold("TARGET_RANGE_OR_STEP");
   return {value:v,basis:target};
 }
 function priceText(p){if(!p||!nonnegative(p.amount)||!bases.includes(p.amount_basis))return null;const label={PACKAGE:"총",SESSION:"1회",HOUR:"시간당"}[p.amount_basis];return `${label} ${p.amount}원`+(positive(p.class_count)?` / ${p.class_count}회`:p.class_count===null?" / 횟수 미정":"")+(positive(p.minutes_per_class)?` / 회당 ${p.minutes_per_class}분`:"")+(p.charge_basis==="PER_PERSON"?" / 1인 기준":p.charge_basis==="PER_GROUP"?" / 그룹 기준":"")+(p.tax_included===true?" / 세금 포함":p.tax_included===false?" / 세금 별도":"");}
 function curriculum(c){const items=c?.items??[],groups=c?.groups??[],seen=new Set();const out=[];for(const [index,g] of groups.entries()){if(g.item_indices.some(i=>!Number.isSafeInteger(i)||i<0||i>=items.length))return hold("DANGLING_CURRICULUM_INDEX");const occurrences=g.item_indices.map(i=>{seen.add(i);return {index:i,item:copy(items[i])};});out.push({index,type:g.type,...(own(g,"title")?{title:g.title}:{}),occurrences});}return {groups:out,ungrouped:items.flatMap((item,index)=>seen.has(index)?[]:[{index,item:copy(item)}])};}
 function classReady(p,{minDescription,maxDescription}={}){
   const c=curriculum(p.curriculum);if(c.hold)return c;
   const rows=c.groups.filter(g=>g.type==="CLASS");if(!positive(p.pricing?.class_count)||rows.length!==p.pricing.class_count)return hold("CLASS_COUNT_UNCONFIRMED_OR_MISMATCH");
   if(rows.some(r=>r.occurrences.length===0))return hold("EMPTY_CLASS");
   const desc=rows.map(r=>r.occurrences.map(o=>o.item.description).filter(x=>typeof x==="string"&&x.trim()).join("\n"));
   if(desc.some(t=>!t.trim()||minDescription!==undefined&&[...t].length<minDescription||maxDescription!==undefined&&[...t].length>maxDescription))return hold("CLASS_DESCRIPTION_MISSING_OR_RANGE");
   return {rows:rows.map((r,i)=>({groupIndex:r.index,description:desc[i]}))};
 }
 function facts(x,p=""){if(x!==null&&typeof x==="object"){const es=Object.entries(x);if(es.length)return es.flatMap(([k,v])=>facts(v,p+"/"+esc(k)));}return [{path:p,value:copy(x)}];}
 // A preview, not a publication/authorization mechanism. Every fact has a disposition.
 function compose(content,selection){
   const packages=content.lesson?.packages??[];
   if(!Array.isArray(selection)||new Set(selection).size!==selection.length||selection.some(i=>!Number.isSafeInteger(i)||i<0||i>=packages.length)||packages.length&&!selection.length)return hold("EXPLICIT_PACKAGE_SELECTION_REQUIRED");
   const errors=semantic(content);if(errors.length)return {hold:"SEMANTIC_INVALID",errors};
   const ledger=facts(content).filter(f=>f.path!=="").map(f=>({path:f.path,status:"REVIEW_REQUIRED"}));const blocks=[],unselected=new Set(packages.map((_,i)=>i).filter(i=>!selection.includes(i)));
   function mark(prefix,status){for(const l of ledger)if(l.path===prefix||l.path.startsWith(prefix+"/"))l.status=status;}
   function add(label,text,paths){if(typeof text!=="string"||!text.trim())return;blocks.push({label,text,source_paths:paths});for(const p of paths)mark(p,"INCLUDED_PREVIEW");}
   mark("/profile","SEPARATE_INPUT_REVIEW");mark("/material_links","ASSIGNMENT_REVIEW");
   for(const i of unselected)mark(`/lesson/packages/${i}`,"EXCLUDED_BY_EXPLICIT_SELECTION");
   const lesson=content.lesson??{};
   for(const k of ["title","description","summary"])if(own(lesson,k))add(k,lesson[k],[`/lesson/${k}`]);
   if(lesson.keywords?.length)add("keywords",lesson.keywords.join(", "),["/lesson/keywords"]);
   for(const i of selection){
     const p=packages[i],k=`/lesson/packages/${i}`;
     for(const t of ["title","description"])if(own(p,t))add(`옵션 ${i+1} ${t}`,p[t],[`${k}/${t}`]);
     if(p.preparations?.length)add("준비물",p.preparations.join("\n"),[k+"/preparations"]);
     if(p.participants){const a=p.participants,ss=[],paths=[];for(const t of ["description","min","max"])if(own(a,t)){ss.push(t==="description"?a[t]:t==="min"?`최소 ${a[t]}명`:a[t]===null?"최대 인원 제한 없음":`최대 ${a[t]}명`);paths.push(`${k}/participants/${t}`);}add("참여 인원",ss.join(" / "),paths);}
     const q=p.pricing,pt=priceText(q);if(pt){const paths=["amount","amount_basis","class_count","minutes_per_class","charge_basis","tax_included"].filter(t=>own(q,t)).map(t=>`${k}/pricing/${t}`);add("가격",pt,paths);}
     else if(q){if(own(q,"class_count"))add("횟수",q.class_count===null?"횟수 미정":`${q.class_count}회`,[k+"/pricing/class_count"]);if(own(q,"minutes_per_class"))add("시간",`${q.minutes_per_class}분`,[k+"/pricing/minutes_per_class"]);}
     const c=curriculum(p.curriculum);
     for(const g of c.groups){const gp=k+`/curriculum/groups/${g.index}`,paths=[gp+"/type",gp+"/item_indices"];if(own(g,"title"))paths.push(gp+"/title");const text=g.occurrences.map(o=>{const ip=k+`/curriculum/items/${o.index}`;for(const key of Object.keys(o.item))paths.push(ip+"/"+key);return [o.item.title,o.item.description].filter(Boolean).join(": ");}).join("\n");add(`커리큘럼 ${g.type}`,`${g.type}${g.title?" "+g.title:""}${text?"\n"+text:""}`,[...new Set(paths)]);}
     for(const o of c.ungrouped){const ip=k+`/curriculum/items/${o.index}`;add("미분류 학습 항목",[o.item.title,o.item.description].filter(Boolean).join(": "),Object.keys(o.item).map(t=>ip+"/"+t));}
     for(const [j,row] of (p.schedule??[]).entries()){const l=row.location,lp=k+`/schedule/${j}/location`;if(l){if(own(l,"mode"))add("진행 방식",l.mode==="ONLINE"?"온라인":"대면",[lp+"/mode"]);if(l.mode==="IN_PERSON"&&["REGION_ONLY","FULL_ADDRESS"].includes(l.address_visibility)&&own(l,"region"))add("지역",l.region,[lp+"/region"]);else if(own(l,"region"))mark(lp+"/region","PROTECTED");if(l.mode==="IN_PERSON"&&l.address_visibility==="FULL_ADDRESS"&&own(l,"address"))add("주소",l.address,[lp+"/address"]);else if(own(l,"address"))mark(lp+"/address","PROTECTED");if(own(l,"address_visibility"))mark(lp+"/address_visibility","POLICY_REVIEW");if(own(l,"description"))mark(lp+"/description","PUBLICATION_REVIEW");}for(const [a,slot] of (row.availability??[]).entries())add("가능 시간",`${slot.day} ${slot.start}–${slot.end}`,[k+`/schedule/${j}/availability/${a}`]);}
   }
   for(const [i,c] of (content.profile?.contacts??[]).entries())if(c.public!==true)mark(`/profile/contacts/${i}`,"PROTECTED");
   return {admission:"PREVIEW_ONLY",reviewRequired:true,body:blocks.map(b=>`${b.label}\n${b.text}`).join("\n\n"),blocks,ledger};
 }
 // Materials are bound to an exact snapshot and field in the conversion approval, not new common storage fields.
 function assignMaterial(content,assignment,ctx){
   const a=assignment;if(!a||!a.fieldId||!a.role||!a.snapshot||a.snapshot!==ctx.snapshot||a.fieldId!==ctx.fieldId||a.role!==ctx.role||!Number.isSafeInteger(a.order)||a.order<0)return hold("ASSIGNMENT_SCOPE");
   if(!safeUrl(a.url)||!pointer(content,a.target).found||!content.material_links?.some(x=>x.url===a.url&&x.target===a.target))return hold("ASSIGNMENT_NOT_IN_SOURCE");
   if(ctx.exactAssignmentConfirmed!==true||!ctx.confirmedAssignment||canonical(ctx.confirmedAssignment)!==canonical(a))return hold("EXACT_ASSIGNMENT_UNCONFIRMED");
   if(a.kind==="upload"){if(!safeUrl(a.url,true)||a.url.includes("#")||!ctx.ownedUrls?.includes(a.url)||ctx.storageIdentityVerified!==true||ctx.bytesVerified!==true||ctx.nonSecretStableUrlVerified!==true)return hold("OWNED_BYTES_UNVERIFIED");}
   else if(a.kind==="public_link"){if(ctx.publicLinkConfirmed!==true||ctx.nonSecretStableUrlVerified!==true)return hold("LINK_PUBLICATION_UNCONFIRMED");}
   else return hold("UNKNOWN_MATERIAL_KIND");
   return {candidate:copy(a),admission:"REVIEW_ONLY"};
 }
 function assignMaterials(content,assignments,contexts){if(assignments.length!==contexts.length)return hold("ASSIGNMENT_CONTEXT_COUNT");const keys=new Set();for(let i=0;i<assignments.length;i++){const a=assignments[i],k=canonical([a.fieldId,a.order]);if(keys.has(k))return hold("DUPLICATE_ROLE_ORDER");keys.add(k);const x=assignMaterial(content,a,contexts[i]);if(x.hold)return x;}return {candidates:copy(assignments),admission:"REVIEW_ONLY"};}
 // Source fact scope check: retain original evidence on hold; do not average durations or drop independent offers.
 function representability({perClassMinutes,quotes,sameOfferProven,originalEvidence}={}){
   const holds=[];if(Array.isArray(perClassMinutes)&&(perClassMinutes.some(m=>!positive(m))||new Set(perClassMinutes).size>1))holds.push("VARIABLE_CLASS_DURATION");
   if(Array.isArray(quotes)&&quotes.length>1){const first=quotes[0];if(sameOfferProven!==true||quotes.some(q=>!first||!q||!own(first,"tax_included")||!own(q,"tax_included")||!own(first,"charge_basis")||!own(q,"charge_basis")||q.tax_included!==first.tax_included||q.charge_basis!==first.charge_basis||q.class_count!==first.class_count||q.minutes_per_class!==first.minutes_per_class||price(q,first.amount_basis,{sameOffer:true}).value!==first.amount))holds.push("DISTINCT_PRICE_FACTS");}
   return holds.length?{holds,originalEvidence:originalEvidence??null,admission:"NEEDS_SCOPE_DECISION_OR_EXPLICIT_INPUT"}:{admission:"REPRESENTABLE_CANDIDATE"};
 }
 function talingRequery(p,o){if(o?.state!=="TEMP"||o.mode!=="1:1")return hold("UNVERIFIED_TARGET_BRANCH");if(o.sameTarget!==true||o.saved!==true||o.requeried!==true)return hold("PERSISTENCE_UNCONFIRMED");if(!positive(p.class_count)||p.class_count!==o.curriculumCount||p.class_count!==o.displayCount)return hold("COUNT_RECONCILIATION");const h=price(p,"HOUR",{sameOffer:o.sameOffer===true}),total=price(p,"PACKAGE",{sameOffer:o.sameOffer===true});if(h.hold)return h;if(total.hold)return total;if(o.hourPrice!==h.value||o.minutes!==p.minutes_per_class||o.displayTotal!==total.value)return hold("REQUERY_VALUE_MISMATCH");return {hour:h.value,total:total.value,admission:"OBSERVED_UI_REVIEW_ONLY"};}
 function commonPrice(confirmed){if(!confirmed?.length||confirmed.some(x=>x?.confirmed!==true||x.sameOffer!==true||!x.price||!own(x.price,"tax_included")||!own(x.price,"charge_basis")))return null;const x=confirmed[0].price;if(!nonnegative(x.amount)||!bases.includes(x.amount_basis)||price(x,x.amount_basis).hold)return null;if(confirmed.some(y=>y.price.class_count!==x.class_count||y.price.minutes_per_class!==x.minutes_per_class||y.price.tax_included!==x.tax_included||y.price.charge_basis!==x.charge_basis))return null;return confirmed.every(y=>price(y.price,x.amount_basis,{sameOffer:true}).value===x.amount)?copy(x):null;}
 return {semantic,price,priceText,curriculum,classReady,compose,facts,assignMaterial,assignMaterials,representability,talingRequery,commonPrice};
}
export const review = model();
