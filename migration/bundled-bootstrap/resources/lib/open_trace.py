"""One log line per stream open: where the seconds went (ISSUE-695).

The plugin script (own_play) and the service are different interpreters, so the marks travel in a Home window
property, `KodiIOS.OpenTrace` = "tap@<unix seconds>,link@..,handover@..". The service finishes it at the first
frame (Player.OnAVStart) and logs

  Kodi iOS open summary: 6.2 s to first frame | finding the link 3.1 s | handing over 1.1 s | Kodi starting 2.0 s | route cache 6/8 | link wifi | uploads held | p2p no

Only the stages that were marked appear. A trace older than STALE seconds is dropped (a skipped play must not
claim the next one's time). Nothing here may raise into playback."""
import time

PROP='KodiIOS.OpenTrace'
STALE=600
STAGES=(('tap','link','finding the link'),('link','handover','handing over'),('handover','frame','Kodi starting'))

def begin(home,clock=time.time):
 try:home.setProperty(PROP,'tap@%.3f'%clock())
 except Exception:pass
 try:
  import open_facts;open_facts.reset(home)   # a new open: the facts of the last one are not this one's
 except Exception:pass

def mark(home,name,clock=time.time):
 try:
  text=home.getProperty(PROP)
  if text:home.setProperty(PROP,text+',%s@%.3f'%(name,clock()))
 except Exception:pass

def parse(text):
 marks={}
 for part in (text or '').split(','):
  name,_,at=part.partition('@')
  try:marks[name]=float(at)
  except ValueError:pass
 return marks

def summary(text,facts,now):
 """-> the log line, or None when there is no live trace. `facts`: route, link, uploads (bool), p2p (bool)."""
 marks=parse(text)
 if 'tap' not in marks or not 0<=now-marks['tap']<=STALE:return None
 marks['frame']=now
 parts=['%.1f s to first frame'%(now-marks['tap'])]
 last='tap'
 for _,end,label in STAGES:
  if end in marks and last in marks and marks[end]>=marks[last]:
   parts.append('%s %.1f s'%(label,marks[end]-marks[last]));last=end
  elif end!='frame' and end not in marks:continue
 facts=facts or {}
 if facts.get('route'):parts.append('route '+str(facts['route'])[:60])
 if facts.get('link'):parts.append('link '+str(facts['link']))
 parts.append('uploads held' if facts.get('uploads') else 'uploads not held')
 parts.append('p2p '+('yes' if facts.get('p2p') else 'no'))
 return 'Kodi iOS open summary: '+' | '.join(parts)

def stages(text,now):
 """{mark: seconds since the tap} of a live trace (find, rank, pick, link, handover ...), {} for a stale or missing one: the stage times of the open record (open_facts)."""
 marks=parse(text)
 if 'tap' not in marks or not 0<=now-marks['tap']<=STALE:return {}
 return {name:round(at-marks['tap'],2) for name,at in marks.items() if name!='tap' and at>=marks['tap']}

def finish(home,facts,log,clock=time.time):
 try:
  text=home.getProperty(PROP);now=clock();line=summary(text,facts() if callable(facts) else facts,now)
  try:
   import open_facts;open_facts.note(home,**{'s_'+k:v for k,v in stages(text,now).items()})   # kept for the open record, written at the first picture
  except Exception:pass
  home.clearProperty(PROP)
  if line:log(line)
  return line
 except Exception:
  return None
