// Restrict presentation only; the editor's complete form and material model stay intact.
const HIDDEN='correction-filter-hidden';
export function correctionNodes(body,field) {
  if(!field)return [];
  if(field.startsWith('material:')){
    const [purpose,...parts]=field.slice(9).split(':');const target=parts.join(':');
    return [...body.querySelectorAll('[data-material-purpose]')].filter(n=>n.dataset.materialPurpose===purpose&&(!target||n.dataset.materialTarget===target));
  }
  const exact=[...body.querySelectorAll('[data-field]')].filter(n=>n.dataset.field===field);
  return exact;
}
function relatedNodes(body,field){
  if(!field)return [];
  const exact=correctionNodes(body,field);
  const pkg=/^packages\.(\d+)\./.exec(field);
  const pack=pkg&&correctionNodes(body,`packages.${pkg[1]}.title`)[0]?.closest('.ed-pack');
  // Time corrections can require the add-slot control, not just the existing chip.
  if(/\.places\.\d+\.times(?:\.|$)/.test(field) && pack){
    const group=pack.querySelector('[data-schedule-list="times"]');
    if(group)return [group];
  }
  if(exact.length&&/^packages\.\d+\.(amount|unit|scope|tax)$/.test(field)&&pack){
    const priceFields=['amount','unit','scope','tax'].flatMap(k=>correctionNodes(body,`packages.${pkg[1]}.${k}`));
    return [...new Set(priceFields.map(n=>n.closest('.ed-grid')??n))];
  }
  if(exact.length)return exact.map(node=>{
    // Row-local controls keep their existing values and actions; only the
    // exact field itself is marked as needing correction.
    if(field.startsWith('material:'))return node;
    if(/\.places\.\d+\./.test(field))return node.closest('.ed-location-card')??node;
    if(/\.rounds\.\d+\.stages\.\d+\./.test(field))return node.closest('.ed-curriculum-stage')??node;
    if(/\.rounds\.\d+\.title$/.test(field))return node.closest('.ed-curriculum-round')??node;
    if(/^packages\.\d+\.(rounds|items|rounds\.\d+\.stages)$/.test(field))return node.closest('.ed-block')??node;
    if(/\.rounds\.\d+\.|\.curriculum\.|\.(items|stages|classes)\.\d+\.|^(faq|contacts|credentials|publicLinks)\.\d+\./.test(field))return node.closest('.ed-line')??node;
    if(/^packages\.\d+\.(min|max)$/.test(field))return node.closest('.ed-people')?.parentElement??node;
    if(/^packages\.\d+\.(amount|unit|scope|tax|classroomIncluded|materialsIncluded|count|minutes|workDays|revisionCount)$/.test(field))return node.closest('.ed-grid')??node;
    return node;
  });
  if(pack){
    if(field.includes('.places.'))return [...pack.querySelectorAll('[data-schedule-list="location"]')];
    return [pack]; // a dependent control may need to be created first
  }
  return [];
}
export function focusCorrections(body,fields,enabled){
  for(const node of body.querySelectorAll('.'+HIDDEN))node.classList.remove(HIDDEN);
  body.classList.remove('correction-focused');
  if(!enabled||!fields.length)return false;
  const groups=fields.map(field=>relatedNodes(body,field));
  // An unresolved editor path must never hide the only way to correct it.
  if(groups.some(g=>!g.length))return false;
  const roots=new Set(groups.flat());
  const ancestors=new Set();
  for(const root of roots)for(let n=root.parentElement;n&&n!==body;n=n.parentElement)ancestors.add(n);
  function walk(node){
    if(roots.has(node))return;
    if(!ancestors.has(node)){node.classList.add(HIDDEN);return;}
    if(node.tagName==='DETAILS')node.open=true;
    for(const child of node.children){
      // Preserve section/group labels; hide unrelated inputs and actions.
      if(child.matches('summary,h2,h3,h4,legend,datalist'))continue;
      walk(child);
    }
  }
  for(const child of body.children)walk(child);
  body.classList.add('correction-focused');
  return true;
}
