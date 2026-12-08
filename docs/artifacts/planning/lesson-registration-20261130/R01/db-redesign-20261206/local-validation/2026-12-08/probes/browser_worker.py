import json,pathlib,sys,time
from playwright.sync_api import sync_playwright
run=pathlib.Path(sys.argv[1]); profile=run/'chrome-profile'; ready=run/'ready.json'; stop=run/'stop'
with sync_playwright() as p:
 c=p.chromium.launch_persistent_context(str(profile),executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",headless=True,args=["--disable-background-networking","--disable-component-update"])
 page=c.new_page(); c.add_cookies([{"name":"fixture_session","value":"SYNTHETIC_ONLY_CRASH_COOKIE","domain":"example.invalid","path":"/"}])
 ready.write_text(json.dumps({"executor_pid":__import__("os").getpid(),"context_pages":len(c.pages),"cookie_count":len(c.cookies())}))
 while not stop.exists(): time.sleep(.1)
