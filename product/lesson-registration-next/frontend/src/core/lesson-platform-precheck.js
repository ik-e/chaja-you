import { blankForm, readForm } from './lesson-schema.js';
import { platformFormatWarnings } from './lesson-requirements.js';

const filled=v=>typeof v==='string'&&Boolean(v.trim());
const hasInt=v=>Number.isInteger(v);
const contentLength=v=>[...String(v??'').replace(/<[^>]*>/g,'')].length;
const list=v=>Array.isArray(v)?v:[];
const length=v=>[...String(v??'')].length;
const forbidden=v=>String(v??'').includes('<')||String(v??'').includes(String.fromCharCode(96));
const exactKSubject=new Set(['보컬','랩','피아노','기타','드럼','바이올린','디제잉','그 외 악기']);
const explicitBoard=new Set(['홍보','음악홍보','구인']);
const musicSubjects=new Set([...exactKSubject,'일렉기타','통기타','베이스','타악','악기','미디','작곡','편곡','화성학','음악이론','음악','믹싱','마스터링','녹음','프로듀싱','노래','발성','연주','음원제작']);
const legacyItems=(summary,label)=>{
  const prefix=label+': ',rows=String(summary??'').split('\n').filter(x=>x.startsWith(prefix));
  return rows.length===1?rows[0].slice(prefix.length).split(' | ').map(x=>x.trim()).filter(Boolean):[];
};
const legacyNumber=(note,re,lo,hi)=>{const matches=[...String(note??'').matchAll(re)].map(m=>Number(m[1]));return new Set(matches).size===1&&matches[0]>=lo&&matches[0]<=hi;};
const same=v=>new Set(v.map(x=>JSON.stringify(x))).size<=1;
const MIB=1024**2;

// Exact observed Prompie music service labels and aliases (prompie_service_catalog.py).
export const PROMPIE_SERVICE_SUBJECTS=new Set(['랩','보컬','피아노','건반','기타','통기타','일렉기타','베이스','드럼','바이올린','디제잉','작곡','편곡','작편곡','미디','화성학',...['디제잉','성악','클라리넷','색소폰','비올라','바순','하프','드럼','바이올린','콘트라베이스·더블베이스','우쿨렐레','기타','피아노·키보드','트롬본','오보에','플룻','호른','트럼펫','일렉 기타','첼로','판소리','거문고','가야금','해금','대금','장구','태평소','단소','피리','작곡·편곡','미디·컴퓨터작곡','보컬','랩','리코더','시창청음·화성','베이스 기타'].flatMap(x=>[x,x+' 레슨'])]);
const platformNames=['크몽','숨고','프람피','힙합플레이야'];
export const currentPrecheckPlatforms=(platforms,base,scope)=>new Map(platforms.filter(p=>platformNames.includes(p.name)&&(!scope||p.platform_id===scope)).filter(p=>{
  const operation=base?.applied?.some(a=>a.platform_id===p.platform_id)?'UPDATE':'CREATE';
  return p.operations?.[operation]==='supported'&&p.operations?.READ==='supported';
}).map(p=>[p.name,p]));

const nested=c=>list(c?.classes).length>0&&list(c.classes).every(g=>Array.isArray(g.stages));
const rowStages=c=>nested(c)?c.classes.flatMap((g,i)=>g.stages.map((s,j)=>({...s,parent:g.title,field:'rounds.'+i+'.stages.'+j}))):list(c?.items).map((s,j)=>({...s,field:'items.'+j}));
const teachingRows=c=>rowStages(c).map(x=>[x.parent,x.title,x.description].filter(filled).map(v=>v.trim()).join(' · ')).filter(Boolean);
const platformFormats={
  '크몽':{'lesson.title':'10~30자 · 특수문자 : + - # / . ( )','lesson.description':'100~20,000자','lesson.platformSource.kmong.common_preparation':'50~20,000자','lesson.platformSource.kmong.service_process':'50~20,000자','packages.*.title':'1~20자','packages.*.description':'1~60자','packages.*.minutes':'30~540분 · 15분 단위','packages.*.count':'1~50회','packages.*.workDays':'1~90일','packages.*.revisionCount':'0~15회','packages.*.tax':'세금 포함','packages.*.amount':'전체 금액 5,000~99,900,000원 · 1,000원 단위'},
  '숨고':{'lesson.title':'20자 이하','lesson.description':'1,000자 이하','packages.*.amount':'0 이상 정수','packages.*.unit':'전체 또는 시간당'},
  '프람피':{'packages.*.min':'1명 또는 2~4명','packages.*.minutes':'15/30/45/60/90/120/150/180/240/300분','packages.*.count':'1회 이상','packages.*.amount':'0 이상 정수','packages.*.purposes':'1개 선택','packages.*.levels':'초급·중급·고급 중 1개'},
};
export function precheckWarningText(row){
  const format=row.target==='숨고(프로필 수정)'?undefined:platformFormats[row.platform]?.[row.field.replace(/\.\d+(?=\.|$)/g,'.*')];
  const label=row.target??row.platform;
  if(row.kind==='required'&&format&&!/상품 [13]개| 상품 1개 선택|상품별 이름/.test(row.message))return label+' · 필수 · '+format;
  return label+' · '+(row.kind==='required'?'필수 · ':'')+row.message+(format&&!row.message.includes(format)?' · '+format:'');
}

