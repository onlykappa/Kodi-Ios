"""Host check of the phone's own Google sign-in against the REAL pinned Drive add-on (not part of CI: it fetches the add-on's sources from GitHub, 48 small files).

  python3 -B scripts/rig_google_direct.py [WORKDIR]

Fetches script.module.clouddrive.common and plugin.googledrive at the commits in migration/google-drive/source-lock.json, applies the build's patches (build_customized_ipa.patch_drive,
add_drive_direct with a fake client), fakes Kodi's modules and Google (auth page, token address), and runs the add-on's own AccountSignin: the page's open link goes to the fake Google, which sends the
browser to the one-time page on 127.0.0.1; the code is traded (PKCE and client secret checked by the fake) and the account saved; then the add-on's own refresh. Prints each step.
Evidence class: host check. It says nothing about the real Google, Safari or iOS keeping the app awake (docs/DRIVE-WITHOUT-SERVER.md)."""
import base64,hashlib,http.server,json,os,shutil,sys,threading,time,types,urllib.parse,urllib.request
from unittest.mock import MagicMock
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));BASE_DIR=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.join(__import__('tempfile').gettempdir(),'google-direct-check');SRC=BASE_DIR+'/src';WORK=BASE_DIR+'/work'
sys.dont_write_bytecode=True
def fetch():
    import concurrent.futures
    lock=json.load(open(ROOT+'/migration/google-drive/source-lock.json'));jobs=[]
    for r in lock['repositories']:
        for f in r['files']:
            if f['path'].endswith(('.py','.xml')) and 'tests' not in f['path']:jobs.append((r['repository'].split('/')[1],r['commit'],f['path']))
    def get(j):
        n,c,p=j;out=os.path.join(SRC,n,p)
        if os.path.exists(out):return 1
        os.makedirs(os.path.dirname(out),exist_ok=True)
        open(out,'wb').write(urllib.request.urlopen('https://raw.githubusercontent.com/cguZZman/%s/%s/%s'%(n,c,urllib.parse.quote(p)),timeout=30).read());return 1
    with concurrent.futures.ThreadPoolExecutor(8) as ex:assert sum(ex.map(get,jobs))==len(jobs)
fetch()
shutil.rmtree(WORK,ignore_errors=True)
os.makedirs(WORK+'/addons');shutil.copytree(SRC+'/script.module.clouddrive.common',WORK+'/addons/script.module.clouddrive.common');shutil.copytree(SRC+'/plugin.googledrive',WORK+'/addons/plugin.googledrive')
sys.path.insert(0,ROOT+'/scripts')
import build_customized_ipa as b
print('patched',len(b.patch_drive(__import__('pathlib').Path(WORK+'/addons'))),'files')
print('added',[r['path'] for r in b.add_drive_direct(__import__('pathlib').Path(WORK+'/addons'),'fake-client','fake-secret')])
# ---- fake Kodi
class Base(object):
    @property
    def _props(self):
        if '_p' not in self.__dict__:self.__dict__['_p']={}
        return self.__dict__['_p']
    def __init__(self,*a,**k):pass
    def show(self):pass
    def close(self):self.closed=True
    def doModal(self):pass
    def setProperty(self,k,v):self._props[k]=v
    def getProperty(self,k):return self._props.get(k,'')
    def getControl(self,i):return MagicMock()
    def setFocusId(self,i):pass
    def setFocus(self,c):pass
    def getFocusId(self):return 0
    def getFocus(self):return None
    def clearProperty(self,k):self._props.pop(k,None)
    def iscanceled(self):return False
    def update(self,*a,**k):pass
for name in ('xbmc','xbmcgui','xbmcaddon','xbmcvfs','xbmcplugin'):
    m=MagicMock(name=name);sys.modules[name]=m
