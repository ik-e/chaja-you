import json,os,pathlib,psutil,subprocess,sys,time,uuid,shutil,ctypes
root=pathlib.Path(__file__).parent; run='crash-'+uuid.uuid4().hex; profile=root/run/'chrome-profile'; profile.parent.mkdir(); ready=root/run/'ready.json'; stop=root/run/'stop'; worker=root/'browser_worker.py'; chrome=r'C:\Program Files\Google\Chrome\Application\chrome.exe'; py=sys.executable
worker.write_text('''import json,pathlib,sys,time\nfrom playwright.sync_api import sync_playwright\nrun=pathlib.Path(sys.argv[1]); profile=run/'chrome-profile'; ready=run/'ready.json'; stop=run/'stop'\nwith sync_playwright() as p:\n c=p.chromium.launch_persistent_context(str(profile),executable_path=r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",headless=True,args=["--disable-background-networking","--disable-component-update"])\n page=c.new_page(); c.add_cookies([{"name":"fixture_session","value":"SYNTHETIC_ONLY_CRASH_COOKIE","domain":"example.invalid","path":"/"}])\n ready.write_text(json.dumps({"executor_pid":__import__("os").getpid(),"context_pages":len(c.pages),"cookie_count":len(c.cookies())}))\n while not stop.exists(): time.sleep(.1)\n''',encoding='utf-8')
proc=subprocess.Popen([py,str(worker),str(root/run)],cwd=str(root),stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
deadline=time.time()+30
while time.time()<deadline and not ready.exists():
 if proc.poll() is not None: raise RuntimeError('worker exited before creating browser context')
 time.sleep(.1)
if not ready.exists(): raise TimeoutError('worker did not become ready')
details=json.loads(ready.read_text()); descendants=psutil.Process(proc.pid).children(recursive=True); browser=[{'pid':x.pid,'name':x.name()} for x in descendants]
# Kill the executor process via TerminateProcess. Do not send the graceful stop file.
handle=ctypes.windll.kernel32.OpenProcess(1,False,proc.pid)
if not handle: raise ctypes.WinError()
try:
 if not ctypes.windll.kernel32.TerminateProcess(handle,99): raise ctypes.WinError()
finally: ctypes.windll.kernel32.CloseHandle(handle)
try: proc.wait(timeout=10)
except subprocess.TimeoutExpired: raise RuntimeError('executor process survived forced termination')
time.sleep(2)
survivors=[]
for item in browser:
 try:
  p=psutil.Process(item['pid']); survivors.append({'pid':p.pid,'name':p.name(),'status':p.status()})
 except psutil.NoSuchProcess: pass
# Cleanup only process IDs captured as descendants of this dedicated test worker.
terminated=[]
for item in survivors:
 try: p=psutil.Process(item['pid']); p.kill(); terminated.append(item['pid'])
 except psutil.NoSuchProcess: pass
_,alive=psutil.wait_procs([psutil.Process(pid) for pid in terminated if psutil.pid_exists(pid)],timeout=10) if terminated else ([],[])
if alive: raise RuntimeError('isolated Chromium descendants could not be cleaned')
profile_exists=profile.exists(); cleanup_error=None
try: shutil.rmtree(root/run,ignore_errors=False)
except OSError as e: cleanup_error=type(e).__name__+': '+str(e)
result={'browser_version':'158.0.8127.108','executor_pid':proc.pid,'context_ready':details,'captured_descendants':browser,'executor_force_terminated':proc.poll() is not None,'browser_survivors_after_executor_kill':survivors,'explicitly_killed_test_descendant_pids':terminated,'profile_dir_existed_after_executor_kill':profile_exists,'test_profile_removed_after_cleanup':not (root/run).exists(),'profile_cleanup_error':cleanup_error,'scope':'Synthetic cookie; blank page; no site navigation or external effect.'}
out=root/'windows-executor-crash-probe.json';out.write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
