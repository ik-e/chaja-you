#!/usr/bin/env python3
"""캡처한 PNG를 webp로 바꾸고 index.html을 만든다.
실행: python3 build.py <PNG 폴더(1440, 360, dark-1440, dark-360을 담은 곳)> <캡처한 커밋>
"""
import html, re, subprocess, sys
from pathlib import Path

SRC, COMMIT, HERE = Path(sys.argv[1]), sys.argv[2], Path(__file__).parent
# (장면 이름, 제목, 화면 번호, 설명, 새 화면 여부)
GROUPS = [
 ('처음 만나는 화면', '로그인하기 전과 처음 로그인했을 때', [
  ('온보딩(로그인 전)', '온보딩 메인', 'SCR-000', '로그인하지 않은 사람이 처음 보는 화면. 네 단계 절차를 설명합니다.', 0),
  ('온보딩(첫 사용)', '온보딩 (첫 사용)', 'SCR-000', '로그인했지만 레슨이 없을 때. 첫 레슨 작성이나 가져오기로 이어집니다.', 0),
  ('로그인', '로그인', 'SCR-070', 'Google 버튼은 시험용 대역입니다. 약관 주소를 받기 전에는 이렇게 링크 없이 보입니다.', 0),
  ('로그인(약관 링크)', '로그인 (약관 주소를 넣은 뒤)', 'SCR-070', '이용약관과 개인정보 처리방침이 새 창으로 열립니다. 주소는 예시이며 실제 주소는 R01이 정합니다.', 1),
  ('로그인 실패', '로그인 실패', 'SCR-070', '이유를 보여 주고 같은 화면에서 다시 시도합니다.', 0),
  ('로그아웃 확인 못 함', '로그아웃을 확인하지 못함', 'SCR-070', '로그인이 남아 있을 수 있음을 알리고 다시 로그아웃하게 합니다.', 0)]),
 ('레슨 작성', '레슨을 쓰고 저장하고 지울 때', [
  ('빈 레슨', '레슨이 없을 때', 'SCR-010', '새로 쓰거나 플랫폼에서 가져옵니다.', 0),
  ('레슨 목록', '레슨 목록', 'SCR-010', '360px에서는 목록과 편집이 따로 열립니다.', 0),
  ('진행 중인 업무 안내', '진행 중인 업무 안내', 'SCR-010', '끝나지 않은 업무를 목록 위에 보이고 이어서 하게 합니다. 이 탭에서 시작한 업무만 보입니다.', 1),
  ('새 레슨', '새 레슨', 'SCR-010', '빈 입력 화면과 작성 진행 막대.', 0),
  ('레슨 편집', '레슨 편집', 'SCR-010', '저장한 레슨을 연 기본 모습.', 0),
  ('모든 구역 펼침', '레슨 편집 (모든 구역 펼침)', 'SCR-010', '입력 항목 전체. 실제로는 필요한 구역만 펴서 씁니다.', 0),
  ('유튜브 주소 추가', '사진·자료와 유튜브 주소', 'SCR-015', '자료를 누르면 1440px는 오른쪽, 360px는 아래에서 미리보기가 열립니다.', 0),
  ('사진 사용처 고르기', '사진 사용처 고르기', 'SCR-017', '플랫폼 조건에 맞지 않으면 잠그고 이유를 보입니다. 확인하지 못한 조건으로는 막지 않습니다. 고른 값은 아직 저장되지 않습니다.', 1),
  ('영상 사용처 고르기', '영상 사용처 고르기', 'SCR-017', '유튜브 주소를 쓸 수 있는 곳만 고를 수 있습니다. 고른 값은 아직 저장되지 않습니다.', 1),
  ('임시저장본만 있음', '작성 중인 내용만 있을 때', 'SCR-010', '자동으로 열지 않고 어느 내용으로 시작할지 고르게 합니다.', 0),
  ('저장된 내용 가져오기', '저장된 내용 가져오기', 'SCR-010', '내가 작성한 내용과 플랫폼에 올린 내용을 나눠 보입니다.', 0),
  ('저장 충돌', '저장 충돌', 'SCR-013', '다른 곳에서 먼저 고쳤을 때. 고르기 전에는 저장하지 않습니다.', 0),
  ('저장 전 나가기', '저장하지 않고 나갈 때', 'SCR-014', '계속 편집, 임시저장, 버리기 가운데 고릅니다.', 0),
  ('삭제 확인', '레슨 삭제 확인', 'SCR-014', '플랫폼 등록물은 지워지지 않는다고 알립니다.', 0),
  ('삭제 거절', '레슨 삭제가 막혔을 때', 'SCR-014', '진행 중인 업무로 가는 링크를 보입니다.', 0),
  ('처리 여부 확인', '처리 여부 확인', 'SCR-029', '응답을 받지 못했을 때. 자동으로 다시 보내지 않습니다.', 0)]),
 ('플랫폼에 등록', '플랫폼을 고르고 승인하고 결과를 볼 때', [
  ('등록할 플랫폼 고르기', '등록할 플랫폼 고르기', 'SCR-020', '고를 수 없는 곳은 이유를 함께 보입니다.', 0),
  ('직접 등록용 작성안', '직접 등록용 작성안', 'SCR-023', '자동 등록을 할 수 없는 플랫폼에 복사해서 올립니다.', 0),
  ('확인하고 승인', '확인하고 승인', 'SCR-020', '올릴 내용과 효과를 모두 확인해야 승인할 수 있습니다.', 0),
  ('보완 필요', '보완이 필요할 때', 'SCR-020', '모자란 항목에서 해당 입력칸으로 바로 갑니다.', 0),
  ('자동 등록 불가', '사진·자료 때문에 자동 등록 불가', 'SCR-020', '지금 서버의 실제 동작입니다. 사진·자료를 연결한 레슨은 서버가 막습니다.', 0),
  ('사진·자료와 함께 승인', '사진·자료와 함께 승인 (서버가 허용한 뒤)', 'SCR-020', '지금은 볼 수 없는 화면입니다. 서버가 사진·자료 등록을 허용했다고 가정한 모의 결과입니다.', 1),
  ('수정 검토', '등록물 수정 승인', 'SCR-020', '마지막으로 확인한 값과 바꿀 값을 비교합니다.', 0),
  ('로그인 대기', '플랫폼 로그인 필요', 'SCR-020', '로그인할 플랫폼과 남은 시간을 보입니다.', 0),
  ('로그인 창', '플랫폼 로그인 창', 'SCR-024', '안쪽은 시험용 화면이고 실제 화면은 R05가 제공합니다. 휴대폰 폭에서는 화면 전체를 씁니다.', 1),
  ('실행 중', '실행 중', 'SCR-020', '끝나는 때를 모르므로 %를 표시하지 않습니다.', 0),
  ('승인 뒤 다시 보기', '승인한 내용 다시 보기', 'SCR-020', '승인한 뒤에는 읽기만 할 수 있습니다.', 0),
  ('결과(완료·불명)', '제출 결과 (완료·확인 필요)', 'SCR-020', '확인하지 못한 곳은 다시 등록하지 않고 조회하게 합니다.', 0),
  ('결과(시작 못 함)', '제출 결과 (시작 못 함·기록 실패)', 'SCR-020', '시작하지 못한 곳만 다시 준비할 수 있습니다.', 0)]),
 ('플랫폼 관리', '올린 등록물을 확인하고 가져오고 지울 때', [
  ('연결된 등록물', '연결된 등록물', 'SCR-030', '플랫폼 상태를 나누고 마지막으로 확인한 값을 보입니다.', 0),
  ('화면 여는 중', '화면을 여는 동안', 'SCR-030', '내용이 들어올 자리를 먼저 보입니다.', 0),
  ('조회 중', '등록물 조회 중', 'SCR-030', '이전에 확인한 값은 그대로 남깁니다.', 0),
  ('조회 로그인 대기', '조회에 로그인이 필요할 때', 'SCR-030', '같은 화면에서 로그인 창을 엽니다.', 0),
  ('조회 결과', '조회 결과', 'SCR-030', '가져올 등록물과 연결할 레슨을 고릅니다.', 0),
  ('불러오기 확인', '불러오기 확인', 'SCR-031', '기존 레슨에 연결할 때만 한 번 더 묻습니다.', 0),
  ('불러온 결과', '불러온 결과', 'SCR-030', '제목만 가져오므로 나머지는 레슨에서 채웁니다.', 0),
  ('외부 삭제 검토', '등록물 삭제 검토', 'SCR-020', '연결된 등록물이 하나뿐이면 레슨도 함께 삭제됩니다.', 0),
  ('외부 삭제 승인', '등록물 삭제 승인', 'SCR-027', '확인란을 눌러야 삭제할 수 있습니다.', 0)]),
 ('계정과 공통', '설정, 동의, 도움말', [
  ('계정', '계정', 'SCR-060', '화면 밝기, 로그인 정보 보관, 로그아웃, 탈퇴. 밝기는 이 브라우저에만 남습니다.', 1),
  ('계정(약관 링크)', '계정 (약관 주소를 넣은 뒤)', 'SCR-060', '약관과 개인정보 구역이 생깁니다. 주소는 예시입니다.', 1),
  ('보관 동의', '로그인 정보 보관 동의', 'SCR-061', '동의하지 않아도 등록할 수 있습니다.', 0),
  ('탈퇴', '계정 탈퇴', 'SCR-063', '되돌릴 수 없음을 알립니다.', 0),
  ('화면 가이드', '화면 가이드', 'SCR-016', '1440px는 오른쪽에 붙어 있고 360px는 아래에서 열립니다.', 0),
  ('강조색 바꾸기', '강조색 바꾸기', '공통', '기본은 진분홍이고 고른 색은 이 브라우저에만 남습니다.', 0)]),
]
TITLES = {s: (t, c, d) for _, _, rows in GROUPS for s, t, c, d, _ in rows}
DARK = re.search(r"const DARK = \[(.*?)\];", (HERE / 'capture.mjs').read_text()).group(1)
DARK = re.findall(r"'([^']+)'", DARK)
GROUPS.append(('어두운 화면', '계정에서 어둡게를 골랐을 때. 플랫폼과 Google이 그리는 부분은 그쪽 색으로 보입니다', [(s, *TITLES[s], 1) for s in DARK]))

