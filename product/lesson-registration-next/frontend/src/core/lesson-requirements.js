// Verified local Reference generations: Kmong V15, Prompie V4, Soomgo V4 + 견적 V5 후보,
// Mule V2, HipHopPlaya V3, HipHopLE V3. These are input guidance, not
// proof of live write support. W01 remains authoritative for category,
// operation, linked originals, alternative sources and conditional controls.
const K='크몽', P='프람피', S='숨고(프로필 수정)', Q='숨고(견적)', M='뮬', H='힙합플레이야', L='힙합LE';
const rows = {
  'lesson.title': [[Q,'필수','SOOMGO-QUOTE-TITLE'],[K,'필수','KMONG-P07-F01'],[P,'조건부','PROMPIE-P18-F01'],[M,'필수','MULE-P04-F10'],[H,'필수','HIPHOPPLAYA-P05-F02'],[L,'필수','HIPHOPLE-P05-F01']],
  'lesson.subject': [[K,'필수','KMONG-P07-F02','KMONG-P07-F03'],[P,'필수','PROMPIE_SERVICE_V4'],[M,'조건부','MULE-P04-F01']],
  'lesson.keywords': [[K,'필수','KMONG-P08.4-F01'],[L,'필수','HIPHOPLE-P05-F04'],[H,'조건부','HIPHOPPLAYA-P05-F01'],[M,'조건부','MULE-P04-F01']],
  'lesson.description': [[Q,'필수','SOOMGO-QUOTE-DESCRIPTION'],[K,'필수','KMONG-P08.2-F01'],[P,'조건부','PROMPIE-P18-F10'],[M,'조건부','MULE-P04-F11'],[H,'조건부','HIPHOPPLAYA-P05-F03'],[L,'조건부','HIPHOPLE-P05-F02']],
  'lesson.summary': [[K,'조건부','KMONG-P08.5-F01','KMONG-P08.2-F06'],[P,'조건부','PROMPIE-P18-F10']],
  'lesson.platformSource.kmong.common_preparation': [[K,'필수','KMONG-P08.2-F07']],
  'lesson.platformSource.kmong.service_process': [[K,'조건부','KMONG-P08.2-F06']],
  'packages.*.title': [[K,'필수','KMONG-P08.3.1-F02'],[P,'조건부','PROMPIE-P18-F01']],
  'packages.*.description': [[K,'필수','KMONG-P08.3.1-F03'],[P,'조건부','PROMPIE-P18-F10']],
  'packages.*.audience': [[K,'필수','KMONG-P08.5-F01']],
  'packages.*.purposes': [[P,'필수','PROMPIE-P18-F02']],
  'packages.*.levels': [[P,'필수','PROMPIE-P18-F03']],
  'packages.*.min': [[K,'필수','KMONG-P08.2-F02'],[P,'필수','PROMPIE-P18-F06']],
  'packages.*.max': [[K,'필수','KMONG-P08.2-F02'],[P,'필수','PROMPIE-P18-F06']],
  'packages.*.amount': [[Q,'필수','SOOMGO-QUOTE-AMOUNT'],[K,'필수','KMONG-P08.3.1-F04'],[P,'필수','PROMPIE-P18-F08'],[L,'조건부','HIPHOPLE-P05.2-F02']],
  'packages.*.unit': [[Q,'필수','SOOMGO-QUOTE-UNIT'],[K,'필수','KMONG-P08.3.1-F04'],[P,'필수','PROMPIE-P18-F08']],
  'packages.*.tax': [[K,'필수','KMONG-P08.3.1-F04']],
  'packages.*.scope': [[K,'조건부','KMONG-P08.3.1-F04'],[P,'조건부','PROMPIE-P18-F08']],
  'packages.*.workDays': [[K,'필수','KMONG-P08.3.1-F05']],
  'packages.*.revisionCount': [[K,'필수','KMONG-P08.3.1-F06']],
  'packages.*.classroomIncluded': [[K,'필수','KMONG-P08.3.1-F10']],
  'packages.*.count': [[K,'필수','KMONG-P08.3.1-F08'],[P,'필수','PROMPIE-P18-F05']],
  'packages.*.minutes': [[K,'필수','KMONG-P08.3.1-F07'],[P,'필수','PROMPIE-P18-F07']],
  'packages.*.items': [[K,'필수','KMONG-P08.5-F02','KMONG-P08.5-F04','KMONG-P08.2-F06'],[P,'필수','PROMPIE-P18-F11','PROMPIE-P18-F12']],
  'packages.*.stages.*.title': [[P,'조건부','PROMPIE-P18-F11']],
  'packages.*.preparations': [[K,'조건부','KMONG-P08.2-F07']],
  'packages.*.places.*.mode': [[K,'필수','KMONG-P08.2.1-F01'],[P,'필수','PROMPIE-P18-F04']],
  'packages.*.places.*.online': [[K,'조건부','KMONG-P08.2.1-ONLINE-PLACE'],[P,'조건부','PROMPIE-P18-F04']],
  'packages.*.places.*.region': [[K,'조건부','KMONG-P08.2.1-F03','KMONG-P08.2.1-F04'],[P,'조건부','PROMPIE-P18-F04']],
  'packages.*.places.*.address': [[K,'조건부','KMONG-P08.2.1-F05'],[P,'조건부','PROMPIE-P18-F04']],
  'packages.*.places.*.negotiable': [[K,'조건부','KMONG-P08.2.1-F02']],
  'profile.activity_name': [[S,'필수','SOOMGO-P06.1-F01']],
  'profile.summary': [[S,'필수','SOOMGO-P06.1-F02']],
  'profile.description': [['프람피(전문가 소개 수정)','필수','PROMPIE-P13-F01']],
  'contacts.*.value': [[M,'조건부','MULE-P04-F05']],
  'material:cover_image': [[K,'필수','KMONG-P08.2-F03']],
};
export const FIELD_REQUIREMENTS=Object.freeze(rows);
export function requirementsFor(path) {
  return rows[path.replace(/\.\d+(?=\.|$)/g,'.*')]??[];
}
export function requirementText(path) {
  const items=requirementsFor(path);
  return ['필수','조건부'].map(kind=>{
    const names=items.filter(x=>x[1]===kind).map(x=>x[0]);
    return names.length?kind+': '+names.join(' · '):'';
  }).filter(Boolean).join(' / ');
}
