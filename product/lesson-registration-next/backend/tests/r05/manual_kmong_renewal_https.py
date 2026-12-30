import ssl, socket, select, json, base64, ipaddress, os
from datetime import datetime,timedelta,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
from app.adapters.browser import kmong_auth_renewal as implementation
from app.adapters.browser.reader import GuardLog, install_read_only_guard
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import hashes,serialization

wire=[]; proxy_hits=[]; mode=202
class Site(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  wire.append(('GET',self.server.server_port,self.path))
  if self.path=='/my-gigs' and 'fixture_renewed=yes' not in self.headers.get('Cookie',''):
   self.send_response(307);self.send_header('Location','/auth-refreshing');self.end_headers();return
  self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers()
  if self.path=='/auth-refreshing':
   self.wfile.write(f"""<script>fetch({json.dumps(endpoint)},{{method:'POST',credentials:'include'}}).then(r=>{{if(r.status===202)location.href='/my-gigs';else document.title='http'+r.status}}).catch(()=>document.title='blocked')</script>""".encode())
  else:self.wfile.write(b'<title>authenticated</title>')
 def do_POST(self):
  wire.append(('POST',self.server.server_port,self.path))
  self.send_response(mode);self.send_header('Access-Control-Allow-Origin',origin);self.send_header('Access-Control-Allow-Credentials','true')
  if mode==202:self.send_header('Set-Cookie','fixture_renewed=yes; Path=/; HttpOnly; Secure; SameSite=Lax; Domain=fixture.test')
  if mode in (307,308):self.send_header('Location',origin+'/target')
  self.end_headers()
class Proxy(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_CONNECT(self):
  authority=self.path; proxy_hits.append(authority)
  if authority not in permitted:
   self.send_error(403);return
  port=int(authority.rsplit(':',1)[1])
  with socket.create_connection(('127.0.0.1',port),timeout=2) as peer:
   self.send_response(200,'Connection Established');self.end_headers()
   while True:
    try:r,_,_=select.select([peer,self.connection],[],[],5)
    except OSError:return
    if not r:return
    for s in r:
     try:data=s.recv(65536)
     except OSError:return
     if not data:return
     try:(self.connection if s is peer else peer).sendall(data)
     except OSError:return
 def do_GET(self):self.send_error(403)
with TemporaryDirectory(prefix='chaja-tls-fixture-') as scratch:
 key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
 name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'127.0.0.1')])
 cert=(x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(datetime.now(timezone.utc)-timedelta(minutes=1)).not_valid_after(datetime.now(timezone.utc)+timedelta(hours=1)).add_extension(x509.SubjectAlternativeName([x509.DNSName('app.fixture.test'), x509.DNSName('kid.fixture.test')]),critical=False).sign(key,hashes.SHA256()))
 certfile=Path(scratch)/'fixture.crt';keyfile=Path(scratch)/'fixture.key'
 certfile.write_bytes(cert.public_bytes(serialization.Encoding.PEM));keyfile.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
 tls=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);tls.load_cert_chain(certfile,keyfile)
 app=ThreadingHTTPServer(('127.0.0.1',0),Site);auth=ThreadingHTTPServer(('127.0.0.1',0),Site);proxy=ThreadingHTTPServer(('127.0.0.1',0),Proxy)
 for srv in (app,auth):srv.socket=tls.wrap_socket(srv.socket,server_side=True)
 for srv in (app,auth,proxy):Thread(target=srv.serve_forever,daemon=True).start()
 origin=f'https://app.fixture.test:{app.server_port}';endpoint=f'https://kid.fixture.test:{auth.server_port}/refresh'
 permitted={f'app.fixture.test:{app.server_port}',f'kid.fixture.test:{auth.server_port}'}
 def pac_arg(port):
  script=f'function FindProxyForURL(url,host){{return (host==="app.fixture.test"||host==="kid.fixture.test")?"PROXY 127.0.0.1:{port}":"PROXY 127.0.0.1:9";}}'
  return '--proxy-pac-url=data:application/x-ns-proxy-autoconfig;base64,'+base64.b64encode(script.encode()).decode()
 with sync_playwright() as p:
  for label,mode,strict,proxy_port,pac_port,synthetic in [
   ('success',202,False,proxy.server_port,proxy.server_port,False),
   ('redirect307',307,False,proxy.server_port,proxy.server_port,False),
   ('redirect308',308,False,proxy.server_port,proxy.server_port,False),
   ('unauthorized401',401,False,proxy.server_port,proxy.server_port,False),
   ('forbidden403',403,False,proxy.server_port,proxy.server_port,False),
   ('server500',500,False,proxy.server_port,proxy.server_port,False),
   ('strict_tls_untrusted',202,True,proxy.server_port,proxy.server_port,False),


   ('dead_pac_controlled_proxy',202,False,proxy.server_port,9,False),
   ('controlled_pac_dead_proxy',202,False,9,proxy.server_port,False),
  ]:
   wire.clear();proxy_hits.clear();results=[];used=False
   with TemporaryDirectory(prefix='chaja-tls-browser-') as profile:
    ctx=p.chromium.launch_persistent_context(profile,executable_path=os.environ.get('CHAJA_FIXTURE_CHROMIUM'),headless=True,service_workers='block',ignore_https_errors=not strict,proxy={'server':f'http://127.0.0.1:{proxy_port}','bypass':'<-loopback>'},args=['--disable-background-networking','--disable-sync','--disable-component-update','--proxy-bypass-list=<-loopback>',pac_arg(pac_port),'--host-resolver-rules=MAP app.fixture.test 127.0.0.1, MAP kid.fixture.test 127.0.0.1, EXCLUDE 127.0.0.1, MAP * ~NOTFOUND'])
    try:
     page=ctx.pages[0]
     implementation._ENDPOINT=endpoint
     implementation._START=origin+'/my-gigs'
     implementation._DOCUMENT_NETLOC=origin.removeprefix('https://')
     log=GuardLog()
     renewal=implementation.KmongReadRenewal(page,log,lambda:"reserved")
     install_read_only_guard(ctx,frozenset({'app.fixture.test'}),log,renewal=renewal)
     try:
      page.goto(origin+('/auth-refreshing' if synthetic else '/my-gigs'),wait_until='domcontentloaded',timeout=3500)
      page.wait_for_function('document.title.length>0',timeout=3500)
     except Exception as e:results.append(str(e).splitlines()[0])
     post_hits=[item for item in wire if item[0]=='POST']
     assert all(item[2]=='/refresh' for item in post_hits), wire
     assert not any(item[2]=='/target' for item in wire), wire
     if label=='success':
      assert len(post_hits)==1 and page.title()=='authenticated' and not log.auth_renewal_failed
     elif label in ('redirect307','redirect308','unauthorized401','forbidden403','server500'):
      assert len(post_hits)==1 and log.auth_renewal_failed and page.title()=='blocked'
     elif label=='controlled_pac_dead_proxy':
      assert not post_hits and log.auth_renewal_failed
     else:
      assert not wire and not renewal.attempted
     print(json.dumps({'case':label,'strict_tls':strict,'wire':wire,'proxy_allowed':[h for h in proxy_hits if h in permitted],'proxy_denied':sum(h not in permitted for h in proxy_hits),'result':results,'attempted':renewal.attempted,'failed':log.auth_renewal_failed,'title':page.title()}),flush=True)
    finally:ctx.close()
 for srv in (app,auth,proxy):srv.shutdown()
