import json,sys,time,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'migration/bundled-bootstrap/resources/lib'))
import own_sources as o
import sports_source_probe as probe
import sports_source_rank as rank

NOW=1_800_000_000
def game(start=NOW-600,away='Boston Celtics',home='Miami Heat',league='NBA',state='live'):
 return {'id':'espn:NBA:1','league':league,'state':state,'start':start,'away':{'name':away},'home':{'name':home}}
PL='#EXTM3U\n#EXT-X-VERSION:3\n#EXTINF:4,\nseg.ts\n'
UID='12345678-1234-1234-1234-123456789abc'
SC_LIST='<article class="game-card-row"><h3 aria-label="Miami Heat vs Boston Celtics"></h3><a href="/watch/m1">w</a><p class="game-card-league">NBA</p><time dateTime="%s"></time></article>'
def iso(t): return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t))
def sc_fetch(start=NOW-600,extra=None):
 pages={'https://streamcenter.st/game-cards/embed':SC_LIST%iso(start),
  'https://streamcenter.st/watch/m1':'{"id":"%s","provider":"one"}'%UID}
 def f(url,headers=None,timeout=None):
  if extra and url in extra: return url,extra[url]
  if url in pages: return url,pages[url]
  if '/api/stream-link/' in url: return 'https://emb.invalid/e1','<iframe src="/hop"></iframe>'
  if url=='https://emb.invalid/hop': return url,'<script>var s="https:\\/\\/cdn.invalid\\/live.m3u8?t=1"</script>'
  if url.startswith('https://cdn.invalid/live.m3u8'): return url,PL
  raise OSError('no '+url)
 return f
def streamed_fetch(match_date=(NOW-600)*1000,streams=None):
 def f(url,headers=None,timeout=None):
  if url.endswith('/api/sports'): return url,json.dumps([{'id':'basketball','name':'Basketball'}])
  if url.endswith('popular'): return url,json.dumps([{'id':'x','title':'Boston Celtics vs Miami Heat','category':'basketball','date':match_date,'sources':[{'source':'alpha','id':'a1'}]}])
  if '/api/stream/alpha/a1' in url: return url,json.dumps(streams if streams is not None else [
    {'streamNo':1,'language':'English','hd':True,'viewers':1200,'embedUrl':'https://e1.invalid/p'},
    {'streamNo':2,'language':'Spanish','hd':False,'viewers':30,'embedUrl':'https://embed.st/x'},
    {'streamNo':3,'language':'English','hd':False,'viewers':5,'embedUrl':'https://e3.invalid/p'}])
  if url=='https://e1.invalid/p': return url,'x "https://v1.invalid/a.m3u8" y'
  if url=='https://e3.invalid/p': return url,'<html>nothing</html>'
  if url=='https://v1.invalid/a.m3u8': return url,PL
  raise OSError('no '+url)
 return f
def both(a,b):
 def f(url,headers=None,timeout=None):
  try: return a(url,headers,timeout)
  except OSError: return b(url,headers,timeout)
 return f

