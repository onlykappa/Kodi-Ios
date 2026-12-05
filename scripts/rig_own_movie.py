#!/usr/bin/env python3
"""Own movie pipeline (own_pipeline.py / own_play.py) inside real Kodi 21.3 on the desktop rig, with fixtures.

Run after `kodi_rig.py start`. The host makes a 2 minute clip with ffmpeg and serves it on loopback; each case runs inside Kodi (RunScript) through the
repository's own own_play.main with the search rows, the debrid services and the resolver replaced by fixtures (nothing here reaches a site or an account).
Cases: cached (cached row plays first, playback time advances), preparing (an uncached row: the real progress box opens, then plays; screenshot), failure
(every row fails: nothing keeps playing and the person is told), no_service (VPN notice, then the peer stream is offered), resume (the saved position is the
start offset), plugin_url (the real plugin:// URL reaches own_play_entry.py from the synced add-on; no network here, so it must end in a clean "none").
Evidence class: desktop Kodi rig. It is not the iPhone, not a live site, not a debrid account. Reports and screenshots stay in KODI_RIG_HOME, never in Git.
"""
import http.server,json,os,socketserver,subprocess,sys,tempfile,threading,time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
LIB=ROOT/'migration/bundled-bootstrap/resources/lib'
RIG=Path(os.environ.get('KODI_RIG_HOME',Path.home()/'.cache/kodi-rig'))
GB=1<<30
CASES=('cached','preparing','failure','no_service','resume','plugin_url')


def make_clip(folder):
    """Video only: this container has no sound card, so Kodi cannot open an audio sink and a clip with sound would not start."""
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True);clip=folder/'clip.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','testsrc2=size=320x180:rate=25','-t','120',
                    '-c:v','libx264','-pix_fmt','yuv420p','-g','50','-an','-movflags','+faststart',str(clip)],check=True)
    return clip


def serve(folder):
    """Loopback file server that answers Range requests like a real host (Kodi probes the end of an mp4); reused from the backup playback rig."""
    sys.path.insert(0,str(ROOT/'scripts'));import rig_backup_playback as b
    return b.serve(folder)


def host():
    sys.path.insert(0,str(ROOT/'scripts'));import kodi_rig as rig
    which=[c for c in sys.argv[1:] if c in CASES] or list(CASES)
    work=Path(tempfile.mkdtemp(prefix='rig-own-'));clip=make_clip(work/'media');server=serve(clip.parent);port=server.server_address[1]
    rig.sync(None)
    boot=rig.HOME/'.kodi/addons/service.kodi.ios.bootstrap';manifest=boot/'addon.xml'      # sync leaves the rig's own manifest alone (its service is off): add only the plugin entry
    text=manifest.read_text()
    if 'own_play_entry.py' not in text:
        manifest.write_text(text.replace('</addon>',' <extension point="xbmc.python.pluginsource" library="own_play_entry.py"><provides>video</provides></extension>\n</addon>',1))
    rig.run_builtins('UpdateLocalAddons');time.sleep(3)
    try:rig.rpc('Addons.SetAddonEnabled',{'addonid':'service.kodi.ios.bootstrap','enabled':True})
    except Exception:pass
    out=RIG/'own-movie';out.mkdir(exist_ok=True);report={}
    for case in which:
        result=out/(case+'.json');result.unlink(missing_ok=True);(out/(case+'.stage')).unlink(missing_ok=True)
        rig.run_builtins('Dialog.Close(all,true)','RunScript(%s,--inside-kodi,%s,%s,%d)'%(Path(__file__).resolve(),case,result,port))
        t0=time.time();shot=False
        while not result.exists() and time.time()-t0<150:
            if case=='preparing' and (out/'preparing.stage').exists() and not shot:
                time.sleep(.7);rig.shot('own-preparing');shot=True
            time.sleep(.3)
        report[case]=json.loads(result.read_text()) if result.exists() else {'status':'fail','error':'no answer from Kodi in 150 s'}
        if case=='plugin_url' and report[case].get('status')=='triggered':
            time.sleep(60);log=(rig.HOME/'.kodi/temp/kodi.log').read_text(errors='replace').splitlines()
            mine=[l.split('Kodi iOS own:',1)[1].strip() for l in log if 'Kodi iOS own:' in l][-12:]
            report[case].update(lines=mine,status='pass' if any(l.startswith('play result=') for l in mine) else 'fail',detail='real plugin URL: %d own lines'%len(mine))
        print(case,report[case].get('status'),report[case].get('detail',''),flush=True)
    (out/'report.json').write_text(json.dumps({'evidence_class':'desktop Kodi rig','live_sites':False,'cases':report},indent=1))
    ok=all(r.get('status')=='pass' for r in report.values());print('passed' if ok else 'FAILED',sum(r.get('status')=='pass' for r in report.values()),'of',len(report))
    return 0 if ok else 1


