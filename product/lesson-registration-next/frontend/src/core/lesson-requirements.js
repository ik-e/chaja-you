import { LESSON_IMAGE_FORMAT } from './file-upload.js';
// Verified local Reference generations: Kmong V15, Prompie V4, Soomgo V4 + 견적 V5 후보,
// Mule V2 reference retained but temporarily unsupported; HipHopPlaya V3. HipHopLE support discontinued. These are input guidance, not
// proof of live write support. W01 remains authoritative for category,
// operation, linked originals, alternative sources and conditional controls.
const K='크몽', P='프람피(커리큘럼)', PS='프람피(서비스)', PI='프람피(서비스 소개)', S='숨고(프로필 수정)', Q='숨고(견적)', M='뮬', H='힙합플레이야', HB='힙합플레이야(본문)', PB='프람피(커리큘럼 설명)', O='올리오(외부 등록 미지원)';
const rows = {
  'packages': [[K,'필수','KMONG-P08.3.1-F01'],[Q,'필수','SOOMGO-QUOTE-AMOUNT'],[P,'필수','PROMPIE-P18-F01']],
  'lesson.title': [[Q,'필수','SOOMGO-QUOTE-TITLE'],[K,'필수','KMONG-P07-F01','KMONG-EDIT-TITLE'],[P,'조건부','PROMPIE-P18-F01'],[M,'필수','MULE-P04-F10'],[H,'필수','HIPHOPPLAYA-P05-F02']],
  'lesson.subject': [[K,'조건부','KMONG-P07-F02','KMONG-P07-F03','KMONG-P07-F04'],[PS,'조건부','PROMPIE_SERVICE_V4','PROMPIE-P15-F01'],[H,'조건부','HIPHOPPLAYA-P05-F01'],[M,'조건부','MULE-P04-F01']],
  'lesson.keywords': [[K,'조건부','KMONG-P08.4-F01','KMONG-P07-F02','KMONG-P07-F03','KMONG-P07-F04'],[H,'조건부','HIPHOPPLAYA-P05-F01'],[M,'조건부','MULE-P04-F01']],
  'lesson.description': [[Q,'필수','SOOMGO-QUOTE-DESCRIPTION'],[K,'필수','KMONG-P08.2-F01'],[M,'조건부','MULE-P04-F11'],[H,'필수','HIPHOPPLAYA-P05-F03'],[PI,'선택','PROMPIE-P16-F01']],
  'lesson.summary': [[K,'조건부','KMONG-P08.5-F01','KMONG-P08.2-F06'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'lesson.notice': [[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'faq.*.question': [[K,'선택','KMONG-P08.4-F02'],[S,'조건부','SOOMGO-QNA-1..5'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'faq.*.answer': [[K,'선택','KMONG-P08.4-F03'],[S,'조건부','SOOMGO-QNA-1..5'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'lesson.platformSource.kmong.common_preparation': [[K,'필수','KMONG-P08.2-F07']],
  'lesson.platformSource.kmong.service_process': [[K,'조건부','KMONG-P08.2-F06']],
  'lesson.platformSource.kmong.common_curriculum.*': [[K,'조건부','KMONG-P08.5-F02','KMONG-P08.5-F04']],
  'packages.*.title': [[K,'필수','KMONG-P08.3.1-F02','KMONG-P08.3.1-F01'],[P,'조건부','PROMPIE-P18-F01'],[HB,'조건부','HIPHOPPLAYA-P05-F03']],
  'packages.*.description': [[K,'필수','KMONG-P08.3.1-F03'],[PB,'선택','PROMPIE-P18-F10'],[HB,'선택','HIPHOPPLAYA-P05-F03'],[PI,'선택','PROMPIE-P16-F01']],
  'packages.*.audience': [[K,'필수','KMONG-P08.5-F01'],[PB,'선택','PROMPIE-P18-F10'],[HB,'선택','HIPHOPPLAYA-P05-F03'],[PI,'선택','PROMPIE-P16-F01']],
  'packages.*.purposes': [[P,'필수','PROMPIE-P18-F02'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.levels': [[P,'필수','PROMPIE-P18-F03'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.min': [[K,'필수','KMONG-P08.2-F02'],[P,'필수','PROMPIE-P18-F06'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.max': [[K,'필수','KMONG-P08.2-F02'],[P,'필수','PROMPIE-P18-F06'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.amount': [[Q,'필수','SOOMGO-QUOTE-AMOUNT'],[K,'필수','KMONG-P08.3.1-F04'],[P,'필수','PROMPIE-P18-F08'],[HB,'선택','HIPHOPPLAYA-P05-F03'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.unit': [[Q,'필수','SOOMGO-QUOTE-UNIT'],[K,'필수','KMONG-P08.3.1-F04'],[P,'필수','PROMPIE-P18-F08'],[HB,'조건부','HIPHOPPLAYA-P05-F03'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.tax': [[K,'필수','KMONG-P08.3.1-F04'],[PB,'선택','PROMPIE-P18-F10'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.scope': [[Q,'조건부','SOOMGO-QUOTE-UNIT'],[K,'조건부','KMONG-P08.3.1-F04'],[P,'조건부','PROMPIE-P18-F08']],
  'packages.*.workDays': [[K,'필수','KMONG-P08.3.1-F05']],
  'packages.*.revisionCount': [[K,'필수','KMONG-P08.3.1-F06']],
  'packages.*.classroomIncluded': [[K,'조건부','KMONG-P08.3.1-F10'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.materialsIncluded': [[K,'선택','KMONG-P08.3.1-F09'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.places.*.times': [[K,'선택','KMONG-P08.5-F05','KMONG-P08.5-F06','KMONG-P08.5-F07'],[PB,'선택','PROMPIE-P18-F10'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.count': [[K,'필수','KMONG-P08.3.1-F08','KMONG-P08.3.1-F04'],[P,'필수','PROMPIE-P18-F05','PROMPIE-P18-F08'],[HB,'선택','HIPHOPPLAYA-P05-F03'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.minutes': [[K,'필수','KMONG-P08.3.1-F07','KMONG-P08.3.1-F04'],[P,'필수','PROMPIE-P18-F07','PROMPIE-P18-F08'],[HB,'선택','HIPHOPPLAYA-P05-F03'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.items': [[K,'필수','KMONG-P08.5-F02','KMONG-P08.5-F04','KMONG-P08.2-F06'],[P,'필수','PROMPIE-P18-F11','PROMPIE-P18-F12'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.rounds': [[K,'필수','KMONG-P08.5-F02','KMONG-P08.5-F04','KMONG-P08.2-F06'],[P,'필수','PROMPIE-P18-F11','PROMPIE-P18-F12'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.stages.*.title': [[K,'조건부','KMONG-P08.5-F04'],[P,'조건부','PROMPIE-P18-F11'],[PI,'선택','PROMPIE-P16-F01'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.stages.*.items': [[K,'조건부','KMONG-P08.5-F04'],[P,'조건부','PROMPIE-P18-F12']],
  'packages.*.items.*.description': [[P,'조건부','PROMPIE-P18-F12'],[K,'조건부','KMONG-P08.5-F04'],[HB,'선택','HIPHOPPLAYA-P05-F03'],[PI,'선택','PROMPIE-P16-F01'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.rounds.*.stages.*.description': [[P,'조건부','PROMPIE-P18-F12'],[K,'조건부','KMONG-P08.5-F04'],[HB,'선택','HIPHOPPLAYA-P05-F03'],[PI,'선택','PROMPIE-P16-F01'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.places.*.visibility': [[K,'조건부','KMONG-P08.2.1-F05'],[P,'조건부','PROMPIE-P18-F04'],[HB,'조건부','HIPHOPPLAYA-P05-F03']],
  'packages.*.preparations': [[K,'조건부','KMONG-P08.2-F07','KMONG-P08.5-F03'],[PB,'선택','PROMPIE-P18-F10'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.places.*.mode': [[K,'필수','KMONG-P08.2.1-F01','KMONG-P08.2.1-F01-ONLINE'],[P,'필수','PROMPIE-P18-F04'],[HB,'선택','HIPHOPPLAYA-P05-F03']],
  'packages.*.places.*.online': [[K,'조건부','KMONG-P08.2.1-ONLINE-PLACE'],[P,'조건부','PROMPIE-P18-F04'],[HB,'선택','HIPHOPPLAYA-P05-F03'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.places.*.region': [[K,'조건부','KMONG-P08.2.1-F03','KMONG-P08.2.1-F04'],[P,'조건부','PROMPIE-P18-F04'],[HB,'조건부','HIPHOPPLAYA-P05-F03'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.places.*.address': [[K,'조건부','KMONG-P08.2.1-F05']],
  'packages.*.places.*.negotiable': [[K,'조건부','KMONG-P08.2.1-F02']],
  'packages.*.note': [[K,'조건부','KMONG-P08.3.1-F05','KMONG-P08.3.1-F06','KMONG-P08.3.1-F10']],
  'packages.*.items.*.title': [[K,'필수','KMONG-P08.5-F02','KMONG-P08.5-F04'],[P,'조건부','PROMPIE-P18-F11'],[HB,'선택','HIPHOPPLAYA-P05-F03'],[PI,'선택','PROMPIE-P16-F01'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.rounds.*.stages.*.title': [[K,'필수','KMONG-P08.5-F02','KMONG-P08.5-F04'],[P,'조건부','PROMPIE-P18-F11'],[HB,'선택','HIPHOPPLAYA-P05-F03'],[PI,'선택','PROMPIE-P16-F01'],[PB,'조건부','PROMPIE-P18-F10']],
  'packages.*.classes.*.title': [[K,'조건부','KMONG-P08.5-F04'],[PB,'선택','PROMPIE-P18-F10'],[PI,'선택','PROMPIE-P16-F01']],
  'packages.*.rounds.*.title': [[K,'조건부','KMONG-P08.5-F04'],[PB,'선택','PROMPIE-P18-F10'],[PI,'선택','PROMPIE-P16-F01']],
  'packages.*.classes.*.items': [[K,'조건부','KMONG-P08.5-F04']],
  'packages.*.undecided': [[K,'조건부','KMONG-P08.3.1-F08'],[P,'조건부','PROMPIE-P18-F05']],
  'packages.*.noMax': [[K,'조건부','KMONG-P08.2-F02'],[P,'조건부','PROMPIE-P18-F06']],
  'credentials.*.type': [[O,'선택']],
  'credentials.*.description': [[O,'선택']],
  'credentials.*.start': [[O,'선택']],
  'credentials.*.end': [[O,'선택']],
  'credentials.*.ongoing': [[O,'선택']],
  'contacts.*.public': [[O,'선택']],
  'publicLinks': [[O,'선택']],
  'publicLinks.*.kind': [[O,'선택']],
  'publicLinks.*.url': [[O,'선택']],
  'material:video_url': [[O,'선택']],
  'profile.activity_name': [[S,'조건부','SOOMGO-P06.1-F01']],
  'profile.summary': [[S,'조건부','SOOMGO-P06.1-F02']],
  'profile.description': [[S,'조건부','SOOMGO-P06.2-F01']],
  'contacts.*.value': [[O,'선택'],[M,'조건부','MULE-P04-F05']],
  'material:cover_image': [[K,'필수','KMONG-P08.2-F03']],
  'material:detail_image': [[K,'선택','KMONG-P08.2-F04']],
  'material:intro_video': [[K,'선택','KMONG-P08.2-F05']],
  'material:curriculum_image': [['크몽','선택','KMONG-CURRICULUM-IMAGE']],
};
export const FIELD_REQUIREMENTS=Object.freeze(rows);
export function matchesReferenceId(pattern,id){
  if(pattern===id)return true;
  const range=pattern.match(/^(.*?)(\d+)\.\.(\d+)$/);
  if(!range||typeof id!=='string'||!id.startsWith(range[1]))return false;
  const suffix=id.slice(range[1].length);
  return /^\d+$/.test(suffix)&&Number(suffix)>=Number(range[2])&&Number(suffix)<=Number(range[3]);
}
export function referenceInputFields(fieldId){return Object.entries(rows).filter(([,entries])=>entries.some(e=>e.slice(2).some(id=>matchesReferenceId(id,fieldId)))).map(([field])=>field);}
export function requirementsFor(path) {
  return rows[path.replace(/\.\d+(?=\.|$)/g,'.*')]??[];
}
export function requirementText(path) {
  const items=requirementsFor(path).filter(x=>x[0]!==M);
  return ['필수','조건부','선택'].map(kind=>{
    const names=items.filter(x=>x[1]===kind).map(x=>x[0]);
    return names.length?kind+': '+names.join(' · '):'';
  }).filter(Boolean).join(' / ');
}

// These explain the common input contract; platform applicability is still the
// existing Reference-derived requirements above, never an invented mapping.
export const helpDescriptions = {
  'lesson.title':'수강생이 레슨을 알아볼 수 있는 제목을 입력합니다.',
  'lesson.summary':'레슨의 핵심 특징과 대상을 한 문장으로 소개합니다.',
  'lesson.subject':'레슨에서 실제로 가르치는 주제를 선택합니다.',
  'lesson.description':'모든 상품에 공통인 수업 특징, 대상, 강의 방식과 기대 효과를 설명합니다. 상품별 차이는 상품 설명에 적습니다.',
  'lesson.keywords':'레슨에 관련된 검색 키워드를 선택합니다.',
  'lesson.notice':'예약, 취소 등 수강생에게 미리 알릴 사항을 적습니다.',
  'lesson.platformSource.kmong.common_preparation':'수강생에게 공통으로 안내할 준비물과 사용법을 적습니다. 별도 안내가 없다면 상품별 준비 내용을 사용합니다.',
  'lesson.platformSource.kmong.service_process':'상담·예약·수업·피드백 등 실제 진행 순서를 적습니다. 별도 절차가 없다면 커리큘럼 학습 항목의 제목과 설명을 순서대로 사용합니다.',
  'lesson.platformSource.kmong.common_curriculum.*':'상품 공통으로 제공하는 커리큘럼 내용을 적습니다.',
  'packages.*.title':'이 상품의 레슨 방식과 구성을 알 수 있는 이름을 적습니다.',
  'packages.*.description':'이 상품에서만 제공하는 수업 내용과 범위를 적습니다. 공통 소개, 대상, 가격, 일정, 준비물은 각각의 입력란에 적습니다.',
  'packages.*.audience':'이 상품에 적합한 수강생의 경험, 필요 또는 상황을 적습니다. 모집 인원·목적·수준은 별도로 선택합니다.',
  'packages.*.purposes':'수강 목적에 해당하는 항목을 선택합니다.',
  'packages.*.levels':'수업이 대상으로 하는 수준을 선택합니다.',
  'packages.*.min':'수업에 필요한 최소 수강 인원을 입력합니다.',
  'packages.*.max':'수업이 수용할 수 있는 최대 수강 인원을 입력합니다.',
  'packages.*.amount':'선택한 금액 기준과 가격 단위에 맞는 원화 금액을 입력합니다.',
  'packages.*.unit':'금액이 전체 수강료인지, 회당 또는 시간당 가격인지 선택합니다.',
  'packages.*.scope':'개인 한 명 기준인지 그룹 전체 기준인지 선택합니다.',
  'packages.*.tax':'표시한 수강료에 세금이 포함되었는지 선택합니다.',
  'packages.*.classroomIncluded':'강의실 사용 비용이 수강료에 포함되는지 선택합니다.',
  'packages.*.materialsIncluded':'재료와 교재 비용의 포함 여부를 선택합니다.',
  'packages.*.note':'가격에 관한 추가 안내를 적습니다. 금액·세금·강의실·교재 포함 여부는 각각의 입력란을 사용합니다.',
  'packages.*.workDays':'크몽에서 사용할 작업 기간을 일 단위로 입력합니다.',
  'packages.*.revisionCount':'크몽에서 제공하는 수정 횟수를 입력합니다.',
  'packages.*.count':'전체 수업의 횟수를 입력합니다.',
  'packages.*.minutes':'한 회차 수업의 진행 시간을 분 단위로 입력합니다.',
  'packages.*.items':'수강생이 실제로 배울 내용을 항목별로 추가합니다.',
  'packages.*.rounds':'수강생이 실제로 배울 내용을 회차별로 추가합니다.',
  'packages.*.items.*.title':'한 학습 항목의 이름을 적습니다. 예: 발성 기초, 리듬 연습. 별도의 단계가 없으면 프람피 단계 제목으로 사용됩니다.',
  'packages.*.rounds.*.stages.*.title':'한 학습 단계의 이름을 적습니다. 예: 발성 기초, 리듬 연습. 별도의 단계가 없으면 프람피 단계 제목으로 사용됩니다.',
  'packages.*.items.*.description':'해당 항목에서 무엇을 배우고 연습하는지 적습니다. 같은 단계에 연결한 항목들의 설명이 결합됩니다.',
  'packages.*.rounds.*.stages.*.description':'해당 단계에서 무엇을 배우고 연습하는지 적습니다. 같은 단계에 연결한 단계들의 설명이 결합됩니다.',
  'packages.*.stages.*.title':'여러 학습 항목을 묶는 단계의 이름을 적습니다. 예: 기초 발성.',
  'packages.*.classes.*.title':'실제 수업 회차를 구분할 이름을 적습니다. 단계가 필요한 플랫폼에는 회차만으로 대체되지 않습니다.',
  'packages.*.rounds.*.title':'실제 수업 회차를 구분할 이름을 적습니다. 단계가 필요한 플랫폼에는 회차만으로 대체되지 않습니다.',
  'packages.*.stages.*.items':'이 단계에 포함할 학습 항목을 선택합니다.',
  'packages.*.classes.*.items':'이 회차에 포함할 학습 항목을 선택합니다.',
  'packages.*.undecided':'총 횟수를 아직 정하지 않은 경우 선택합니다.',
  'packages.*.noMax':'최대 수강 인원에 제한이 없는 경우 선택합니다.',
  'packages.*.preparations':'수강생이 준비할 내용이나 준비물을 추가합니다.',
  'packages.*.places.*.mode':'대면 또는 온라인 수업 중 실제 제공 방식을 선택합니다.',
  'packages.*.places.*.online':'온라인 수업에 사용할 공개 가능한 서비스 이름을 입력합니다.',
  'packages.*.places.*.region':'대면 수업 지역을 적습니다. 구·동 등 공개 가능한 지역까지만 입력하며 상세 주소는 별도 입력합니다.',
  'packages.*.places.*.visibility':'상세 주소를 외부에 공개할 범위를 선택합니다.',
  'packages.*.places.*.address':'공개 범위가 전체 주소일 때 사용할 실제 장소의 주소를 적습니다.',
  'packages.*.places.*.negotiable':'수업 장소를 수강생과 협의할 수 있는지 선택합니다.',
  'packages.*.places.*.times':'수강생이 선택할 수 있는 요일별 시간대를 추가합니다. 한 회차의 수업 시간과는 다릅니다.',
  'profile.activity_name':'수강생에게 공개할 강사의 활동명을 입력합니다.',
  'profile.summary':'강사 개인의 핵심 특징을 한 문장으로 적습니다. 레슨 한 줄 요약과는 별개입니다.',
  'profile.description':'강사 개인의 경력, 전문 분야, 수업 방식을 적습니다. 레슨 소개와 달리 계정의 공개 프로필에 반영되는 내용입니다.',
  'credentials.*.type':'경력의 유형을 입력합니다.',
  'credentials.*.description':'경력의 이름이나 구체적인 내용을 입력합니다.',
  'credentials.*.start':'경력을 시작한 연도와 월을 입력합니다.',
  'credentials.*.end':'경력이 끝난 연도와 월을 입력합니다.',
  'credentials.*.ongoing':'현재도 이어지는 경력인 경우 선택합니다.',
  'contacts.*.public':'연락처의 공개 여부를 저장합니다. 현재 지원 플랫폼에는 직접 반영되지 않습니다.',
  'contacts.*.value':'강사의 전화번호를 저장합니다. 현재 지원 플랫폼에는 직접 반영되지 않습니다.',
  'publicLinks':'강사의 홈페이지 또는 공개 채널 링크를 추가합니다.',
  'publicLinks.*.kind':'공개 링크의 유형을 선택합니다.',
  'publicLinks.*.url':'공개 가능한 HTTPS 링크 주소를 입력합니다.',
  'faq.*.question':'수강생이 자주 묻는 질문을 입력합니다.',
  'faq.*.answer':'질문에 대한 안내 답변을 작성합니다.',
  'material:cover_image':'레슨의 대표 이미지로 사용할 사진을 추가합니다.',
  'material:detail_image':'레슨의 내용을 자세히 설명하는 이미지를 추가합니다.',
  'material:intro_video':'레슨 또는 강사를 소개하는 MP4 영상 파일을 추가합니다. 영상 주소와 별도입니다.',
  'material:curriculum_image':'해당 커리큘럼 항목을 설명하는 이미지를 추가합니다.',
  'material:video_url':'공개 영상의 웹 주소를 추가합니다. MP4 파일과는 별도 자료이며 현재 외부 등록에는 사용되지 않습니다.',
};
export function fieldHelp(path) {
  const key=path.replace(/\.\d+(?=\.|$)/g,'.*');
  const description=helpDescriptions[key]??'';
  const direct=requirementText(path);
  const group=key.startsWith('packages.*.items.*.')?requirementText('packages.0.items'):'';
  return {
    description,
    format:formatHintFor(path),
    requirement:direct||(group?'커리큘럼 전체 기준: '+group:'사용처 미확인'),
  };
}


// Local format rules match readForm/slotError or an already observed
// platform-specific input condition. They never add a global required field.
const formatHints={
  'lesson.notice':'공지 문장',
  'lesson.platformSource.kmong.common_curriculum.*':'항목별 학습 내용',
  'packages.*.classes.*.title':'회차별 이름',
  'packages.*.rounds.*.title':'회차별 이름',
  'packages.*.places.*.region':'지역명 · 프람피: 모든 대면 장소 동일 지역, 대면 표시 포함 20자 이하',
  'packages.*.places.*.address':'상세 주소 · 크몽: 주소 비협의 시 전체 주소',
  'credentials.*.type':'경력 유형과 내용 함께 입력 (예: 공연, 교육)',
  'credentials.*.description':'경력 유형과 내용 함께 입력',

  'lesson.title':'공통 권장: 10~20자, 특수문자 : + - # / . ( )',
  'lesson.description':'공통 권장: 100~1,000자',
  'packages.*.amount':'0 이상의 정수 · 크몽: 전체 5,000~99,900,000원, 1,000원 단위 · 프람피: 회당 정수로 환산, 최대 10자리',
  'packages.*.min':'1명 이상 · 프람피: 1명 또는 2~4명',
  'packages.*.max':'최소 인원 이상 또는 제한 없음 · 프람피: 1명 또는 2~4명',
  'packages.*.count':'공통 권장: 1~50회 · 미정은 올리오에서 보관 가능',
  'packages.*.minutes':'1분 이상 · 크몽: 30~540분, 15분 단위 · 프람피: 15/30/45/60/90/120/150/180/240/300분',
  'packages.*.note':'가격 관련 문장 · 기존 크몽 기간·수정 횟수 기록은 전용 입력란을 우선 사용',
  'packages.*.workDays':'1~90일',
  'packages.*.revisionCount':'0~15회',
  'credentials.*.start':'연도-월 (예: 2020-03)',
  'credentials.*.end':'연도-월 (예: 2021-02)',
  'lesson.platformSource.kmong.common_preparation':'직접 작성 시 50~20,000자',
  'lesson.platformSource.kmong.service_process':'직접 작성 시 50~20,000자',
  'packages.*.title':'공통 권장: 1~20자',
  'packages.*.description':'공통 권장: 1~60자',
  'packages.*.audience':'크몽: 대상자 최대 4개, 각 1~50자',
  'material:video_url':'올리오: 공개 HTTPS 영상 주소',
  'material:cover_image':'올리오: '+LESSON_IMAGE_FORMAT+', 최대 4장',
  'material:detail_image':'올리오: '+LESSON_IMAGE_FORMAT+', 최대 9장',
  'material:curriculum_image':'올리오: '+LESSON_IMAGE_FORMAT+', 항목당 1장',
  'material:intro_video':'올리오: MP4, 최대 6개, 합계 500MB 이하',
  'packages.*.places.*.times':'요일 · HH:MM, 종료는 시작보다 늦게(24:00까지) · 크몽: 00:00~23:30, 30분 단위, 상품 간 동일',
  'lesson.subject':'카테고리 1개 선택 · 프람피 신규 서비스: 지원 음악 레슨 주제 1개',
  'lesson.keywords':'복수 선택 · 크몽: 키워드당 20자 이하, 사용할 수 없는 특수문자: 「<」「`」 · 힙합플레이야: 홍보·음악홍보·구인 분류 1개 또는 명확한 레슨 홍보',
  'lesson.summary':'한 문장',
  'packages.*.purposes':'복수 선택 가능 · 프람피: 취미·입시·자격증·취업·이직·실력 향상·대회·공연 중 1개',
  'packages.*.levels':'복수 선택 가능 · 프람피: 초급·중급·고급 중 1개',
  'packages.*.unit':'전체·1회·1시간 중 1개 · 숨고 견적: 전체 또는 1시간',
  'packages.*.scope':'1인·그룹 중 1개 · 숨고 견적: 정확히 1명 수업인 경우만 변환 가능',
  'packages.*.tax':'포함·별도 중 1개 · 크몽: 포함',
  'packages.*.classroomIncluded':'포함·별도 중 1개 · 크몽: 온라인은 별도',
  'packages.*.materialsIncluded':'포함·별도 중 1개',
  'packages.*.undecided':'체크 여부 · 크몽·프람피는 횟수 입력 필요',
  'packages.*.noMax':'체크 여부 · 프람피는 1명 또는 2~4명',
  'packages.*.stages.*.items':'항목 복수 선택 · 프람피: 1개 이상',
  'packages.*.classes.*.items':'항목 복수 선택',
  'packages.*.preparations':'항목별 자유 입력 · 중복 제외 · 크몽: 최대 4개, 각 1~50자',
  'packages.*.items':'배울 내용을 항목별 추가 · 프람피: 단계 1~10개, 단계 없으면 항목별 전환',
  'packages.*.rounds':'배울 내용을 회차별 추가 · 프람피: 단계 1~10개, 단계 없으면 회차별 전환',
  'packages.*.items.*.description':'크몽: 항목·단계 합성 문구 20~500자 · 프람피: 같은 단계에 연결된 설명 합계 1~1,000자',
  'packages.*.rounds.*.stages.*.description':'크몽: 단계·단계 합성 문구 20~500자 · 프람피: 같은 단계에 연결된 설명 합계 1~1,000자',
  'faq.*.question':'답변과 함께 입력 · 크몽: 255자 이하, 최대 50개 · 숨고: 기존 프로필의 고정 질문만',
  'faq.*.answer':'질문과 함께 입력 · 크몽: 255자 이하 · 숨고: 관측된 고정 질문 답변 1~500자',
  'packages.*.places.*.mode':'대면·온라인 중 1개',
  'packages.*.places.*.visibility':'숨김·지역까지만·전체 주소 중 1개 · 크몽: 주소 협의 안 할 때 전체 주소 · 프람피 대면: 지역까지만',
  'packages.*.places.*.negotiable':'협의 가능·협의 안 함 중 1개',
  'packages.*.places.*.online':'서비스 이름(예: Zoom) · 프람피: 모든 장소에 동일한 이름, 온라인 표시 포함 20자 이하',
  'packages.*.stages.*.title':'프람피: 1~50자',
  'packages.*.items.*.title':'프람피: 단계 없이 항목을 쓰면 1~50자',
  'packages.*.rounds.*.stages.*.title':'프람피: 단계 없이 단계을 쓰면 1~50자',
  'profile.activity_name':'숨고 프로필: 1~30자',
  'profile.summary':'숨고 프로필: 1~80자',
  'profile.description':'숨고 프로필: 30자 이상',
  'credentials.*.ongoing':'체크 여부',
  'contacts.*.public':'체크 여부',
  'contacts.*.value':'연락처 · 중복 제외',
  'publicLinks':'유형별 1개',
  'publicLinks.*.kind':'유형 1개 · 중복 제외',
  'publicLinks.*.url':'공개 HTTPS 주소',
};
export function formatHintFor(path){
  const key=path.replace(/\.\d+(?=\.|$)/g,'.*');
  return formatHints[key]??'';
}


// Conditional observations from Kmong V15 and Soomgo quote V5. These warnings
// are not errors in the common lesson schema, and must never block L01/L05.
export function platformFormatWarnings(path,value){
  if(typeof value!=='string'||!value.trim())return [];
  const k=path.replace(/\.\d+(?=\.|$)/g,'.*'),v=value.trim(),len=[...v].length;
  const out=[];
  if(k==='lesson.title'){
    if(len<10||len>30)out.push('크몽 제목: 10~30자');
    if([...v].some(c=>/[\p{P}\p{S}]/u.test(c)&&!':+-#/.()'.includes(c)))out.push('크몽 제목 특수문자: : + - # / . ( ) 만 허용');
    if(len>20)out.push('숨고 견적 제목: 최대 20자');
  }
  if(k==='lesson.description'&&len>1000)out.push('숨고 견적 설명: 최대 1,000자');
  if(k==='lesson.platformSource.kmong.common_preparation'&&len<50)out.push('크몽 수업 준비 안내: 50자 이상');
  if(k==='packages.*.minutes'&&/^\d[\d,]*$/.test(v)){
    const n=Number(v.replaceAll(',',''));
    if(n<30||n>540||n%15!==0)out.push('크몽 회당 시간: 30~540분, 15분 단위');
  }
  if(k==='packages.*.count'&&/^\d[\d,]*$/.test(v)&&Number(v.replaceAll(',',''))>50)out.push('크몽 수업 횟수: 최대 50회');
  return out;
}

// Editing uses the common format; the selection precheck alone reports
// independent provider constraints, without changing save eligibility.
export function inputFormatWarnings(path,value){
  if(path!=='lesson.title')return platformFormatWarnings(path,value);
  if(typeof value!=='string'||!value.trim())return [];
  const v=value.trim(),len=[...v].length,out=[];
  if(len<10||len>20)out.push('레슨 제목: 10~20자 권장');
  if([...v].some(c=>/[\p{P}\p{S}]/u.test(c)&&!':+-#/.()'.includes(c)))out.push('제목 특수문자: : + - # / . ( ) 권장');
  return out;
}
