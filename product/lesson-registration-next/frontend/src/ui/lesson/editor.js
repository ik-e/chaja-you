import { PROMPIE_SERVICE_SUBJECTS } from '../../core/lesson-platform-precheck.js';
import { slotText } from '../../core/draft-recovery.js';
import { countProgress } from '../../core/lesson-progress.js';
import { DAYS, MODES, SCOPES, UNITS, VENUES, VISIBILITIES, PURPOSES, LEVELS, PUBLIC_LINKS, blankPublicLink, blankContact, blankCredential, blankFaq, blankPackage, blankPlace, readForm, removeItem, migrateLegacyCurriculum, syncRounds, roundCount, blankRound, slotError } from '../../core/lesson-schema.js';
import { button } from '../button.js';
import { el } from '../dom.js';
import { openModal } from '../modal.js';
import { TIDY, chip, createFields, focusNearby } from './fields.js';
import { createMaterials } from './materials.js';
import { attachFieldHelp } from './field-help.js';

const SECTIONS = ['레슨 소개', '레슨 상품', '강사 소개', '공지 및 FAQ'];
// 크몽은 화면 안내와 JS, 프람피는 입력칸 제한, 이모지는 뮬 공지로 확인했다. 준비 검사가 문자까지 막아 주지는 않아 적을 때 알린다.
// 검색용 음악 키워드: _mule_category/_prompie_category 및 크몽 랩·보컬 명시 규칙의 한국어 근거.
// 선택한 키워드가 모든 플랫폼의 등록 카테고리를 확정하는 것은 아니다.
const KEYWORDS = ['랩','보컬','기타','일렉기타','통기타','베이스','드럼','타악','작곡','편곡','작편곡','화성학','음악이론','피아노','건반','음향','믹싱','미디','레코딩','노래','발성','음악','악기','홍보','음악홍보','구인'];
const CAREERS = ['공연', '수상', '학력', '수업', '자격', '기타'];

/**
 * 네 구역의 입력. form과 links를 직접 고치고 바뀔 때마다 onChange를 부른다.
 * 줄을 더하거나 지울 때는 그 구역만 다시 그려 다른 구역의 접힘과 초점을 지킨다.
 */