class Own(unittest.TestCase):
 def test_off_by_default_and_switch(self):
  self.assertFalse(o.enabled({}));self.assertTrue(o.enabled({o.ENV:'1'}));self.assertTrue(o.enabled({},lambda k:'true'));self.assertFalse(o.enabled({o.ENV:'0'},lambda k:''))
  calls=[]
  self.assertEqual(o.sources_for(game(),lambda *a:calls.append(a),env={}),[]);self.assertEqual(calls,[])
 def test_streamscenter_matches_swapped_order_and_resolves(self):
  out=o.find(game(),sc_fetch(),[o.StreamsCenter],now=NOW)
  self.assertEqual(len(out),1);s=out[0];self.assertTrue(probe.checkable(s))
  play=json.loads(s['play']);self.assertEqual(play['e'],o.NAME)
  self.assertTrue(play['l']['address'].startswith('https://cdn.invalid/live.m3u8?t=1|'));self.assertIn('Referer=',play['l']['address'])
  self.assertEqual(s['addon'],o.ADDON)
 def test_edge_grant_json_becomes_m3u8(self):
  def f(url,headers=None,timeout=None):
   if '/api/stream-link/' in url: return 'https://e.invalid/embed','var u="https://edge.invalid/sh/access/tok/x.json"'
   if url=='https://edge.invalid/sh/access/tok/x.m3u8': return url,PL
   return sc_fetch()(url,headers,timeout)
  out=o.find(game(),f,[o.StreamsCenter],now=NOW);self.assertIn('/sh/access/tok/x.m3u8|',json.loads(out[0]['play'])['l']['address'])
 def test_streamed_viewers_quality_skips_helper_hosts_and_dead_embeds(self):
  out=o.find(game(),streamed_fetch(),[o.Streamed],now=NOW)
  self.assertEqual(len(out),1);s=out[0];self.assertEqual((s['viewers'],s['quality'],s['language']),(1200,'720p','English'))
  self.assertEqual(rank.viewers(s),1200)
 def test_parallel_merge_ordered_by_viewers_and_no_provider_names(self):
  out=o.find(game(),both(streamed_fetch(),sc_fetch()),now=NOW)
  self.assertEqual(len(out),2);self.assertEqual(out[0]['viewers'],1200)
  self.assertEqual(len({s['id'] for s in out}),2)
  for s in out:
   for k in ('id','addon','quality','language','tag'):
    for bad in ('streamed','streamcenter','streamscenter'):self.assertNotIn(bad,str(s[k]).lower())
 def test_never_guesses(self):
  for g in (game(away='Boston Celtics Women'),game(league='NHL'),game(start=NOW-600+3*3600,state='upcoming'),game(state='final')):
   self.assertEqual(o.find(g,both(streamed_fetch(),sc_fetch()),now=NOW),[],g)
  self.assertEqual(o.find(game(),streamed_fetch(match_date=0),[o.Streamed],now=NOW),[])      # no start time: never matched
  ev=[{'title':'Boston Celtics vs Miami Heat','league':'NBA','start':NOW-600},{'title':'Miami Heat vs Boston Celtics','league':'NBA','start':NOW-600+1800}]
  self.assertEqual(o.pick(game(),ev,NOW),[])          # two different matches
  twin=[ev[0],dict(ev[0],start=NOW-560)];self.assertEqual(len(o.pick(game(),twin,NOW)),2)
 def test_failure_and_timeout_are_contained(self):
  def boom(url,headers=None,timeout=None): raise OSError('down')
  notes=[];self.assertEqual(o.find(game(),boom,now=NOW,note=notes.append),[]);self.assertTrue(any('failed' in n for n in notes))
  class Slow:
   key='z'
   def events(self,fetch): time.sleep(1.5);return []
   def streams(self,e,f): return []
  t=time.time();notes=[];self.assertEqual(o.find(game(),sc_fetch(),[Slow(),o.StreamsCenter],timeout=.3,now=NOW,note=notes.append)[0]['addon'],'Own')
  self.assertLess(time.time()-t,1.2);self.assertIn('z: timed out',notes)
 def test_not_a_playlist_is_not_a_source(self):
  f=sc_fetch(extra={'https://cdn.invalid/live.m3u8?t=1':'<html>blocked</html>'})
  self.assertEqual(o.find(game(),f,[o.StreamsCenter],now=NOW),[])
 def test_checker_resolver_reads_own_play(self):
  class W:
   def __init__(s,*a):pass
  class G:Window=W
  src=o.find(game(),sc_fetch(),[o.StreamsCenter],now=NOW)[0]
  l=json.loads(src['play'])['l'];self.assertEqual((l['embed'],l['embed_referer']),('https://streamcenter.st/api/stream-link/one/m1/'+UID,'https://streamcenter.st/watch/m1'))
  import own_proxy
  try:
   address,headers=probe.Resolver(None,G)(src)
   self.assertRegex(address,r'^http://127\.0\.0\.1:\d+/live/[0-9a-f]{12}\.m3u8$');self.assertEqual(headers,{})
  finally: own_proxy.stop_shared()
 def test_find_seeds_the_proxy_with_the_first_body(self):
  class P:
   seeded=[]
   def seed(self,*a):self.seeded.append(a)
  p=P();o.find(game(),sc_fetch(),[o.StreamsCenter],now=NOW,proxy=p)
  self.assertEqual(len(p.seeded),1);self.assertEqual(p.seeded[0][3],PL);self.assertNotIn('body',json.loads(o.find(game(),sc_fetch(),[o.StreamsCenter],now=NOW)[0]['play']))
if __name__=='__main__':unittest.main()