sys.modules['xbmcgui'].WindowXMLDialog=Base;sys.modules['xbmcgui'].WindowDialog=Base;sys.modules['xbmcgui'].Window=lambda i=0:Base()
sys.modules['xbmc'].Monitor=lambda:types.SimpleNamespace(abortRequested=lambda:False,waitForAbort=lambda t=0:(time.sleep(min(t,0.2)) or False))
sys.modules['xbmc'].LOGINFO=1
sys.modules['xbmc'].log=lambda m,l=1:print('  [kodi log]',m)
sys.modules['xbmcvfs'].translatePath=lambda p:p.replace('special://',WORK+'/')
sys.path.insert(0,WORK+'/addons/script.module.clouddrive.common');sys.path.insert(0,WORK+'/addons/plugin.googledrive/resources/lib') if False else None
sys.path.insert(0,WORK+'/addons/plugin.googledrive')
# ---- fake Google
STATE={'challenge':None,'tokens':0,'refresh':0}
class Google(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):
        u=urllib.parse.urlsplit(self.path);q=urllib.parse.parse_qs(u.query)
        if u.path=='/auth':
            STATE['auth']=q;STATE['challenge']=q['code_challenge'][0]
            self.send_response(302);self.send_header('Location',q['redirect_uri'][0]+'/?'+urllib.parse.urlencode({'code':'FAKECODE','state':q['state'][0]}));self.end_headers()
        else:self.send_response(404);self.end_headers()
    def do_POST(self):
        n=int(self.headers.get('Content-Length') or 0);f={k:v[0] for k,v in urllib.parse.parse_qs(self.rfile.read(n).decode()).items()}
        if f['grant_type']=='authorization_code':
            ok=f['code']=='FAKECODE' and base64.urlsafe_b64encode(hashlib.sha256(f['code_verifier'].encode()).digest()).rstrip(b'=').decode()==STATE['challenge'] and f['client_secret']=='fake-secret'
            STATE['tokens']+=1;out=({'access_token':'ACC1','refresh_token':'REF1','expires_in':3599,'token_type':'Bearer','scope':'drive.file'} if ok else {'error':'invalid_grant'});code=200 if ok else 400
        else:
            STATE['refresh']+=1;ok=f['refresh_token']=='REF1';out={'access_token':'ACC2','expires_in':3599} if ok else {'error':'invalid_grant'};code=200 if ok else 400
        body=json.dumps(out).encode();self.send_response(code);self.send_header('Content-Length',str(len(body)));self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Google);threading.Thread(target=srv.serve_forever,daemon=True).start()
BASE='http://127.0.0.1:%d'%srv.server_address[1]
from clouddrive.common.remote import google_direct as gd
gd.AUTH=BASE+'/auth';gd.TOKEN=BASE+'/token';gd.state_path=lambda:WORK+'/google-direct.json'
print('direct client configured:', gd.config() is not None)
# ---- the add-on's own sign-in
from clouddrive.common.ui.signin import AccountSignin
from clouddrive.common.remote.signin import Signin
from clouddrive.common.remote import provider as prov
import importlib
gdp=importlib.import_module('resources.lib.provider.googledrive') if False else None
sys.path.insert(0,WORK+'/addons/plugin.googledrive')
from resources.lib.provider.googledrive import GoogleDrive
provider=GoogleDrive()
provider.get=lambda path,**k:{'user':{'permissionId':'123','displayName':'Test Friend'}} if path=='/about' else {'drives':[]}
saved=[]
accounts=types.SimpleNamespace(save_account=lambda a:saved.append(a))
progress=MagicMock();progress.iscanceled.return_value=False
bg=MagicMock()
mon=sys.modules['xbmc'].Monitor()
common=MagicMock();common.getLocalizedString=lambda i:{32010:'%s %s',32045:'%s %s'}.get(i,'%s')
signin=AccountSignin(provider,accounts,common,'Google Drive',progress,bg,mon)
result={}
t=threading.Thread(target=lambda:result.update(r=signin.run()),daemon=True);t.start()
# the "browser"
deadline=time.time()+30;link=None
while time.time()<deadline:
    d=getattr(signin,'pin_dialog',None)
    if d is not None and getattr(d,'open_link',None):link=d.open_link;break
    time.sleep(0.1)
print('open_link starts with Google:',bool(link) and link.startswith(gd.AUTH),'| dialog props:',{k:v for k,v in signin.pin_dialog._props.items() if k.startswith('KodiIOS')} if link else None)
q=urllib.parse.parse_qs(urllib.parse.urlsplit(link).query);print('scope:',q['scope'],'| redirect:',q['redirect_uri'][0][:22])
page=urllib.request.urlopen(link,timeout=10).read().decode();print('browser landed on the one-time page:', 'signed in' in page)
t.join(30)
print('sign-in finished:',not t.is_alive(),'| accounts saved:',len(saved))
acc=saved[0] if saved else {}
print('account:',{k:(v if k!='access_tokens' else {kk:('<%s>'%kk if kk in ('access_token','refresh_token') else vv) for kk,vv in v.items()}) for k,v in acc.items()})
print('token trades:',STATE['tokens'])
# refresh through the add-on's own provider
provider.get_access_tokens=lambda:acc['access_tokens']
new=provider.refresh_access_tokens()
print('refresh via the add-on:',{k:v for k,v in new.items() if k!='date'},'| google refresh calls:',STATE['refresh'])
print('owns:',gd.owns('REF1',WORK+'/google-direct.json'))
