"""R05 설계의 독립 합성 모형. 제품 구현이나 기존 검증 코드의 재실행이 아니다."""
import argparse
import json
import subprocess

TARGET = '4a0cd5a3'
PATH = 'docs/artifacts/planning/lesson-registration-20261130/R05/TASK-074-execution-design-20261216.json'

def assess(send='NOT_SENT', owner=True, approved=True, exact=True, when='TRUE', same_effect=True, incident=False, partial=False, internal_conflict=False):
    # 이미 발생했을 수 있는 효과는 승인 재검사 결과와 별개로 조회만 허용한다.
    if send in ('SENT', 'UNKNOWN'):
        return 'PARTIAL_READBACK_ONLY' if partial else 'READBACK_ONLY'
    if not owner or not approved or not exact or incident or when == 'UNKNOWN':
        return 'HOLD_NO_WRITE'
    if when == 'FALSE':
        return 'SKIP_CONDITIONAL_STEP' if same_effect else 'REPREPARE'
    if internal_conflict:
        return 'HOLD_INTERNAL_ONLY'
    return 'EXISTING_GATE'

def run(repo):
    data = json.loads(subprocess.check_output(['git', '-C', repo, 'show', TARGET + ':' + PATH], text=True))
    nodes = {n['id'] for n in data['state']['nodes']}
    edges = data['state']['edges']
    reached = {data['state']['entry']}
    while True:
        update = reached | {e['to'] for e in edges if e['from'] in reached}
        if update == reached:
            break
        reached = update
    cases = [
        ('S01', {}, 'EXISTING_GATE'),
        ('S02', {'owner':False}, 'HOLD_NO_WRITE'),
        ('S03', {'approved':False}, 'HOLD_NO_WRITE'),
        ('S04', {'exact':False}, 'HOLD_NO_WRITE'),
        ('S05', {'when':'UNKNOWN'}, 'HOLD_NO_WRITE'),
        ('S06', {'when':'FALSE'}, 'SKIP_CONDITIONAL_STEP'),
        ('S07', {'when':'FALSE','same_effect':False}, 'REPREPARE'),
        ('S08', {'send':'UNKNOWN','approved':False}, 'READBACK_ONLY'),
        ('S09', {'send':'SENT','incident':True}, 'READBACK_ONLY'),
        ('S10', {'send':'SENT','partial':True}, 'PARTIAL_READBACK_ONLY'),
        ('S11', {'incident':True}, 'HOLD_NO_WRITE'),
        ('S12', {'internal_conflict':True}, 'HOLD_INTERNAL_ONLY'),
    ]
    results = [{'id':i, 'input':a, 'expected':e, 'actual':assess(**a), 'pass':assess(**a)==e} for i,a,e in cases]
    structural = {'nodes':len(nodes), 'edges':len(edges), 'invalid_endpoints':[e['id'] for e in edges if e['from'] not in nodes or e['to'] not in nodes], 'unreachable':sorted(nodes-reached), 'verify_to_dispatch':[e['id'] for e in edges if e['from']=='VERIFY' and e['to']=='DISPATCH']}
    return {'type':'독립 합성 모형 12건 및 대상 그래프 정적 검사 3건', 'implementation_verified':False, 'model_basis':'전송 불명/전송 후 읽기 전용, 정확 대상·승인·incident 관문, when 분기, 외부/내부 상태 분리', 'structural':structural, 'cases':results}

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--repo',required=True)
    args=parser.parse_args()
    try:
        result = run(args.repo)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        if not all(c['pass'] for c in result['cases']) or any(result['structural'][k] for k in ('invalid_endpoints', 'unreachable', 'verify_to_dispatch')):
            raise SystemExit(1)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit('검증 입력 조회 실패: '+str(error))