slug = lambda name: re.sub(r'^-|-$', '', re.sub(r'[^가-힣0-9A-Za-z]+', '-', name))
used, n, nav, body, new = set(), 0, [], [], 0
for g, (title, sub, rows) in enumerate(GROUPS, 1):
    dark = title == '어두운 화면'; items = []
    for scene, name, code, text, fresh in rows:
        n += 1; num = f'{n:02d}'; new += fresh and not dark; figures = []
        for width in ('1440', '360'):
            png = SRC / (f'dark-{width}' if dark else width) / f'{slug(scene)}.png'; used.add(png)
            out = HERE / width / f'{num}.webp'; out.parent.mkdir(exist_ok=True)
            subprocess.run(['cwebp', '-quiet', '-q', '80', str(png), '-o', str(out)], check=True)
            w, h = (int(x) for x in re.findall(r'pixel(?:Width|Height): (\d+)', subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', str(png)], capture_output=True, text=True, check=True).stdout))
            figures.append(f'<figure class="w{width}"><figcaption>{width}px</figcaption><a href="{width}/{num}.webp" target="_blank" rel="noopener"><img src="{width}/{num}.webp" width="{w}" height="{h}" loading="lazy" alt="{html.escape(name)}{", 어두운 화면" if dark else ""}, {width}px 화면"></a></figure>')
        badge = '<em>새로 추가·변경</em> ' if fresh and not dark else ''
        items.append(f'<article id="s{num}"><h3><a href="#s{num}">{num}</a> {html.escape(name)} {badge}<small>{code}</small></h3><p>{html.escape(text)}</p><div class="pair">{"".join(figures)}</div></article>')
    nav.append(f'<a href="#g{g}">{title} <small>{len(rows)}</small></a>')
    body.append(f'<section id="g{g}"><h2>{title}</h2><p class="sub">{sub}</p>{"".join(items)}</section>')
spare = {p for d in ('1440', '360', 'dark-1440', 'dark-360') for p in (SRC / d).glob('*.png')} - used
if spare: sys.exit(f'목록에 없는 캡처: {sorted(p.name for p in spare)}')

old = (HERE.parent / 'impl-screens-20261223_v0.1/index.html').read_text()
style = old[old.index('<style>'):old.index('</style>')] + 'em{font-style:normal;font-size:12px;font-weight:600;color:#be1e5a;border:1px solid #be1e5a;border-radius:99px;padding:1px 8px;margin:0 2px}</style>'
light = n - len(DARK)
head = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>차자유 레슨 화면 모아 보기 v0.2</title><link rel="icon" href="data:,">{style}</head><body>
<header><h1>차자유 레슨 화면 모아 보기</h1><p class="sub">TASK-077에서 구현한 화면 {light}개를 넓은 화면(1440px)과 휴대폰 폭(360px)으로 캡처하고, 그 가운데 {len(DARK)}개는 어두운 화면도 함께 담았습니다. 이번에 추가하거나 바꾼 {new}개는 제목 옆에 표시했습니다. 내용은 모두 예시이고, 실제 Google과 플랫폼에는 연결하지 않았습니다. 그림을 누르면 원본이 열리고, 긴 화면은 칸 안에서 내려 볼 수 있습니다.</p>
<details><summary>문서 정보와 변경 이력</summary><table><tr><th>작성</th><td>R04, 2026-12-24</td></tr><tr><th>캡처한 코드</th><td>{COMMIT} (분기 r04/implementation-i7-20261224, main 미반영)</td></tr><tr><th>캡처 방법</th><td>Chrome과 모의 서버. 화면 높이를 내용만큼 늘렸으며 360px는 실제 휴대폰이 아니라 브라우저 폭입니다.</td></tr><tr><th>v0.2</th><td>2026-12-24 약관 링크, 사용처 고르기, 진행 중인 업무 안내, 사진·자료와 함께 승인, 화면 밝기, 휴대폰 폭 로그인 창을 더함</td></tr><tr><th>v0.1</th><td>2026-12-23 처음 작성(화면 44개)</td></tr></table></details></header>
'''
fieldset = re.search(r'<fieldset aria-label="볼 폭">.*?</fieldset>', old, re.S).group(0)
(HERE / 'index.html').write_text(f'{head}<nav class="bar" aria-label="화면 묶음"><div>{"".join(nav)}{fieldset}</div></nav>\n<main>{"".join(body)}</main></body></html>\n')
print(f'화면 {light}개, 어두운 화면 {len(DARK)}개, 추가·변경 {new}개')
