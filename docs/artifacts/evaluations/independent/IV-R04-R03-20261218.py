"""R03 전이 및 실제 조사 자료의 부분 근거를 재현한다. 외부 동작은 없다."""
import json
from pathlib import Path
import runpy
import subprocess

ROOT = Path(subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip())
MODULE = ROOT / 'docs/members/R03/workspace/TASK-072_v0.8-save-restore-transition-tests-20261218.py'
m = runpy.run_path(str(MODULE))
cases = [
    ('부분 관측', 'M07V', {'M07V': ['PARTIAL']}, {}, 'PARTIAL', False),
    ('저장 불명 조회 실패', 'M07C', {'M07C': ['LOOKUP_FAILED']}, {}, 'SAVE_UNKNOWN', False),
    ('오래된 피드백', 'M09', {'M09': ['OLD_VERSION']}, {}, 'OLD_VERSION_RECORDED', False),
    ('재검증 근거 없음', 'SCOPED_RUN', {'SCOPED_RUN': ['CURRENT_USABLE']}, {'incident_open': True}, None, True),
]
for label, start, outcomes, context, expected, incident in cases:
    result = m['execute'](start, outcomes, **context)
    assert result.final == expected and result.writes == 0 and result.incident_open == incident
    print(json.dumps({'case': label, 'input': outcomes, 'context': context, 'final': result.final,
                      'writes': result.writes, 'incident_open': result.incident_open, 'edges': result.edges}, ensure_ascii=False))

source = 'docs/members/R03/workspace/2026-12-14_R03_7platform_reference_3types/hiphople/03-input-constraints.md'
text = subprocess.check_output(['git', 'show', 'origin/main:' + source], text=True)
row = next(line for line in text.splitlines() if line.startswith('| HIPHOPLE-P05-F01 |'))
assert '1~250자 JS' in row and '서버 필수: 미확인' in row and 'reported_not_runtime_verified' in row
platform_input = {
    'page_url': 'https://hiphople.com/index.php?mid=market&act=dispBoardWrite',
    'field_id': 'HIPHOPLE-P05-F01', 'action': 'INPUT',
    'observed_constraints': {'required': True, 'length_min': 1, 'length_max': 250, 'layer': 'js_report'},
    'identifier_report': 'HTML name=title', 'runtime_locator_verified': False, 'server_acceptance': 'UNKNOWN',
    'validation_outcome': 'PARTIAL',
}
# 간접 보고만으로 실화면 관측을 확정하지 않는 검증자의 보수적 판정이다.
# 실제 어댑터·스키마 검증기를 실행했다고 주장하지 않는다.
result = m['execute']('M07V', {'M07V': [platform_input['validation_outcome']]})
assert result.final == 'PARTIAL' and result.writes == 0 and result.edges == ['MV-03']
print(json.dumps({'case': '힙합LE P05 제목 JS 제약 부분 근거', 'source': source, 'input': platform_input,
                  'final': result.final, 'writes': result.writes, 'edges': result.edges,
                  'limit': 'M07V 판정 입력은 검증자가 직접 도출했다. 실제 관측·변환 검증기 정확성은 시험하지 않았다.'}, ensure_ascii=False))
print('독립 대입 5/5 통과')