// Advisory only. Assess verified requirements based on the common lesson
// input. Alternative sources are checked before reporting missing data;
// external observations and unverified mapping never become client blockers.
export function lessonPlatformPrecheck(form,links,platforms=[],base=null,scope=null,originalProfile=base?.latest?.profile??{}){
  const result=readForm(form,links),lesson=result.content?.lesson??{};
  const supported=currentPrecheckPlatforms(platforms,base,scope);
  const soomgoLinks=(base?.applied??[]).filter(a=>a.platform_id===supported.get('숨고')?.platform_id);
  const onlyLinkedProfile=soomgoLinks.length>0&&soomgoLinks.every(a=>/^https:\/\/soomgo\.com\/profile\/users\/[1-9][0-9]*(?:\?from=my_info_preview)?$/.test(a.url??''));
  const packages=form.packages.map((p,i)=>({i,p,canonical:readForm({...blankForm(),packages:[p]},[]).content?.lesson?.packages?.[0]})).filter(x=>x.canonical);
  const candidates=packages.length?packages:[{i:0,p:form.packages[0]??blankForm().packages[0],canonical:{}}];
  const out=[],keys=new Set();
  const warn=(platform,field,msg,kind='condition',target)=>{if(!supported.has(platform))return;const key=JSON.stringify([platform,field,msg]);if(keys.has(key))return;keys.add(key);out.push({platform,field,message:msg,kind,...(target?{target}:{})});};
  const require=(platform,field,valid,msg)=>{if(!valid&&(platform!=='크몽'||kmongCreate))warn(platform,field,msg,'required');};
  const format=(path,value)=>{for(const m of platformFormatWarnings(path,value)){
    const name=m.split(' ')[0];if(supported.has(name)&&!(name==='숨고'&&onlyLinkedProfile))warn(name,path,m.slice(name.length+1), 'condition',name==='숨고'?'숨고(견적)':undefined);
  }};
  format('lesson.title',form.lesson.title);format('lesson.description',form.lesson.description);
  const kmongCreate=supported.has('크몽')&&!base?.applied?.some(a=>a.platform_id===supported.get('크몽').platform_id);
  if(supported.has('크몽')){
    require('크몽','lesson.title',filled(lesson.title),'레슨 제목');
    require('크몽','lesson.keywords',filled(lesson.subject)||list(lesson.keywords).length>0,'레슨 주제 또는 키워드');
    const words=new Set(list(lesson.keywords).flatMap(k=>k.match(/[가-힣]+/g)??[]));
    const kw=list(lesson.keywords),leaf=String(kw[2]??'').replace(/ 레슨$/,'');
    const explicit=kw[0]==='취미 레슨'&&exactKSubject.has(leaf)&&kw[2]===leaf+' 레슨'&&kw[1]===(['랩','보컬'].includes(leaf)?'보컬·랩 레슨':'악기 레슨');
    const mapped=exactKSubject.has(lesson.subject)||explicit||[...exactKSubject].filter(x=>words.has(x)).length===1;
    if(kmongCreate&&!mapped)warn('크몽','lesson.subject',['미디','작곡','편곡','미디·작곡·편곡'].includes(lesson.subject)?'2단계 분류의 신규 등록 경로 확인 필요':'레퍼런스에서 정확히 확인된 음악 레슨 주제 선택');
    for(const k of list(lesson.keywords))if(length(k)>20||forbidden(k))warn('크몽','lesson.keywords','키워드마다 20자 이하, 사용할 수 없는 특수문자: 「<」「`」');

    require('크몽','lesson.description',filled(lesson.description),'상세 소개');
    if(filled(lesson.description)&&(contentLength(lesson.description)<100||contentLength(lesson.description)>20000||forbidden(lesson.description)))warn('크몽','lesson.description','상세 소개 100~20,000자, 사용할 수 없는 특수문자: 「<」「`」');
    require('크몽','packages',[1,3].includes(packages.length),'상품 1개 또는 3개');
    const common=lesson.platform_source?.kmong;
    const prep=filled(common?.common_preparation)?common.common_preparation:[...new Set(packages.flatMap(x=>list(x.canonical.preparations)))].join('\n');
    if(kmongCreate&&!filled(prep)&&!String(lesson.summary??'').includes('공통 수업 준비:'))warn('크몽','lesson.platformSource.kmong.common_preparation','수업 준비 안내');
    else if(filled(prep)&&(contentLength(prep)<50||contentLength(prep)>20000))warn('크몽','lesson.platformSource.kmong.common_preparation','수업 준비 안내 50~20,000자');
    const generated=packages.map(({canonical:p})=>{
      const lines=rowStages(p.curriculum).filter(x=>filled(x.title)||filled(x.parent)).map((x,j)=>`${j+1}. ${[x.parent,x.title].filter(filled).join(' · ')}${filled(x.description)?': '+x.description:''}`);
      return lines.length?`${p.title?p.title+' ':''}수업 진행 순서:\n${lines.join('\n')}`:'';
    }).filter(Boolean).join('\n\n');
    const process=filled(common?.service_process)?common.service_process:generated;
    if((filled(common?.service_process)||kmongCreate&&!String(lesson.summary??'').includes('서비스 제공 절차:'))&&(!filled(process)||contentLength(process)<50||contentLength(process)>20000||forbidden(process)))warn('크몽','lesson.platformSource.kmong.service_process','서비스 제공 절차 50~20,000자, 사용할 수 없는 특수문자: 「<」「`」','required');

    const covers=links.filter(m=>m.targets?.includes('/lesson')&&(m.purpose==='cover_image'||!m.purpose));
    require('크몽','material:cover_image',covers.length>=1,'대표 이미지 1~4장');
    if(covers.length>4)warn('크몽','material:cover_image','대표 이미지 최대 4장');
    const details=links.filter(m=>m.purpose==='detail_image'&&m.targets?.includes('/lesson'));
    if(details.length>9)warn('크몽','material:detail_image','상세 이미지 최대 9장');
    for(const m of covers)if((m.type&&!['image/png','image/jpeg'].includes(m.type))||(m.size&&m.size>5*MIB)||(m.width&&m.width<652)||(m.height&&m.height<488))warn('크몽','material:cover_image','PNG·JPEG, 장당 5MB 이하, 가로 652px·세로 488px 이상');
    for(const m of details)if((m.type&&!['image/png','image/jpeg','image/gif'].includes(m.type))||(m.width&&(m.width<652||m.width>2000))||(m.height&&m.height>3000))warn('크몽','material:detail_image','가로 652~2,000px, 세로 3,000px 이하 및 허용 이미지 형식');
    const videos=links.filter(m=>m.purpose==='intro_video'&&m.targets?.includes('/lesson'));
    if(videos.filter(m=>m.type==='video/mp4'||/\/materials\/[0-9a-f-]+$/i.test(m.url)).length>6||videos.reduce((n,m)=>n+(m.size??0),0)>500*MIB)warn('크몽','material:intro_video','MP4 최대 6개, 합계 500MB 이하');
    const curriculumMedia=links.filter(m=>m.purpose==='curriculum_image');
    for(const m of curriculumMedia)for(const target of list(m.targets)){
      const path='material:curriculum_image:'+target;
      if(curriculumMedia.filter(x=>x.targets?.includes(target)).length>1)warn('크몽',path,'커리큘럼 항목당 PNG·JPEG 1장');
      if(m.type&&!['image/png','image/jpeg'].includes(m.type))warn('크몽',path,'커리큘럼 항목당 PNG·JPEG 1장');
    }
    if(!videos.some(m=>m.type==='video/mp4'||/\/materials\/[0-9a-f-]+$/i.test(m.url))&&videos.some(m=>!m.type&&!/\/materials\/[0-9a-f-]+$/i.test(m.url)))warn('크몽','material:intro_video','영상 주소는 보관 가능하나 크몽 등록은 MP4 파일 필요');

    for(const {i,canonical:p} of candidates){
      const at=`packages.${i}.`,price=p.pricing??{},participants=p.participants??{},opts=p.platform_options?.kmong??{},note=price.note??'';
      require('크몽',at+'title',filled(p.title),'상품 이름');
      require('크몽',at+'description',filled(p.description),'상품 설명');
      if(filled(p.title)&&length(p.title)>20)warn('크몽',at+'title','상품 이름 1~20자');
      if(filled(p.description)&&length(p.description)>60)warn('크몽',at+'description','상품 설명 1~60자');
      if(hasInt(price.amount)&&filled(price.price_time_unit)){
        let total=BigInt(price.amount);
        if(price.price_time_unit==='PER_CLASS'||price.price_time_unit==='PER_HOUR')total=hasInt(price.class_count)&&price.class_count>0?total*BigInt(price.class_count):null;
        if(total!==null&&price.price_time_unit==='PER_HOUR')total=hasInt(price.minutes_per_class)&&total*BigInt(price.minutes_per_class)%60n===0n?total*BigInt(price.minutes_per_class)/60n:null;
        if(total===null||total<5000n||total>99900000n||total%1000n!==0n)warn('크몽',at+'amount','세금 포함 전체 금액 5,000~99,900,000원, 1,000원 단위');
      }

      require('크몽',at+'amount',hasInt(price.amount),'금액');
      require('크몽',at+'unit',filled(price.price_time_unit),'금액 기준');
      require('크몽',at+'tax',price.tax_included===true,'세금 포함 금액');
      require('크몽',at+'workDays',hasInt(opts.work_days)||legacyNumber(note,/(?:^|\s|·)작업 기간\s*(\d+)\s*일/g,1,90),'작업 기간');
      require('크몽',at+'revisionCount',hasInt(opts.revision_count)||legacyNumber(note,/(?:^|\s|·)수정\s*(\d+)\s*회/g,0,15),'수정 횟수');
      require('크몽',at+'minutes',hasInt(price.minutes_per_class),'회당 시간');
      require('크몽',at+'count',hasInt(price.class_count),'총 횟수');
      const loc=list(p.schedule).map(s=>s.location).filter(Boolean);
      const online=loc.length>0&&loc.every(l=>l.mode==='ONLINE');
      if(online&&price.classroom_included===true)warn('크몽',at+'classroomIncluded','온라인 수업은 강의실 비용 별도');
      if(!online)require('크몽',at+'classroomIncluded',typeof price.classroom_included==='boolean'||/강의실 (제공 포함|제공 미포함|제공 제외|미제공)/.test(note),'강의실 제공 포함 여부');
      if(hasInt(participants.min)&&participants.min===1&&participants.max!==1)warn('크몽',at+'max','개인 레슨은 최소·최대 1명, 그룹은 최소 2명');
      if(filled(participants.description)&&length(participants.description)>50)warn('크몽',at+'audience','대상자 1~50자');
      const items=rowStages(p.curriculum),groups=nested(p.curriculum)?[]:[...list(p.curriculum?.stages),...list(p.curriculum?.classes)];
      items.forEach((it,j)=>{
        const title=/^\d+회차$/.test(it.title)?it.title+' 수업 내용':it.title;
        const combined=[it.parent,...groups.filter(g=>list(g.item_indices).includes(j)).map(g=>g.title),title,it.description].filter(filled).map(v=>v.trim()).join(' · ');
        if(length(combined)<20||length(combined)>500||forbidden(combined))warn('크몽',at+it.field+'.description','커리큘럼 항목 이름·설명·단계 합계 20~500자, 사용할 수 없는 특수문자: 「<」「`」');
        if(filled(it.title)&&length(it.title)>50)warn('크몽',at+it.field+'.title','서비스 내용 항목 1~50자');
      });
      for(const [j,l] of (form.packages[i]?.places??[]).entries()){
        const prefix=at+'places.'+j+'.';
        if(l.showLocation&&l.mode==='IN_PERSON'){
          if(typeof l.negotiable!=='boolean')warn('크몽',prefix+'negotiable','주소 협의 가능 여부 선택','required');
          if(!filled(l.region))warn('크몽',prefix+'region','지역 및 상세 지역','required');
          if(l.negotiable===false&&(!filled(l.address)||l.visibility!=='FULL_ADDRESS'))warn('크몽',prefix+'address','협의하지 않는 경우 전체 주소 공개 필요','required');
        }
        if(list(l.times).some(t=>![t.start,t.end].every(v=>/^(?:[01][0-9]|2[0-3]):(?:00|30)$/.test(v))))warn('크몽',prefix+'times','00:00~23:30, 30분 단위');
      }

      require('크몽',at+'min',hasInt(participants.min)||legacyItems(lesson.summary,'제공 방식').some(v=>['개인레슨','그룹교육'].includes(v)),'최소 인원');
      require('크몽',at+'audience',filled(participants.description)||legacyItems(lesson.summary,'대상자').length>0,'수강 대상');
      require('크몽',at+(form.packages[i]?.legacyCurriculum?'items':'rounds'),rowStages(p.curriculum).length>0||list(common?.common_curriculum).length>0||String(lesson.summary??'').includes('공통 커리큘럼:'),'커리큘럼');
      require('크몽',at+'places.0.mode',list(p.schedule).some(s=>filled(s.location?.mode))||Boolean(common?.common_location||common?.public_location?.length)||String(lesson.summary??'').includes('공통 장소 정보:'),'수업 방식');
    }
    const ps=packages.map(x=>x.canonical),allParticipants=ps.map(p=>p.participants??{}),allLocations=ps.flatMap(p=>list(p.schedule).map(s=>s.location).filter(Boolean));
    if(allParticipants.length>1&&!allParticipants.every(p=>p.min===1&&p.max===1)&&!allParticipants.every(p=>hasInt(p.min)&&p.min>=2)&&allParticipants.some(p=>hasInt(p.min)))for(const {i} of packages)warn('크몽',`packages.${i}.min`,'모든 상품은 개인 또는 그룹으로 모집 형태 통일');
    if(['IN_PERSON','ONLINE'].some(mode=>!same(allLocations.filter(l=>l.mode===mode))))for(const {i} of packages)warn('크몽',`packages.${i}.places.0.mode`,'대면·온라인 각각 동일한 장소 조건 입력');
    if(!same(ps.map(p=>list(p.schedule).flatMap(s=>list(s.available_times)))))for(const {i} of packages){const p=form.packages[i];const j=p.places.findIndex(l=>l.times.length);warn('크몽',j<0?`packages.${i}.places.0.mode`:`packages.${i}.places.${j}.times`,'모든 상품의 가능 시간 통일');}
    const serviceItems=legacyItems(lesson.summary,'서비스 내용');
    const titles=serviceItems.length?serviceItems:[...new Set(ps.flatMap(p=>rowStages(p.curriculum).map(x=>x.title)).filter(filled))];
    if(kmongCreate&&!titles.length)warn('크몽',form.packages[0]?.legacyCurriculum?'packages.0.items':'packages.0.rounds','서비스 내용 항목 이름 필수','required');
    if(titles.length>4||titles.some(x=>length(x)>50))warn('크몽',form.packages[0]?.legacyCurriculum?'packages.0.items':'packages.0.rounds','변환되는 서비스 내용 최대 4개, 각 1~50자');
    const audienceValues=legacyItems(lesson.summary,'대상자').length?legacyItems(lesson.summary,'대상자'):[...new Set(ps.map(p=>p.participants?.description).filter(filled))];
    if(audienceValues.length>4||audienceValues.some(v=>length(v)>50))warn('크몽','packages.0.audience','대상자 최대 4개');
    for(const [i,f] of form.faq.entries()){if(filled(f.question)&&length(f.question)>255)warn('크몽','faq.'+i+'.question','FAQ 질문 255자 이하');if(filled(f.answer)&&length(f.answer)>255)warn('크몽','faq.'+i+'.answer','FAQ 답변 255자 이하');}
    if(form.faq.filter(f=>filled(f.question)).length>50)warn('크몽','faq.0.question','FAQ 최대 50개');
    const prepItems=[...new Set(ps.flatMap(p=>list(p.preparations)))];
    if(prepItems.length>4||prepItems.some(v=>length(v)>50))for(const {i,canonical:p} of packages)if(list(p.preparations).length&&(prepItems.length>4||p.preparations.some(v=>length(v)>50)))warn('크몽',`packages.${i}.preparations`,'준비물 최대 4개, 각 1~50자');
  }
  if(supported.has('숨고')){
    // Quote and profile are separate effects. Validate profile edits only;
    // untouched/absent profile fields do not make a quote invalid.
    const prior=[originalProfile.activity_name??'',originalProfile.summary??originalProfile.headline??'',originalProfile.description??''];
    for(const [i,key,max] of [[0,'activity_name',30],[1,'summary',80],[2,'description',null]]){
      const value=form.profile[key]??'';
      const length=[...value].length;
      if(value!==prior[i]&&(!filled(value)||(max===null?length<30:length>max)))warn('숨고','profile.'+key,max===null?'30자 이상':'1~'+max+'자','condition','숨고(프로필 수정)');
    }
    // Direct updates of an imported public profile use the historical
    // lesson.description slot, not the independent quote fields.
    if(onlyLinkedProfile){
      if(filled(lesson.description)&&[...lesson.description].length<30)warn('숨고','lesson.description','30자 이상','condition','숨고(프로필 수정)');
    }else{
    require('숨고','lesson.title',filled(lesson.title),'견적 제목');
    require('숨고','lesson.description',filled(lesson.description),'견적 설명');
    require('숨고','packages',packages.length===1,'견적 상품 1개');
    if(packages.length<=1){const {i,canonical:p}=candidates[0],price=p.pricing??{},at=`packages.${i}.`;
      require('숨고',at+'amount',hasInt(price.amount),'견적 금액');
      require('숨고',at+'unit',['TOTAL','PER_HOUR'].includes(price.price_time_unit),'전체 또는 시간당 금액 기준');
      const part=p.participants??{};
      if(price.price_group_scope&&!(part.min===1&&part.max===1&&part.max_unlimited!==true))warn('숨고',at+'scope','인원별 금액 기준은 1:1 수업에서만 변환 가능','condition','숨고(견적)');

    }
    }
  }
  if(supported.has('프람피')){
    const isCreate=!base?.applied?.some(a=>a.platform_id===supported.get('프람피').platform_id);
    if(isCreate&&!PROMPIE_SERVICE_SUBJECTS.has(String(lesson.subject??'').trim()))warn('프람피','lesson.subject','지원되는 음악 레슨 주제 1개 선택','required','프람피(서비스)');

    require('프람피','packages',packages.length===1,packages.length>1?'대행업무에서 등록할 상품 1개 선택':'레슨 상품 1개');
    if(packages.length<=1){const {i,canonical:p}=candidates[0],price=p.pricing??{},part=p.participants??{},at=`packages.${i}.`;
      require('프람피',at+'title',filled(p.title)||filled(lesson.title),'레슨 제목');
      const title=filled(p.title)?p.title:lesson.title;
      if(length(title)>20)warn('프람피',filled(p.title)?at+'title':'lesson.title','레슨 제목 20자 이하');

      require('프람피',at+'amount',hasInt(price.amount),'금액');
      require('프람피',at+'unit',filled(price.price_time_unit),'금액 기준');
      if(hasInt(price.amount)&&filled(price.price_time_unit)){
        const {amount,price_time_unit:unit,class_count:count,minutes_per_class:minutes}=price;
        let perClass=null;
        if(unit==='PER_CLASS')perClass=BigInt(amount);
        if(unit==='TOTAL'&&hasInt(count)&&count>0&&amount%count===0)perClass=BigInt(amount/count);
        if(unit==='PER_HOUR'&&hasInt(minutes)&&minutes>0&&BigInt(amount)*BigInt(minutes)%60n===0n)perClass=BigInt(amount)*BigInt(minutes)/60n;
        if(perClass===null||perClass>9999999999n)warn('프람피',at+'amount','회당 정수 금액으로 환산 가능, 최대 10자리','condition','프람피(커리큘럼)');
      }

      require('프람피',at+'count',hasInt(price.class_count),'총 횟수');
      require('프람피',at+'minutes',[15,30,45,60,90,120,150,180,240,300].includes(price.minutes_per_class),'회당 시간 (15/30/45/60/90/120/150/180/240/300분)');
      require('프람피',at+'min',(part.min===1&&part.max===1)||(part.min===2&&part.max===4),'수강 인원: 1명 또는 2~4명');
      const prose=[p.description,part.description,...rowStages(p.curriculum).flatMap(x=>[x.title,x.description])].filter(filled).join(' ');
      const purposes=['취미','입시','자격증','취업','이직','실력 향상','실력향상','대회','공연'];
      const levels=[['초급','입문','초보','기초'],['중급'],['고급','전문가','상급']];
      require('프람피',at+'purposes',part.purposes?part.purposes.length===1&&purposes.includes(part.purposes[0]):purposes.filter(v=>prose.includes(v)).length===1,'수강 목적 하나');
      require('프람피',at+'levels',part.levels?part.levels.length===1&&['초급','중급','고급'].includes(part.levels[0]):levels.filter(g=>g.some(v=>prose.includes(v))).length===1,'수강 수준 하나');
      require('프람피',at+'places.0.mode',list(p.schedule).some(s=>filled(s.location?.mode)),'수업 장소');
      const places=(form.packages[i]?.places??[]).map((place,j)=>({place,j})).filter(x=>x.place.showLocation&&filled(x.place.mode));
      if(new Set(places.map(x=>x.place.mode)).size>1)for(const {j} of places)warn('프람피',at+'places.'+j+'.mode','수업 장소는 동일한 방식으로 입력','condition','프람피(커리큘럼)');
      for(const {place:l,j} of places){
        const prefix=at+'places.'+j+'.';
        if(l.mode==='ONLINE'&&(!filled(l.online)||/http/i.test(l.online)||new Set(places.filter(x=>x.place.mode==='ONLINE').map(x=>x.place.online)).size>1))warn('프람피',prefix+'online','동일한 온라인 수업 서비스 이름 (주소 제외)','condition','프람피(커리큘럼)');
        if(l.mode==='ONLINE'&&filled(l.online)&&length('온라인 · '+l.online.trim())>20)warn('프람피',prefix+'online','변환된 수업 장소 20자 이하');
        if(l.mode==='IN_PERSON'){
          if(filled(l.region)&&length('대면 · '+l.region.trim())>20)warn('프람피',prefix+'region','변환된 수업 장소 20자 이하');
          if(l.visibility!=='REGION_ONLY')warn('프람피',prefix+'visibility','지역까지만 공개','condition','프람피(커리큘럼)');
          if(!filled(l.region)||new Set(places.filter(x=>x.place.mode==='IN_PERSON').map(x=>x.place.region)).size>1)warn('프람피',prefix+'region','동일한 수업 지역 입력','condition','프람피(커리큘럼)');
        }
      }
      if(!lesson.platform_source?.prompie&&!String(lesson.summary??'').startsWith('Prompie fields: ')){
        const rendered=[],add=(label,value)=>{if(filled(value))rendered.push(label+': '+value.trim());};
        add('패키지 소개',p.description);
        const lines=nested(p.curriculum)?teachingRows(p.curriculum):['items','stages','classes'].flatMap(k=>list(p.curriculum?.[k]).map(row=>[row.title,row.description].filter(filled).map(v=>v.trim()).join(' · '))).filter(Boolean);
        if(lines.length)rendered.push('커리큘럼: '+lines.join(' / '));
        add('수강 대상',part.description);
        const week={MON:'월',TUE:'화',WED:'수',THU:'목',FRI:'금',SAT:'토',SUN:'일'};
        for(const row of list(p.schedule)){
          const pieces=list(row.available_times).map(t=>`${week[t.day]} ${t.start}~${t.end}`);
          if(row.location?.mode==='ONLINE'&&filled(row.location.online_meeting_place))pieces.push('온라인 '+row.location.online_meeting_place.trim());
          if(row.location?.mode==='IN_PERSON'&&row.location.address_visibility==='REGION_ONLY'&&filled(row.location.region))pieces.push('대면 '+row.location.region.trim());
          const timeCount=list(row.available_times).length;
          if(pieces.length)rendered.push('일정: '+pieces.slice(0,timeCount).join(' / ')+(pieces.length>timeCount?(timeCount?' · ':'')+pieces.at(-1):''));
        }
        if(hasInt(price.amount)&&['TOTAL','PER_CLASS','PER_HOUR'].includes(price.price_time_unit)){
          const labels={TOTAL:'총액',PER_CLASS:'회당',PER_HOUR:'시간당'},pieces=[labels[price.price_time_unit]+' '+price.amount.toLocaleString('en-US')+'원'];
          if(hasInt(price.minutes_per_class))pieces.push('회당 '+price.minutes_per_class+'분');
          if(hasInt(price.class_count))pieces.push('총 '+price.class_count+'회');
          if(typeof price.tax_included==='boolean')pieces.push(price.tax_included?'부가세 포함':'부가세 별도');
          rendered.push('가격: '+pieces.join(' · '));
        }
        if(list(p.preparations).length)rendered.push('준비물: '+p.preparations.map(x=>x.trim()).join(' / '));
        if(!rendered.length||length(rendered.join('\n'))>10000)warn('프람피',at+'description','상품 소개·커리큘럼·수강 대상·일정·가격·준비물 합성 전체 1~10,000자');
      }
      if(!form.packages[i]?.legacyCurriculum&&(form.packages[i].rounds?.length||!form.packages[i].items.length)){
        const rows=rowStages(p.curriculum);
        if(rows.length<1||rows.length>10)warn('프람피',at+'rounds','단계 1~10개','required','프람피(커리큘럼)');
        for(const row of rows){
          if(!filled(row.title)||length(row.title)>50)warn('프람피',at+row.field+'.title','단계 제목 1~50자','condition','프람피(커리큘럼)');
          if(!filled(row.description)||length(row.description)>1000)warn('프람피',at+row.field+'.description','단계 설명 1~1,000자','condition','프람피(커리큘럼)');
        }
      }else{
      const raw=form.packages[i],items=raw.items,stages=raw.stages;
      const groups=stages.length?stages:raw.classes.length?[]:items.flatMap((item,j)=>filled(item.title)||filled(item.description)?[{title:item.title,items:[j]}]:[]);
      if(groups.length<1||groups.length>10)warn('프람피',at+'items','단계 1~10개 (단계가 없으면 항목별 전환, 회차만으로는 불가)','required','프람피(커리큘럼)');
      groups.forEach((g,j)=>{
        const titlePath=stages.length?at+'stages.'+j+'.title':at+'items.'+g.items[0]+'.title';
        if(!filled(g.title)||[...g.title].length>50)warn('프람피',titlePath,'단계 제목 1~50자','condition','프람피(커리큘럼)');
        if(!g.items.some(k=>filled(items[k]?.title)||filled(items[k]?.description)))warn('프람피',titlePath,'단계에 학습 항목 1개 이상 연결','condition','프람피(커리큘럼)');
        const ds=g.items.map(k=>items[k]?.description??'');
        for(const k of g.items)if(!filled(items[k]?.description))warn('프람피',at+'items.'+k+'.description','단계 설명 필수','condition','프람피(커리큘럼)');
        if([...ds.join('\n')].length>1000)for(const k of g.items)warn('프람피',at+'items.'+k+'.description','단계에 연결된 설명 합계 1,000자 이하','condition','프람피(커리큘럼)');
      });
      }

    }
  }
  if(supported.has('힙합플레이야')){
    require('힙합플레이야','lesson.title',filled(lesson.title),'게시물 제목');
    require('힙합플레이야','lesson.description',filled(lesson.description),'게시물 본문');
    const categories=new Set(list(lesson.keywords).filter(v=>explicitBoard.has(v.trim())));
    const title=lesson.title??'',desc=lesson.description??'';
    const titled=[...musicSubjects].filter(x=>!['랩','악기'].includes(x)).some(v=>title.includes(v))||/(?:^|\s)(?:랩|악기)(?:\s|레슨|수업|강의|클래스|과외|$)/.test(title);
    const intent=[lesson.subject,...list(lesson.keywords)].some(v=>musicSubjects.has(v))||titled;
    const lessonMarker=/레슨|수업|강의|클래스|과외|수강생|수강 신청|음악 교육/.test(title+' '+desc)||packages.some(({canonical:p})=>hasInt(p.pricing?.minutes_per_class)&&p.pricing.minutes_per_class>0);
    const conflict=/구인|구직|채용|강사 모집|직원 모집|음악홍보|음원 홍보|앨범 홍보|싱글 홍보|발매 홍보/.test(title);
    if(categories.size>1||(!categories.size&&(!intent||!lessonMarker||conflict)))warn('힙합플레이야','lesson.keywords','홍보·음악홍보·구인 중 분류가 명확하도록 입력');
    if(packages.length>1)for(const {i,canonical:p} of packages)require('힙합플레이야',`packages.${i}.title`,filled(p.title),'상품별 이름');

  }
  for(const {i,p} of packages){format(`packages.${i}.minutes`,p.minutes);format(`packages.${i}.count`,p.count);}
  return out.map(row=>row.target?row:row.platform==='숨고'?{...row,target:'숨고(견적)'}:row.platform==='프람피'?{...row,target:'프람피(커리큘럼)'}:row);
}