export function createEditor({ form, links, api, toast, onChange, onPreview, onUnlink, foldEmptyPackage = false }) {
  const fields = createFields({ onChange: changed });
  const materials = createMaterials({ links, form, api, onChange: changed, onPreview, onUnlink });
  const status = el('span', { class: 'ui-sub', role: 'status' });
  const parts = SECTIONS.map((name, i) => {
    const count = el('span', { class: 'ed-section__count' }); const body = el('div', { class: 'ed-section__body', ...(i===1?{'data-field':'packages'}:{}) });
    return { count, body, element: el('details', { class: 'ed-section', open: i === 0 || (i === 1 && !foldEmptyPackage && form.packages.length <= 1) }, el('summary', {}, el('h2', {}, `${i + 1}. ${name}`), count), body) };
  });
  const card = el('section', { class: 'ui-card write-card', 'aria-label': '저장 전 확인' }, el('div', { class: 'ui-row' }, el('h2', {}, '저장 전 확인'), status));

  const liveErrors=({errors,pending})=>new Map([...errors].filter(([k])=>!pending.has(k)));
  function changed() { if (form.publicLinks.some(l=>l.kind||l.url)) form.publicLinksPresent=true; fields.update(liveErrors(readForm(form,links)));count();onChange(); }
  function count() {
    const result=readForm(form,links);const errors=liveErrors(result);
    status.textContent = [errors.size ? `확인할 입력 ${errors.size}개` : '입력 형식 오류 없음',result.pending.size?`입력 추가 대기 ${result.pending.size}개`:null].filter(Boolean).join(' · ');
    const counts=[0,0,0,0];
    for(const key of errors.keys()) counts[key.startsWith('packages.')?1:/^(profile|credentials|contacts|publicLinks)\./.test(key)?2:/^(faq\.|lesson\.notice)/.test(key)?3:0]++;
    parts.forEach((part,i)=>{part.count.textContent=[i===1&&`상품 ${form.packages.length}개`,counts[i]&&`확인 ${counts[i]}개`].filter(Boolean).join(' · ');});
  }
  const redraw = (i,prefix,focus,{sameControl=false,preserveVisited=false,anchorY=null}={}) => {
    const old=document.activeElement;
    const oldY=anchorY??old?.getBoundingClientRect().top;
    const preferred=old?.getAttribute('aria-label') ?? old?.textContent?.trim();
    if(i===1) for(const node of parts[1].body.querySelectorAll('.ed-pack')){
      const p=packageNodes.get(node);if(!p)continue;
      const fold=node.querySelector(':scope > details[data-editor-fold]');
      folds.set(p,fold?fold.open:true);
      let states=subsections.get(p);if(!states){states=new Map();subsections.set(p,states);}
      for(const d of node.querySelectorAll('details[data-editor-subsection]'))states.set(d.dataset.editorSubsection,d.open);
    }
    const anchored=(sameControl||anchorY!==null)&&Number.isFinite(oldY)&&oldY>=0&&oldY<window.innerHeight;
    fields.forget(prefix,!preserveVisited);
    parts[i].body.replaceChildren(...build[i]().filter(x=>x!==undefined&&x!==null&&x!==false));materials.draw();changed();
    if(typeof focus==='function') focusNearby(focus(),{scroll:!anchored});
    else if(focus){
      fields.focus(focus,{scroll:!anchored,preferred:sameControl?preferred:null});
    }
    // Keep the surviving/adjacent control around the original viewport position.
    if(anchored && document.activeElement!==document.body){
      const delta=document.activeElement.getBoundingClientRect().top-oldY;
      if(Math.abs(delta)>1) window.scrollBy({top:delta,behavior:'instant'});
      focusNearby(document.activeElement);
    }
  };
  const addControl=(key)=>()=>parts.flatMap(p=>[...p.body.querySelectorAll('[data-editor-add]')]).find(n=>n.dataset.editorAdd===key);
  const keyedAdd=(key,label,onClick)=>{const control=add(label,onClick);control.dataset.editorAdd=key;return control;};
  const grid = (n, ...children) => el('div', { class: `ed-grid ed-grid--${n}` }, ...children);
  const add = (label, onClick) => button(`＋ ${label} 추가`, { grade: 'add', onClick });
  const remove = (label, onClick, text = '삭제') => { const b = button(text, { grade: 'danger-entry', onClick }); b.setAttribute('aria-label', label); return b; };
  const block = (title, ...children) => el('div', { class: 'ed-block', role: 'group', 'aria-label': title }, el('h3', { class: 'ui-field__label' }, title), ...children);
  /** 여러 줄 입력. 마지막 한 줄을 지우면 빈 줄을 남긴다. */
  const lines = ({ list, at, name, prefix, section, blank, first, keep = 1, read, fallback=null }) => [
    ...list.map((row, i) => el('div', { class: 'ed-block' }, el('div', { class: 'ed-line' }, ...read(row, i, `${prefix}${i}`), (list.length > keep || JSON.stringify(row) !== JSON.stringify(blank())) && remove(`${name} ${i + 1} 삭제`, () => { dropRow(at, i); list.splice(i, 1); if (list.length < keep) list.push(blank()); const next=Math.min(i,list.length-1); redraw(section,prefix,next>=0?`${prefix}${next}.${first}`:()=>addControl(prefix)()??fallback?.()); })))),
    el('div', {}, keyedAdd(prefix,name, () => { list.push(blank()); redraw(section, prefix, `${prefix}${list.length - 1}.${first}`,{preserveVisited:true}); }))];

  function locationCard(p,l,at,n,index) {
    const scheduleBase=`/lesson/packages/${form.packages.indexOf(p)}/schedule`;
    const online=l.mode==='ONLINE';const o=(path,label,key,more)=>({path:`${at}.${path}`,label,of:l,key,...more});
    const clear=()=>{
      const prefix=`${scheduleBase}/${n}/location`;
      for(const m of [...links]){
        const targets=m.targets.filter(t=>t===prefix||t.startsWith(prefix+'/'));
        if(targets.length)materials.unlink({url:m.url,targets});
      }
      Object.assign(l,{mode:'',venue:'',region:'',address:'',visibility:'',negotiable:undefined,online:'',showLocation:false});
      if(!l.showTimes){dropRow(scheduleBase,n);p.places.splice(n,1);}
      const next=p.places.findIndex((x,j)=>j>=n&&x.showLocation);
      const packAt=`packages.${form.packages.indexOf(p)}`;
      redraw(1,'packages.',next>=0?`${packAt}.places.${next}.mode`:addControl(`${packAt}:location`));
    };
    // Existing card visual language separates places without visible numbered headings.
    return el('div',{class:'ui-card ed-block ed-location-card',role:'group','aria-label':`수업 장소 ${index}`,'data-schedule-row':String(n),'data-schedule-part':'location'},
      el('div',{class:'ui-row'},el('span',{class:'ui-push'}),remove(`장소 ${index} 삭제`,clear)),
      fields.choice(o('mode','수업 방식','mode',{options:MODES,onPick:()=>{if(l.mode==='ONLINE')l.venue='';redraw(1,'packages.',`${at}.mode`,{sameControl:true,preserveVisited:true});}})),
      online?fields.text(o('online','진행 서비스','online',{placeholder:'예: Zoom',note:'공개해도 되는 서비스 이름만 적어 주세요. 개인 접속 링크는 적지 않습니다.'})):
        [l.venue&&el('p',{class:'ui-sub'},`기존 장소 유형: ${VENUES.find(([v])=>v===l.venue)?.[1]??l.venue} (기존 값 유지)`),
        grid(2,fields.text(o('region','지역','region',{placeholder:'예: 서울 마포구'})),fields.select(o('visibility','주소 공개','visibility',{options:VISIBILITIES}))),
        grid(2,fields.text(o('address','상세 주소','address',{note:'주소 공개 범위는 위에서 선택합니다.'})),fields.choice(o('negotiable','장소 협의','negotiable',{options:[[true,'협의 가능'],[false,'협의 안 함']],empty:undefined})))]);
  }
  function scheduleList(p,at,part) {
    if(part==='times')return timeList(p,at);
    let index=0;
    const rows=p.places.flatMap((l,n)=>l.showLocation?[locationCard(p,l,`${at}.places.${n}`,n,++index)]:[]);
    return el('div',{class:'ed-block',role:'group','aria-label':'수업 장소 목록','data-schedule-list':'location'},
      el('h3',{class:'ui-field__label'},'수업 장소'),...rows,el('div',{},keyedAdd(`${at}:location`,'장소',()=>{
        p.places.push(blankPlace(true,false));redraw(1,'packages.',`${at}.places.${p.places.length-1}.mode`,{preserveVisited:true});
      })));
  }
  function timeList(p,at) {
    const base=`/lesson/packages/${form.packages.indexOf(p)}/schedule`;
    const focusAfter=()=>{const pending=p.places.findIndex(l=>l.adding);return pending>=0?`${at}.places.${pending}.times`:addControl(`${at}:times`);};
    const removeSlot=(l,i)=>{
      const n=p.places.indexOf(l);
      // Remove only this interval's material link(s) and shift later indices.
      dropRow(`${base}/${n}/available_times`,i);l.times.splice(i,1);
      if(!l.times.length&&!l.adding){
        l.showTimes=false;
        if(!l.showLocation){dropRow(base,n);p.places.splice(n,1);}
      }
      redraw(1,'packages.',focusAfter());
    };
    const existing=p.places.flatMap((l,n)=>l.times.length?[fields.register(`${at}.places.${n}.times`,
      el('div',{class:'ed-time-group','data-schedule-row':String(n),'data-schedule-part':'times'},...l.times.map((slot,i)=>chip(slotText(slot),`${slotText(slot)} 삭제`,()=>removeSlot(l,i)))),[])]:[]);
    const index=p.places.findIndex(l=>l.adding);
    let editor=null;
    if(index>=0){
      const l=p.places[index];
      const live=el('span',{class:'ui-field__error','aria-live':'polite'});let timeTimer;
      const checkTime=()=>{clearTimeout(timeTimer);if(!live.isConnected)return;const {start,end}=l.adding??{};live.textContent=start&&end?slotError({...l.adding,start:TIDY.time(start),end:TIDY.time(end)},p.places.flatMap(x=>x.times))??'':'';};
      const day=el('select',{class:'ui-input','aria-label':'요일',on:{change:()=>{l.adding.day=day.value;changed();checkTime();}}},DAYS.map(([v,name])=>el('option',{value:v},name)));day.value=l.adding.day;
      const time=(key,label,hint)=>{const input=el('input',{class:'ui-input','aria-label':label,placeholder:hint,inputmode:'numeric',autocomplete:'off',on:{
        input:()=>{l.adding[key]=input.value;changed();clearTimeout(timeTimer);timeTimer=setTimeout(checkTime,450);},change:()=>{input.value=TIDY.time(input.value);l.adding[key]=input.value;changed();checkTime();},
        keydown:e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();put();}}
      }});input.value=l.adding[key];return input;};
      const put=()=>{
        for(const key of ['start','end'])l.adding[key]=TIDY.time(l.adding[key]);
        const problem=slotError(l.adding,p.places.flatMap(x=>x.times));
        if(problem){editor.querySelector('.ui-field__error').textContent=problem;return;}
        l.times.push(l.adding);l.adding=null;redraw(1,'packages.',focusAfter());
      };
      const cancel=()=>{l.adding=null;if(!l.showLocation&&!l.times.length){dropRow(base,index);p.places.splice(index,1);}redraw(1,'packages.',focusAfter());};
      const startTime=time('start','시작 시간','18:00'),endTime=time('end','끝나는 시간','21:00');
      editor=fields.register(`${at}.places.${index}.times`,el('div',{class:'ui-field','data-schedule-entry':'pending'},
        el('span',{class:'ed-time'},day,startTime,'~',endTime,button('추가',{grade:'tertiary',onClick:put}),button('취소',{grade:'tertiary',onClick:cancel})),live),[day,startTime,endTime]);
    }
    const addTime=()=>{
      // Reuse only a blank time-only placeholder; do not put new availability in an existing combined row.
      const blankIndex=p.places.findIndex(l=>!l.showLocation&&l.showTimes&&!l.times.length&&!l.adding);
      const l=blankIndex>=0?p.places[blankIndex]:blankPlace(false,true);
      if(blankIndex<0)p.places.push(l);
      l.adding={day:'MON',start:'',end:''};
      redraw(1,'packages.',`${at}.places.${p.places.indexOf(l)}.times`,{preserveVisited:true});
    };
    return el('div',{class:'ed-block',role:'group','aria-label':'가능 시간 목록','data-schedule-list':'times'},
      el('h3',{class:'ui-field__label'},'가능 시간'),
      el('div',{class:'ui-row ed-time-list'},...existing),
      editor??el('div',{},keyedAdd(`${at}:times`,'시간',addTime)));
  }
  function curriculum(p, at) {
    const base=`/lesson/packages/${form.packages.indexOf(p)}/curriculum`;
    if(!p.legacyCurriculum && !p.items.length && !p.stages.length && !p.classes.length) {
      const rounds=p.rounds;
      return [block('회차별 커리큘럼',...rounds.map((round,i)=>{
        const here=`${at}.rounds.${i}`,target=`${base}/classes/${i}`;
        return el('div',{class:'ed-block ed-curriculum-round'},
          el('div',{class:'ed-line'},el('strong',{},`${i+1}회차`),fields.text({path:here+'.title',label:`${i+1}회차 이름`,of:round,key:'title',hideLabel:true,placeholder:'회차 이름(선택)'}),
            (roundCount(p)===null||i>=roundCount(p))&&remove(`${i+1}회차 삭제`,()=>{dropRow(base+'/classes',i);rounds.splice(i,1);redraw(1,'packages.',rounds.length?`${at}.rounds.${Math.min(i,rounds.length-1)}.title`:`${at}.rounds`);})),
          ...round.stages.map((stage,j)=>el('div',{class:'ed-block ed-curriculum-stage'},
            el('div',{class:'ed-line'},el('span',{class:'ed-curriculum-item-index'},`단계 ${j+1}`),
              fields.text({path:`${here}.stages.${j}.title`,label:`${i+1}회차 단계 ${j+1} 이름`,of:stage,key:'title',hideLabel:true,placeholder:'학습 단계 이름'}),
              fields.text({path:`${here}.stages.${j}.description`,label:`${i+1}회차 단계 ${j+1} 설명`,of:stage,key:'description',hideLabel:true,placeholder:'학습 내용'}),
              remove(`${i+1}회차 단계 ${j+1} 삭제`,()=>{dropRow(target+'/stages',j);round.stages.splice(j,1);redraw(1,'packages.',here+'.title');})),
            materials.panel(`${target}/stages/${j}`,'curriculum_image',`단계 ${j+1} 이미지 (선택)`))),
          fields.register(here+'.stages',el('div',{},keyedAdd(here+'.stages.','단계',()=>{round.stages.push({title:'',description:''});redraw(1,'packages.',`${here}.stages.${round.stages.length-1}.title`,{preserveVisited:true});})),[]));
      }),fields.register(at+'.rounds',el('div',{},roundCount(p)===null&&keyedAdd(at+'.rounds.','회차',()=>{rounds.push({title:'',stages:[{title:'',description:''}]});redraw(1,'packages.',`${at}.rounds.${rounds.length-1}.stages.0.title`,{preserveVisited:true});})),[]))];
    }

    const group = (kind, name) => block(`커리큘럼 ${name}`, ...lines({ list: p[kind], at: `/lesson/packages/${form.packages.indexOf(p)}/curriculum/${kind}`, name, prefix: `${at}.${kind}.`, section: 1, blank: () => ({ title: '', items: [] }), first: 'title', keep: 0,fallback:()=>parts[1].body.querySelector(`[data-field="${at}.items"] button`),
      read: (g, i, here) => [fields.text({ path: `${here}.title`, label: `${name} ${i + 1} 이름`, of: g, key: 'title', hideLabel: true, placeholder: `예: ${name === '단계' ? '기초' : '1회차'}` }),
        (() => {
          const group=el('div',{class:'ed-curriculum-links',role:'group','aria-label':`${name} ${i + 1}에 넣을 항목`},
            el('span',{class:'ui-field__label'},'연결할 커리큘럼 항목'),
            el('div',{class:'ui-row'},...p.items.map((item,n)=>{
              const label=`항목 ${n+1}`, title=item.title.trim();
              const box=el('input',{type:'checkbox','aria-label':title?`${label}: ${title}`:label,on:{change:()=>{
                g.items=box.checked?[...g.items,n].sort((a,b)=>a-b):g.items.filter(x=>x!==n);changed();
              }}});
              box.checked=g.items.includes(n);
              return el('label',{class:'ed-curriculum-index',title:title||label},box,el('span',{},label));
            })));
          group.dataset.field=`${here}.items`;attachFieldHelp(group,`${here}.items`,{},[...group.querySelectorAll('input')]);
          return group;
        })()] }));
    const itemBase = `${base}/items`;
    return [el('div',{class:'ui-row'},button('회차 구조로 전환',{grade:'secondary',onClick:()=>{if(migrateLegacyCurriculum(p,links,form.packages.indexOf(p)))redraw(1,'packages.',`${at}.rounds`);else toast.show('겹치는 단계·회차 또는 자료 연결이 있어 기존 내용을 자동 변환할 수 없습니다.','error');}})),block('커리큘럼 항목', ...p.items.map((item, i) => el('div', { class: 'ed-block' }, el('div', { class: 'ed-line' }, el('span',{class:'ed-curriculum-item-index'},`항목 ${i+1}`), fields.text({ path: `${at}.items.${i}.title`, label: `항목 ${i + 1} 이름`, of: item, key: 'title', hideLabel: true, placeholder: '배울 내용' }), fields.text({ path: `${at}.items.${i}.description`, label: `항목 ${i + 1} 설명`, of: item, key: 'description', hideLabel: true, placeholder: '설명(선택)' }), remove(`항목 ${i + 1} 삭제`, () => { removeItem(p, i); dropRow(itemBase, i); redraw(1,'packages.',p.items.length?`${at}.items.${Math.min(i,p.items.length-1)}.title`:`${at}.items`); })), materials.panel(`${itemBase}/${i}`, 'curriculum_image', `항목 ${i + 1} 이미지 (선택)`))),
      fields.register(`${at}.items`, el('div', {}, add('항목', () => { p.items.push({ title: '', description: '' }); redraw(1, 'packages.', `${at}.items.${p.items.length - 1}.title`,{preserveVisited:true}); })), [])), (p.items.length > 0 || p.stages.length > 0) && group('stages', '단계'), (p.items.length > 0 || p.classes.length > 0) && group('classes', '회차')];
  }
  function multiChoices(path,label,of,key,choices,note='여러 항목을 선택할 수 있습니다. 이전 항목은 유지하고 삭제할 수 있습니다.') {
    const row=el('div',{class:'ui-row'});
    const presets=choices.map(value=>{
      const control=el('button',{type:'button',class:'ui-choice','aria-pressed':String(of[key].includes(value)),on:{click:()=>{
        of[key]=of[key].includes(value)?of[key].filter(v=>v!==value):[...of[key],value];
        control.setAttribute('aria-pressed',String(of[key].includes(value)));changed();
      }}},value);return control;
    });
    const extras=of[key].filter(v=>!choices.includes(v)).map(value=>{
      const control=chip(value,`${value} 삭제`,()=>{
        const next=control.nextElementSibling?.querySelector('button')??control.previousElementSibling?.querySelector('button')??presets.at(-1);
        of[key]=of[key].filter(x=>x!==value);control.remove();changed();focusNearby(next);
      });return control;
    });
    row.append(...presets,...extras);
    return fields.register(path,el('div',{class:'ui-field',role:'group','aria-label':label},el('span',{class:'ui-field__label'},label),row),presets,{label,note});
  }
  function pack(p, i) {
    const at = `packages.${i}`; syncRounds(p,links,i); const f = (key, label, more) => ({ path: `${at}.${key}`, label, of: p, key, ...more });
    const undecided = fields.check({ path:`${at}.undecided`, label: '미정', of: p, key: 'undecided', onPick: () => {fields.setDisabled(`${at}.count`,p.undecided,p.count,p.undecided?'미정':'');syncRounds(p,links,i);redraw(1,'packages.',at+'.count',{sameControl:true,preserveVisited:true});} }); const noMax = fields.check({ path:`${at}.noMax`, label: '제한 없음', of: p, key: 'noMax', onPick: () => fields.setDisabled(`${at}.max`,p.noMax,p.max,p.noMax?'제한 없음':'') });
    const countField=fields.text(f('count','총 횟수',{tidy:'number',unit:'회',disabled:p.undecided,placeholder:p.undecided?'미정':null,after:undecided}));
    countField.querySelector('input:not([type=checkbox])').addEventListener('change',()=>{if(syncRounds(p,links,i))redraw(1,'packages.',at+'.count',{sameControl:true,preserveVisited:true});else changed();});
    const isNew = JSON.stringify(p) === JSON.stringify(blankPackage());
    const section=el('section', { class: 'ui-card ed-pack', 'aria-label': `상품 ${i + 1}`,'data-package-index':String(i) }, el('div', { class: 'ui-row' }, el('h3',{tabindex:-1,'data-package-heading':''},`상품 ${i+1}`), el('span', { class: 'ui-push' }), (form.packages.length > 1 || !isNew) && remove(`상품 ${i + 1} 삭제`, () => askRemove(p, i), '상품 삭제')), ...fold(p, i, [
      subsection(p,'basic','상품 기본 정보', [fields.text(f('title','상품 이름',{placeholder:'예: 1:1 기초반'})), fields.text(f('description','상품 설명',{lines:3})), fields.text(f('audience','수강 대상',{placeholder:'예: 처음 배우는 분'})), multiChoices(`${at}.purposes`,'수강 목적',p,'purposes',PURPOSES),multiChoices(`${at}.levels`,'수강 수준',p,'levels',LEVELS),
        block('수강 인원',el('div',{class:'ed-people'},fields.text(f('min','최소 인원',{tidy:'number',unit:'명',hideLabel:true})),el('span',{'aria-hidden':'true'},'~'),fields.text(f('max','최대 인원',{tidy:'number',unit:'명',hideLabel:true,disabled:p.noMax,placeholder:p.noMax?'제한 없음':null})),noMax))]),
      subsection(p,'price','가격', [
        grid(2,fields.text(f('amount','금액',{tidy:'number',unit:'원'})),fields.choice(f('unit','금액 기준',{options:UNITS}))),
        grid(2,fields.choice(f('scope','가격 단위',{options:SCOPES})),fields.choice(f('tax','세금',{options:[[true,'포함'],[false,'별도']],empty:undefined}))),
        grid(2,fields.choice(f('classroomIncluded','강의실 제공 포함',{options:[[true,'포함'],[false,'별도']],empty:undefined})),fields.choice(f('materialsIncluded','재료 및 교재 비용',{options:[[true,'포함'],[false,'별도']],empty:undefined}))),
        fields.text(f('note','금액에 포함된 서비스 및 조건',{lines:2,placeholder:'예: 재료비 별도',note:'기존 조건 설명은 유지됩니다. 크몽용 작업 기간 및 수정 횟수는 아래 추가 조건에서 선택하여 입력합니다.'})),
      subsection(p,'kmong','크몽 추가 조건', [
        grid(2,fields.text(f('workDays','작업 기간',{tidy:'number',unit:'일',placeholder:'1~90'})),fields.text(f('revisionCount','수정 횟수',{tidy:'number',unit:'회',placeholder:'0~15'})))],false)]),
      subsection(p,'course','수업 구성', [
        grid(2,countField,fields.text(f('minutes','회당 시간',{tidy:'number',unit:'분'}))),
        ...curriculum(p,at), materials.legacyArea(`/lesson/packages/${i}/curriculum`,'기존 커리큘럼 자료'),
        fields.chips({path:`${at}.preparations`,label:'수업 준비 및 준비물',of:p,list:'preparations',name:'준비 내용'})]),
      subsection(p,'schedule','장소 및 일정', [
        scheduleList(p,at,'location'),scheduleList(p,at,'times')]),
      materials.legacyArea(`/lesson/packages/${i}`,'기존 상품 자료')]));
    packageNodes.set(section,p);return section;
  }
  const subsections=new WeakMap(),packageNodes=new WeakMap();
  function subsection(p,key,title,children,initiallyOpen=true) {
    let states=subsections.get(p); if(!states){states=new Map();subsections.set(p,states);}
    return el('details',{class:'ed-subsection','data-editor-subsection':key,open:states.get(key)??initiallyOpen,on:{toggle:(e)=>{if(e.target===e.currentTarget&&e.target.isConnected)states.set(key,e.target.open);}}},
      el('summary',{},el('h4',{},title)),el('div',{class:'ed-section__body'},...children));
  }
  /** 상품이 여럿이면 첫 상품만 펴 화면이 길어지지 않게 한다(RULE-ZON-07). 접힌 상품도 오류나 새로 더한 칸으로 옮길 때는 fields.focus가 편다. */
  const folds = new WeakMap();
  function fold(p, i, children) {
    const parts = children.flat(); if (form.packages.length < 2) return parts;
    return [el('details', { class: 'ed-more','data-editor-fold':'',open: folds.get(p) ?? i === 0, on: { toggle: (e) => { if (e.target === e.currentTarget&&e.target.isConnected) folds.set(p, e.target.open); } } }, el('summary', {}, `상품 ${i + 1} 입력 내용`, el('span', { class: 'ui-sub' }, ` ${p.title || '이름 없음'}`)), el('div', { class: 'ed-section__body' }, ...parts))];
  }
  function askRemove(p,i) {
    const anchorY=parts[1].body.querySelector(`[data-package-index="${i}"] button[aria-label="상품 ${i+1} 삭제"]`)?.getBoundingClientRect().top??null;
    const go=()=>{
      const moved=dropRow('/lesson/packages',i);form.packages.splice(i,1);if(!form.packages.length)form.packages.push(blankPackage());
      const removedLast=i>=form.packages.length;
      const next=Math.min(i,form.packages.length-1);
      redraw(1,'packages.',removedLast?addControl('package:add'):()=>{const node=parts[1].body.querySelector(`[data-package-index="${next}"]`);return node?.querySelector(':scope > details[data-editor-fold] > summary')??node?.querySelector('[data-package-heading]');},{anchorY});
      if(moved>0)toast.show(`삭제한 상품의 자료 연결 ${moved}개를 해제했습니다.`);
    };
    if(JSON.stringify(p)===JSON.stringify(blankPackage())){go();return;}
    openModal({title:`상품 ${i+1}을 지울까요?`,focusCancel:true,body:[el('p',{},`${p.title||'이름 없는 상품'}에 적은 내용을 편집 화면에서 지웁니다. 저장하기 전에는 저장본이 그대로 있습니다.`)],actions:[{label:'취소',grade:'secondary',cancel:true},{label:'상품 삭제',grade:'danger',onClick:m=>m.close('done')}],onClose:result=>{if(result==='done')go();}});
  }
  const dropRow = (list, i) => materials.dropRow(list, i);

  function keywords() {
    return multiChoices('lesson.keywords','검색 키워드',form.lesson,'keywords',KEYWORDS,'여러 키워드를 선택할 수 있습니다.');
  }
  function preparationGuide() {
    form.lesson.platformSource ??= {};
    const source=form.lesson.platformSource.kmong ??= {};
    source.common_preparation ??= '';
    source.service_process ??= '';
    return [fields.text({path:'lesson.platformSource.kmong.common_preparation',label:'수업 준비 안내',of:source,key:'common_preparation',lines:3}),
      el('details',{class:'ed-procedure-optional',open:Boolean(source.service_process)},el('summary',{},'서비스 제공 절차 직접 작성 (선택)'),
        fields.text({path:'lesson.platformSource.kmong.service_process',label:'서비스 제공 절차',of:source,key:'service_process',lines:3}))];
  }
  function importedKmong() {
    const source = form.lesson.platformSource?.kmong;
    if (!source || !Object.keys(source).some(key=>!['common_preparation','service_process'].includes(key))) return [];
    const location = source.common_location;
    const locationLabels = {offline:'오프라인',online:'온라인',negotiable:'주소 협의 가능'};
    return [block('크몽에서 불러온 공통 정보',
      el('p',{class:'ui-sub'},'상품별로 구분되지 않은 외부 등록물 공통 정보입니다. 상품별로 확인된 값은 해당 상품에 표시합니다.'),
      ...(source.common_curriculum ?? []).map((_,i) => fields.text({path:`lesson.platformSource.kmong.common_curriculum.${i}`,label:`공통 커리큘럼 ${i+1}`,of:source.common_curriculum,key:i,lines:3})),
      location && block('공통 장소 정보', ...(Object.entries(location).map(([key,value]) => el('p',{},`${locationLabels[key] ? locationLabels[key]+': '+(value?'예':'아니요') : ({region:'지역',detail:'상세 지역',address:'주소',online_meeting_place:'온라인 미팅 장소'}[key] ?? key)+': '+value}`)))),
      source.public_location?.length && block('공개 장소 정보', ...source.public_location.map(value=>el('p',{},value))),
      (location || source.public_location?.length) && el('p',{class:'ui-sub'},'등록물 공통 장소는 참고용입니다. 상품별 장소를 입력하면 준비 검사에서 해당 상품 값을 사용합니다.'))];
  }
  function subjectField() {
    // Native category labels observed 2026-12-30; other-platform music
    // subject choices (bass etc.) remain separately identified.
    const choices = ['랩','보컬','피아노','기타','드럼','바이올린','디제잉','그 외 악기',
      '미디','작곡','편곡','베이스','화성학','음향','믹싱','레코딩'];
    const old = form.lesson.subject;
    for(const name of PROMPIE_SERVICE_SUBJECTS)if(!name.endsWith(' 레슨')&&!choices.includes(name))choices.push(name);
    const options = choices.map(v=>[v,v]);
    if (old && !choices.includes(old)) options.push([old, old+' (기존 값 · 미확인)']);
    return fields.select({path:'lesson.subject',label:'레슨 주제 (카테고리)',of:form.lesson,key:'subject',options,none:'카테고리 주제 선택'});
  }
  const build = [
    () => [grid(2, fields.text({ path: 'lesson.title', label: '레슨 제목', of: form.lesson, key: 'title', counted: true }), fields.text({ path: 'lesson.summary', label: '한 줄 요약', of: form.lesson, key: 'summary', counted: true })), subjectField(), fields.text({ path: 'lesson.description', label: '상세 소개', of: form.lesson, key: 'description', counted: true, lines: 4 }), keywords(), ...preparationGuide(), ...importedKmong(), ...(form.lesson.platformSource?.prompie ? [el('p',{class:'ui-sub'},'프람피에서 확인한 원본 형식 자료는 수정할 수 없는 참고 정보로 함께 보존됩니다.')] : []), materials.panel('/lesson', 'cover_image', '대표 이미지(썸네일)'), materials.panel('/lesson', 'detail_image', '상세 이미지'), materials.panel('/lesson', 'intro_video', '소개 동영상'), materials.legacyArea('/lesson','기존 레슨 자료')],
    () => [...form.packages.map(pack), el('div',{},keyedAdd('package:add','상품',()=>{const addButton=addControl('package:add')();const anchorY=addButton?.getBoundingClientRect().top??null;const p=blankPackage();folds.set(p,true);form.packages.push(p);redraw(1,'packages.',`packages.${form.packages.length-1}.title`,{preserveVisited:true,anchorY});}))],
    () => [grid(2, fields.text({ path: 'profile.activity_name', label: '활동명', of: form.profile, key: 'activity_name' }), fields.text({ path: 'profile.summary', label: '강사 한 줄 소개', of: form.profile, key: 'summary' })),
      block('경력', el('datalist', { id: 'career-types' }, CAREERS.map((c) => el('option', { value: c }))), ...lines({ section: 2, list: form.credentials, name: '경력', prefix: 'credentials.', at: '/profile/credentials', blank: blankCredential, first: 'type', read: (c, i, at) => {
        const o = (key, label, more) => ({ path: `${at}.${key}`, label: `경력 ${i + 1} ${label}`, of: c, key, hideLabel: true, ...more }); const type = fields.text(o('type', '유형', { placeholder: '유형' })); type.querySelector('input').setAttribute('list', 'career-types');
        return [type, fields.text(o('description', '내용', { placeholder: '내용', lines: 2 })), el('div', { class: 'ed-period' }, fields.text(o('start', '시작 월', { tidy: 'month', placeholder: '2020-03' })), el('span', { 'aria-hidden': 'true' }, '~'), fields.text(o('end', '끝난 월', { tidy: 'month', placeholder: c.ongoing ? '진행 중' : '2021-02', disabled: c.ongoing === true })), fields.check({ path:`${at}.ongoing`, label: '진행 중', of: c, key: 'ongoing', onPick: () => fields.setDisabled(`${at}.end`,c.ongoing===true,c.end,c.ongoing?'진행 중':'2021-02') }))]; } })),
      block('연락처', ...lines({ section: 2, list: form.contacts, name: '연락처', prefix: 'contacts.', at: '/profile/contacts', blank: blankContact, first: 'value', read: (c, i, at) => [el('span',{class:'ui-sub'},c.type==='FAX'?'기존 팩스 (유지·삭제 가능)':'전화'), fields.text({ path: `${at}.value`, label: c.type==='FAX'?`기존 팩스 ${i+1} 번호`:`전화번호 ${i+1}`, of: c, key: 'value', hideLabel: true, placeholder: c.type==='FAX'?'기존 팩스 번호':'전화번호 입력' }), fields.check({ path:`${at}.public`, label: '플랫폼에 공개', of: c, key: 'public' })] })),
      fields.register('publicLinks',block('공개 링크',...lines({section:2,list:form.publicLinks,name:'공개 링크',prefix:'publicLinks.',at:'/profile/public_links',blank:blankPublicLink,first:'kind',keep:0,read:(link,i,at)=>[
        fields.select({path:`${at}.kind`,label:`공개 링크 ${i+1} 유형`,of:link,key:'kind',options:PUBLIC_LINKS,hideLabel:true}),
        fields.text({path:`${at}.url`,label:`공개 링크 ${i+1} 주소`,of:link,key:'url',hideLabel:true,placeholder:'https://...'})]})),[]),
      form.profile.originalSummary && form.profile.originalHeadline && form.profile.originalSummary !== form.profile.originalHeadline && el('p',{class:'ui-sub'},`기존 별도 한 줄 소개(보존): ${form.profile.originalHeadline}`), fields.text({ path: 'profile.description', label: '강사 설명', of: form.profile, key: 'description', lines: 3 }), materials.legacyArea('/profile','기존 강사 자료')],
    () => [block('자주 묻는 질문', ...lines({ section: 3, list: form.faq, name: 'FAQ', prefix: 'faq.', at: '/lesson/faq', blank: blankFaq, first: 'question', read: (q, i, at) => [fields.text({ path: `${at}.question`, label: `질문 ${i + 1}`, of: q, key: 'question', hideLabel: true, placeholder: '질문' }), fields.text({ path: `${at}.answer`, label: `답변 ${i + 1}`, of: q, key: 'answer', hideLabel: true, placeholder: '답변' })] })),
      fields.text({ path: 'lesson.notice', label: '공지', of: form.lesson, key: 'notice', placeholder: '예: 당일 취소는 어렵습니다' })],
  ];

  parts.forEach((p, i) => {
    p.body.append(...build[i]());
    // Native Tab focus can land beneath the sticky footer after inline help
    // is compacted. Let native focus settle, then use the existing scroll fence.
    p.element.addEventListener('focusin', e => {
      const node=e.target;
      if(!node.matches('input,select,textarea,button,summary'))return;
      requestAnimationFrame(()=>{if(document.activeElement===node&&node.isConnected)focusNearby(node);});
    });
  }); materials.draw(); count(); fields.update(liveErrors(readForm(form, links)));
  return {
    elements: [card, ...parts.map((p) => p.element)], materials, warnings:fields.warnings,
    read: () => readForm(form, links), progress: () => ({ ...countProgress(form), errors: liveErrors(readForm(form,links)).size }), focusField: fields.focus,
    openFiles() { materials.openFiles(); },
    /** 모든 오류를 보이고 화면에서 가장 위에 있는 칸으로 옮긴다. */
    showErrors(errors) { fields.showAll(errors); const first = parts.flatMap((p) => [...p.element.querySelectorAll('[data-field]')]).find((n) => errors.has(n.dataset.field)); if (first) fields.focus(first.dataset.field); },
  };
}