class Service(object):
    def __init__(self,name,cached):
        self.name,self.label,self._cached=name,name.title(),cached
    def make(self):
        mine=self
        client=type('C',(),{'cached':lambda s,hashes:{h:True for h in hashes if h in mine._cached}})()
        return type('Api',(),{'client':client})()


def rows():
    def row(h,q,gb,seeds):
        return {'provider':'local','site':'fixture','torrent_hash':h*40,'quality':q,'size':gb*GB,'seeders':seeds,'name':'Rig.Movie.2020.%s.WEB-DL.mkv'%q,'_id':h*8,'magnet':'magnet:?xt=urn:btih:'+h*40}
    return [row('a','4k',30,90),row('b','1080p',2,20),row('c','720p',1,5)]


def inside(case,output,port):
    import xbmc,xbmcgui
    sys.path.insert(0,str(LIB))
    import own_play,own_pipeline
    log=[];told=[];peers=[];stage=Path(output).with_name('preparing.stage')
    own_play.tell=told.append
    url='http://127.0.0.1:%s/clip.mp4'%port
    deps={'log':log.append,'search':lambda request,cancel=None,timeout=0:('ok',rows(),{'fixture':'ok'}),'token':'t','cancel':lambda:False,
          'pool':[Service('torbox',{'b'*40})],'resolve':lambda item,request,token,cancel=None,timeout=0:url,
          'preparing':own_play.Preparing()}
    values={'action':'play','type':'movie','title':'Rig Movie','year':'2020','tmdb':'603','imdb':'tt0133093'}
    result={'case':case,'status':'fail'}
    try:
        if case=='preparing':
            deps['pool']=[Service('torbox',set())]
            real=deps['preparing']
            def preparing(on):
                real(on)
                if on:stage.write_text('1')
                else:time.sleep(.2)
            deps['preparing']=preparing
            seen=[]
            def slow(item,request,token,cancel=None,timeout=0):
                seen.append(timeout);time.sleep(4);return url
            deps['resolve']=slow
        if case=='failure':
            def boom(item,request,token,cancel=None,timeout=0):raise TimeoutError('fixture')
            deps['resolve']=boom
        if case=='no_service':
            deps['pool']=[];deps['peers']=lambda selected,request,cancel:peers.append(selected['candidate'].get('quality'))
        if case=='resume':
            import importlib.util,xbmcaddon,xbmcvfs
            lib=xbmcvfs.translatePath(xbmcaddon.Addon('plugin.video.kodi.ios.watch').getAddonInfo('path'))+'/resources/lib/ios_continue.py'
            spec=importlib.util.spec_from_file_location('ios_continue',lib);ic=importlib.util.module_from_spec(spec);spec.loader.exec_module(ic)
            _,read,write=own_play._continue()
            data=ic.load(read);data['items']['movie:603::']={'kind':'movie','tmdb_id':'603','title':'Rig Movie','year':'2020','position':70,'total':110,'played':time.time()};ic.save(data,write)
        if case=='plugin_url':
            xbmc.executebuiltin('RunPlugin(plugin://service.kodi.ios.bootstrap/?action=play&type=movie&tmdb=603&imdb=tt0133093&title=Rig%20Movie&year=2020)')
            result.update(status='triggered');Path(output).write_text(json.dumps(result));return
        argv=['own_play','-1','?'+__import__('urllib.parse',fromlist=['x']).urlencode(values)]
        r=own_play.main(argv,deps)
        result['kind']=r.kind if r else None
        player=xbmc.Player()
        if case in ('cached','preparing','resume'):
            t0=time.time()
            while time.time()-t0<25:
                if player.isPlayingVideo() and player.getTime()>.5:break
                time.sleep(.3)
            first=player.getTime() if player.isPlayingVideo() else -1;time.sleep(3)
            later=player.getTime() if player.isPlayingVideo() else -1
            result.update(playing=player.isPlayingVideo(),time_first=round(first,1),time_later=round(later,1),advanced=later>first+1.5)
            xbmc.executebuiltin('PlayerControl(Stop)');time.sleep(1.5)
            ok=result['advanced']
            if case=='cached':ok=ok and any('cached' in l and 'resolved' in l for l in log)
            if case=='preparing':ok=ok and any('state=preparing' in l for l in log) and seen==[own_pipeline.PREPARE_SECONDS]
            if case=='resume':ok=ok and first>=65
            result['status']='pass' if ok else 'fail'
        elif case=='failure':
            time.sleep(1);result.update(playing=player.isPlaying(),told=told);result['status']='pass' if r.kind==own_pipeline.FAILED and not player.isPlaying() and told else 'fail'
        elif case=='no_service':
            result.update(told=told,peers=peers);result['status']='pass' if r.kind==own_pipeline.NO_SERVICE and peers==['4k'] and any('VPN' in t for t in told) else 'fail'
        result['lines']=log[-14:]
    except Exception as error:
        import traceback;result.update(error=type(error).__name__,detail=traceback.format_exc()[-600:])
    Path(output).write_text(json.dumps(result))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--inside-kodi':inside(*sys.argv[2:5])
    else:sys.exit(host())
