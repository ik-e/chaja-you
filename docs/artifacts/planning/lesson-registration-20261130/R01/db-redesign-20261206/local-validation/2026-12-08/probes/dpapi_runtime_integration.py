import json,threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from datetime import timezone
import win32api,win32security,ntsecuritycon
from playwright.sync_api import sync_playwright
from auth_store import WindowsDPAPI,FileStore,AuthStore
from runtime import Provider,Controller
from test_auth_store import NOW
from test_runtime import BrowserDB,b,l,r,STATE

class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  cookie=self.headers.get('Cookie','')
  self.server.fixture_cookie_seen=('fixture_session=SYNTHETIC_ONLY_123' in cookie)
  ident='fixture-user' if self.server.fixture_cookie_seen else ''
  body=f'<html><body><div id="fixture-account" data-account="{ident}">synthetic fixture</div></body></html>'.encode()
  self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def log_message(self,*args): pass

class DPAPIRuntimeTest(BrowserDB):
 @classmethod
 def setUpClass(cls):
  cls.pw=sync_playwright().start();cls.browser=cls.pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True,args=['--disable-background-networking','--disable-component-update','--host-resolver-rules=MAP example.invalid 127.0.0.1,EXCLUDE localhost','--no-proxy-server']);print('Chromium',cls.browser.version,flush=True)
 @classmethod
 def tearDownClass(cls): cls.browser.close();cls.pw.stop()
 def setUp(self):
  super().setUp()
  self.site=ThreadingHTTPServer(('127.0.0.1',0),Handler);self.site_thread=threading.Thread(target=self.site.serve_forever,daemon=True);self.site_thread.start();self.site_url=f'http://example.invalid:{self.site.server_port}/';self.addCleanup(self.stop_site)
  root=Path(self.tmp.name)/'dpapi-private';root.mkdir()
  token=win32security.OpenProcessToken(win32api.GetCurrentProcess(),win32security.TOKEN_QUERY);current=win32security.GetTokenInformation(token,win32security.TokenUser)[0]
  system=win32security.CreateWellKnownSid(win32security.WinLocalSystemSid,None);admins=win32security.CreateWellKnownSid(win32security.WinBuiltinAdministratorsSid,None);dacl=win32security.ACL();flags=win32security.OBJECT_INHERIT_ACE|win32security.CONTAINER_INHERIT_ACE
  for sid in (current,system,admins):dacl.AddAccessAllowedAceEx(win32security.ACL_REVISION,flags,ntsecuritycon.FILE_ALL_ACCESS,sid)
  win32security.SetNamedSecurityInfo(str(root),win32security.SE_FILE_OBJECT,win32security.DACL_SECURITY_INFORMATION|win32security.PROTECTED_DACL_SECURITY_INFORMATION,None,None,dacl,None)
  self.state={'cookies':[{'name':'fixture_session','value':'SYNTHETIC_ONLY_123','domain':'example.invalid','path':'/','expires':-1,'httpOnly':True,'secure':False,'sameSite':'Lax'}],'origins':[]}
  self.backend=FileStore(root,WindowsDPAPI());self.store=AuthStore(self.backend,self.store_guard,self.proof,lambda:NOW)
  with b.Tx(self.c):self.st=b.add(self.c,self.a,'START','CONFIRM_AUTH_PRESERVATION',{'platform_id':'PL01','decision_record_id':self.binding.retention_record_id,'location':'LOCAL'},[self.binding.retention_record_id])
  self.tag=self.store.save(self.binding,self.st,self.state);self.commit_save()
  self.p=Provider(self.browser);self.rt=Controller(self.p,self.store,self.resolve,self.authorize,self.verify_site,self.claim,self.finish,'fixture-device');self.assertEqual(self.rt.startup(),'CONFIRMED')
 def stop_site(self): self.site.shutdown();self.site.server_close();self.site_thread.join(timeout=5)
 def verify_site(self,res,item):
  res.page.goto(self.site_url,wait_until='load',timeout=10000)
  return res.page.locator('#fixture-account').get_attribute('data-account') or None
 def test_actual_dpapi_chromium_local_site_mock_end_reflection(self):
  res=self.rt.prepare(self.i);self.assertTrue(self.site.fixture_cookie_seen);self.assertEqual(res.page.url,self.site_url)
  outcome=self.rt.dispatch(res,self.driver);self.assertEqual((outcome['outcome'],outcome['cleanup']),('CONFIRMED','CONFIRMED'));self.assertEqual(len(self.calls),1)
  end=b.end_for(self.c,outcome['attempt_id']);self.assertIsNotNone(end);self.assertIsNone(b.lesson(self.c,self.a,self.lid)['applied'])
  with b.Tx(self.c): reflected=r.reflect(self.c,self.a,end['id'])
  self.assertEqual(reflected['outcome'],'CONFIRMED');self.assertIsNotNone(b.lesson(self.c,self.a,self.lid)['applied']);self.assertEqual(self.store.load(self.binding),self.state)
  self.assertNotIn('SYNTHETIC_ONLY_123','\n'.join(self.c.iterdump()))
 def test_actual_dpapi_unknown_effect_is_not_replayed(self):
  res=self.rt.prepare(self.i);self.fail_finish=True
  first=self.rt.dispatch(res,self.driver);self.assertEqual(first['outcome'],'UNKNOWN');self.assertEqual(first['cleanup'],'CONFIRMED');self.assertEqual(len(self.calls),1)
  self.fail_finish=False;second=self.rt.dispatch(self.rt.prepare(self.i),self.driver)
  self.assertEqual(second['error'],'EXISTING_ATTEMPT');self.assertEqual(len(self.calls),1);self.assertEqual(self.store.load(self.binding),self.state)
def load_tests(loader, tests, pattern):
 suite=loader.suiteClass()
 suite.addTest(DPAPIRuntimeTest('test_actual_dpapi_chromium_local_site_mock_end_reflection'))
 suite.addTest(DPAPIRuntimeTest('test_actual_dpapi_unknown_effect_is_not_replayed'))
 return suite
if __name__=='__main__':
 import unittest
 unittest.main(verbosity=2)
