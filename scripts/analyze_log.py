#!/usr/bin/env python3
"""Read a Kodi iOS log and print what matters (ISSUE-695).   usage: python3 -B scripts/analyze_log.py kodi.log [more logs]

Prints the start-up timeline, every open summary, and flags known bad patterns: a skin reload before the service
started, uploads running during an open, an open that fell back to the raw link, hidden ("quiet") failures, AllDebrid
errors, thread count. Reads only; nothing is sent anywhere. Logs stay out of Git."""
import re,sys
from datetime import datetime

STAMP=re.compile(r'^\W*(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d+)\s+T:\d+\s+(\w+)\s+<[^>]*>:\s?(.*)$')

def parse(text):
 rows=[]
 for raw in text.splitlines():
  m=STAMP.match(raw)
  if m:
   try:rows.append((datetime.strptime(m.group(1),'%Y-%m-%d %H:%M:%S.%f').timestamp(),m.group(2).lower(),m.group(3)))
   except ValueError:pass
  elif rows and raw.strip():rows[-1]=(rows[-1][0],rows[-1][1],rows[-1][2]+' '+raw.strip())
 return rows

def analyze(text):
 rows=parse(text);out=[];flags=[]
 if not rows:return ['No Kodi log lines found.']
 t0=rows[0][0];at=lambda t:'%+7.1f s'%(t-t0)
 out.append('Log covers %.0f s, %d lines'%(rows[-1][0]-t0,len(rows)))
 entered=next((t for t,_,x in rows if 'startup: bootstrap entered' in x),None)
 skins=[t for t,_,x in rows if x.startswith('Unloaded skin')]
 loads=[t for t,_,x in rows if 'load skin from' in x]
 out.append('Skin loads: %d%s'%(len(loads),(' at '+', '.join(at(t).strip() for t in loads[:12])) if loads else ''))
 if entered:
  early=[t for t in skins if t<entered]
  if early:flags.append('%d skin reload(s) BEFORE the service started (ISSUE-692 pattern): %s'%(len(early),', '.join(at(t).strip() for t in early[:6])))
 if len(loads)>=4:flags.append('%d skin loads in this log: a reload cascade is likely'%len(loads))
 for t,_,x in rows:
  if 'startup timeline' in x or 'startup: bootstrap entered' in x or 'startup: Home rows' in x or 'skin files:' in x:out.append('%s  %s'%(at(t),x[:300]))
 opens=[(t,x) for t,_,x in rows if 'open summary:' in x]
 for t,x in opens:out.append('%s  %s'%(at(t),x[:300]))
 for t,x in opens:
  m=re.search(r'([\d.]+) s to first frame',x)
  if m and float(m.group(1))>5:flags.append('slow open (%s s, goal under 5): %s'%(m.group(1),x.split('open summary:')[1][:160].strip()))
 pieces=[t for t,_,x in rows if re.search(r'Drive upload: .*piece',x)]
 for t,x in opens:
  m=re.search(r'([\d.]+) s to first frame',x)
  if m:
   began=t-float(m.group(1));n=len([p for p in pieces if began<=p<=t])
   if n:flags.append('%d Drive upload piece(s) finished during the open at %s'%(n,at(began).strip()))
 for t,_,x in rows:
  if re.search(r'hand-over: direct',x):flags.append('%s  open fell back to the raw link: %s'%(at(t),x[:200]))
 quiet=[(t,x) for t,_,x in rows if 'quiet failure:' in x]
 for t,x in quiet:flags.append('%s  hidden failure: %s'%(at(t),x.split('quiet failure:')[1].strip()[:200]))
 for t,lvl,x in rows:
  if 'alldebrid' in x.lower() and re.search(r'error|fail|401|403|429|timeout',x,re.I):flags.append('%s  AllDebrid: %s'%(at(t),x[:200]));
 threads=[(t,int(m.group(1))) for t,_,x in rows for m in [re.search(r'threads: (\d+) alive',x)] if m]
 if threads:
  out.append('Service threads: '+', '.join('%d at %s'%(n,at(t).strip()) for t,n in threads[:6]))
  if max(n for _,n in threads)>40:flags.append('%d service threads (item 8: target under 30)'%max(n for _,n in threads))
 errors={}
 for _,lvl,x in rows:
  if lvl in ('error','fatal'):errors[x[:60]]=errors.get(x[:60],0)+1
 if errors:out.append('Top errors: '+'; '.join('%dx %s'%(n,k) for k,n in sorted(errors.items(),key=lambda i:-i[1])[:5]))
 out.append('');out.append('FLAGS' if flags else 'No known bad patterns found.')
 seen=set()
 for f in flags:
  if f not in seen:seen.add(f);out.append(' - '+f)
 return out

if __name__=='__main__':
 for path in sys.argv[1:] or ['-']:
  data=sys.stdin.read() if path=='-' else open(path,encoding='utf-8',errors='replace').read()
  print('== '+path);print('\n'.join(analyze(data)))
