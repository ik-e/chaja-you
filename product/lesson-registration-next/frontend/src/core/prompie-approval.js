import { stable } from './draft-recovery.js';

// The blocked W01 response contains the fully validated curriculum preview.
// A prerequisite is eligible only when it is the sole blocker.
export function prompiePrerequisite(target,operation,name){
  if(operation!=='CREATE'||name!=='프람피'||target.executable||target.missing?.some(x=>x.required)||!target.inputs?.length||target.errors?.length!==1)return null;
  const pending=target.prompie_cleanup_required;
  const label=target.prompie_service_required??pending?.label;
  if(typeof label!=='string'||!label||!['PROMPIE_SERVICE_REGISTRATION_REQUIRED','PROMPIE_SERVICE_CLEANUP_REQUIRED'].includes(target.errors[0].code))return null;
  if(pending&&(!Number.isSafeInteger(pending.source_work_id)||!Array.isArray(pending.clone_urls)||!pending.clone_urls.every(x=>typeof x==='string')||new Set(pending.clone_urls).size!==pending.clone_urls.length))return null;
  if(Boolean(pending)!==(target.errors[0].code==='PROMPIE_SERVICE_CLEANUP_REQUIRED'))return null;
  return {label,pending};
}
const fields=t=>stable({inputs:t.inputs??[],changes:t.changes??[],missing:t.missing??[],material_routes:t.material_routes??[],omitted_material_count:t.omitted_material_count??0,omitted_materials:t.omitted_materials??[],material_exclusion_available:t.material_exclusion_available??false});
// After the prerequisite, a fresh W01 is mandatory. Do not reuse a blocked
// preparation or automatically approve different values, files or effects.
export function sameApprovedCreate(before,after,expectedService){
  return before.lesson_id===after.lesson_id&&before.platform_id===after.platform_id&&after.executable===true&&after.errors?.length===0&&!after.missing?.some(x=>x.required)&&after.effects?.length===1&&after.effects[0]==='EXTERNAL_CREATE'&&!after.target_url&&(!expectedService||after.prompie_service?.label===expectedService)&&(!before.prompie_service||JSON.stringify(stable(before.prompie_service))===JSON.stringify(stable(after.prompie_service)))&&JSON.stringify(fields(before))===JSON.stringify(fields(after));
}
