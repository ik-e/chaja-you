// W01 #3695/#3696 (2027-01-03 00:12 KST). Only structural metadata is retained;
// the lesson below is synthetic, not a copy of anyone's stored lesson.
export const kmongErrors=[
 ['KMONG-P07-F01','LENGTH_TOO_SHORT','/latest/lesson/title'],
 ['KMONG-P08.3.1-F01','MAPPING_UNCONFIRMED','/latest/lesson/packages[]'],
 ...['F01','F02','F03','F04','F05','F01-ONLINE'].map(s=>['KMONG-P08.2.1-'+s,'MAPPING_UNCONFIRMED','/latest/lesson/packages[]/schedule[]/location']),
 ['KMONG-P08.2-F01','LENGTH_TOO_SHORT','/latest/lesson/description'],
 ['KMONG-P08.2-F02','MAPPING_UNCONFIRMED',null],
 ['KMONG-P08.2-F07','MAPPING_UNCONFIRMED','/latest/lesson/platform_source/kmong/common_preparation'],
 ['KMONG-P08.3.1-F04','MAPPING_UNCONFIRMED','/latest/lesson/packages[]/pricing'],
 ['KMONG-P08.3.1-F05','MAPPING_UNCONFIRMED',null],
 ['KMONG-P08.3.1-F06','MAPPING_UNCONFIRMED',null],
 ['KMONG-P08.3.1-F07','MAPPING_UNCONFIRMED','/latest/lesson/packages[]/pricing/minutes_per_class'],
 ['KMONG-P08.3.1-F08','MAPPING_UNCONFIRMED','/latest/lesson/packages[]/pricing/class_count'],
 ['KMONG-P08.3.1-F10','MAPPING_UNCONFIRMED','/latest/lesson/packages[]/pricing/classroom_included'],
 ['KMONG-P08.5-F01','MAPPING_UNCONFIRMED',null],
 ['KMONG-P08.5-F02','MAPPING_UNCONFIRMED',null],
 ['KMONG-EDIT-TITLE','LENGTH_TOO_SHORT','/latest/lesson/title'],
];
export const kmongMissing=[
 ...['F02','F03','F04'].map(s=>['KMONG-P07-'+s,'카테고리','/latest/lesson/subject']),
 ['KMONG-P08.4-F01','키워드','/latest/lesson/keywords'],
 ['KMONG-P08.5-F04','커리큘럼','/latest/lesson/packages'],
 ['KMONG-P08.2-F03','대표 이미지',null],
 ['KMONG-P08.2-F06','서비스 제공 절차','/latest/lesson/packages'],
 ['KMONG-P08.3.1-F02','상품 이름','/latest/lesson/packages[]/title'],
 ['KMONG-P08.3.1-F03','상품 설명','/latest/lesson/packages[]/description'],
];
