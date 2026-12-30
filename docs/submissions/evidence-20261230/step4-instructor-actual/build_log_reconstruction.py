"""Log reconstruction: synthetic illustration, NOT original browser capture."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json,subprocess
p=Path(r"C:\FIN\chaja-step4-preregister-20261230")
rows=json.loads((p/"healing-actual.json").read_text(encoding="utf8"))
good=next(x for x in rows if x["case_id"].endswith("native_confirmed") and x["pass"])
loss=next(x for x in rows if x["case_id"]==good["case_id"].replace("native_confirmed","native_lost_reply") and x["pass"])
def event(x,n):return next((e for e in x["events"] if e["event"]==n),{})
def label(x):
    return x["case_id"]+" | work:"+str(event(x,"api_result").get("work_id"))
def t(x,n):return f'{event(x,n).get("elapsed_seconds",0):.3f}s'
font=lambda size,b=False:ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf" if b else r"C:\Windows\Fonts\malgun.ttf",size)
def frame(stage,title,subtitle,left,right):
    im=Image.new("RGB",(1280,720),"#f7f8fb");d=ImageDraw.Draw(im)
    d.rectangle((0,0,1280,72),fill="#17233b");d.text((30,15),"차자유  |  Auto-Healing 실측 로그 재구성",font=font(29,True),fill="white");d.text((900,25),"합성 환경 • 원본 녹화 아님",font=font(18,True),fill="#d9e3ff")
    d.text((35,87),f"{stage}  {title}",font=font(35,True),fill="#17233b");d.text((36,145),subtitle,font=font(23),fill="#44516b")
    for x,head,lines,col in [(30,"A  정상 복구",left,"#047857"),(650,"B  저장 응답 유실",right,"#996515")]:
        d.rounded_rectangle((x,195,x+600,640),18,fill="white",outline="#ccd4df",width=2)
        d.text((x+22,215),head,font=font(30,True),fill=col)
        y=270
        for line in lines:
            d.text((x+22,y),line,font=font(23),fill="#17233b");y+=42
    d.text((35,665),"실제 모델 gpt-6-luna | 격리 FastAPI + Worker + 합성 HTML | 실제 플랫폼 쓰기 0",font=font(20),fill="#44516b")
    q=p/f"demo-{stage}.png";im.save(q);return q
slides=[
frame("01","같은 승인 데이터와 초기 조건","실제 모델 판단과 코드 저장을 분리한 두 고정 fixture",[label(good),"동일 레슨 제목 · 승인값","기존 Save 위치 없음","외부 효과 미발생 증명","저장 횟수: 0"],[label(loss),"동일 레슨 제목 · 승인값","기존 Save 위치 없음","외부 효과 미발생 증명","저장 횟수: 0"]),
frame("02","구조 변경 감지 → W03 후보","첫 claim의 효과 미도달을 확인한 뒤 후보 요청",[f'감지: {t(good,"t1_structure_detection")}','모델: observe → binding 후보','Worker: 후보 독립 검증','claim 1 → 2','모델이 직접 저장하지 않음'],[f'감지: {t(loss,"t1_structure_detection")}','모델: observe → binding 후보','Worker: 후보 독립 검증','claim 1 → 2','모델이 직접 저장하지 않음']),
frame("03","코드가 새 Save 위치에서 한 번 저장","승인된 값만 기록, 외부 쓰기 직접 실행 권한은 모델에 없음",[f'저장 시작: {t(good,"t3_native_save_start")}','fixture save counter = 1','추가 저장: 0',f'독립 조회: {t(good,"t4_worker_independent_readback")}'],[f'저장 시작: {t(loss,"t3_native_save_start")}','fixture save counter = 1','추가 저장: 0',f'독립 조회: {t(loss,"t4_worker_independent_readback")}']),
frame("04","응답 도착 여부에 따라 결과를 구분","Worker 관측 기록과 API 수신 증거는 같지 않음",[f'API 결과: {t(good,"api_result")}','CONFIRMED','저장값/재조회 일치','반영본 갱신 확인'],[f'응답 유실: {t(loss,"reply_lost_after_native_save")}','UNKNOWN','API 효과 확인 불충분','재저장 금지 · 외부 상태 확인 권고']),
frame("05","시험 결과의 범위","아래는 시연용 재구성이다. 실제 운영 UI 녹화는 별도 필요.",[f'{label(good)}','실제 모델 + 코드 fixture 성공','운영 실플랫폼 성공률 아님'],[f'{label(loss)}','실제 모델 + 코드 fixture 안전종료','UNKNOWN은 복구 성공 아님','실제 사용자는 등록물/편집 화면 확인'])]
listfile=p/"demo-concat.txt"
listfile.write_text("".join(f"file '{q.as_posix()}'\nduration 12\n" for q in slides)+f"file '{slides[-1].as_posix()}'\n",encoding="utf8")
subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i",str(listfile),"-vf","fps=24","-c:v","libx264","-pix_fmt","yuv420p",str(p/"healing-actual-log-reconstruction.mp4")],check=True)


