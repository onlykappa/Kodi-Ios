"""Accounts page (Settings › profile card): which provider add-ons are signed in, and what tapping each one does.

Setting ids come from each add-on's own settings.xml (checked 2026-11-01 against Elementum master, Umbrella 6.7.99,
script.trakt 3.9.0 and TMDb Helper 6.18.1). A login counts when its token (or user name) setting is not empty.
Google Drive keeps its sign-ins in its own account store (clouddrive.common), so accounts_page.py passes those in.
Sign-ins never leave the phone: this only reads whether they exist.
"""

DRIVE='RunScript(service.kodi.ios.bootstrap,drive_accounts_page)'   # the app's own account list (docs/design/drive-accounts-mockups.html)
SECTIONS=('Streaming','Your sources','Storage & History')   # owner-approved mockup docs/design/live-tv-mockups.html, boards 1-2 (DEC-082)
STREAM,STORAGE=0,2            # the services' sections; the middle one (Your sources) holds playlists, not services

# logins: (label, user-name setting, token setting); either may be '' when the add-on has no such setting.
# Elementum, Umbrella and TMDb Helper have no row any more (owner, 2026-12-04: the app uses Umbrella only to resolve streams; its sign-ins are the app's own).
SERVICES=[
 {'key':'alldebrid','name':'AllDebrid','addon':'service.kodi.ios.bootstrap','section':STREAM,'icon':'cloud-arrow-down.png','tint':'FFE8A317',
  'own':'alldebrid','sign_in':'RunScript(service.kodi.ios.bootstrap,debrid_signin_page)','manage':'RunScript(service.kodi.ios.bootstrap,debrid_signin_page,manage)'},
 {'key':'torbox','name':'TorBox','addon':'service.kodi.ios.bootstrap','section':STREAM,'icon':'box.png','tint':'FF3FB950',
  'own':'torbox','again':'RunScript(service.kodi.ios.bootstrap,torbox_signin_page,again)','sign_in':'RunScript(service.kodi.ios.bootstrap,torbox_signin_page)','manage':'RunScript(service.kodi.ios.bootstrap,torbox_signin_page,manage)'},
 {'key':'drive','name':'Google Drive','addon':'plugin.googledrive','section':STORAGE,'icon':'cloud.png','tint':'FF1A9E5C',
  'drive':True,'sign_in':DRIVE,'manage':DRIVE},
 {'key':'trakt','name':'Trakt','addon':'script.trakt','section':STORAGE,'icon':'circle-check.png','tint':'FFED1C24',
  'logins':[('Trakt','user','authorization')],'bare':True,
  'sign_in':'RunScript(script.trakt,action=auth_info)','manage':'RunScript(service.kodi.ios.bootstrap,addon_settings,script.trakt)'},
]
# Add-ons that have no Accounts row any more but whose Trakt sign-in still counts for the Settings setup card and the Home Trakt rows
# (ISSUE-612: removing the rows made setup_state raise KeyError: 'elementum' every 3 seconds on the phone).
TRAKT_HELPERS=[
 {'key':'elementum','name':'Elementum','addon':'plugin.video.elementum','logins':[('Trakt','trakt_username','trakt_token')],'none':'Trakt not linked',
  'sign_in':'RunPlugin(plugin://plugin.video.elementum/tracker/authorize?tracker=trakt)','manage':'RunScript(service.kodi.ios.bootstrap,addon_settings,plugin.video.elementum)'},
 {'key':'tmdb','name':'TMDb Helper','addon':'plugin.video.themoviedb.helper','logins':[('Trakt','','trakt_token')],'prefix':'Home rows · ',
  'sign_in':'RunScript(plugin.video.themoviedb.helper,authenticate_trakt)','manage':'RunScript(service.kodi.ios.bootstrap,addon_settings,plugin.video.themoviedb.helper)'},
]
ADD_SERVICE='RunScript(service.kodi.ios.bootstrap,debrid_choose_page)'
ADD_PLAYLIST='RunScript(service.kodi.ios.bootstrap,playlist_page)'
PLAYLISTS=3                    # playlists the page lists (more are kept, the page shows the first three)
# Extra rows under the services (ids 9611...).
LINKS=[('Profiles & Login Screen','user.png','FF0A84FF','RunScript(service.kodi.ios.bootstrap,profiles_page)')]

ATTENTION='RunScript(service.kodi.ios.bootstrap,drive_attention)'   # what a service that needs the person again opens: the page that says what is needed

def token_mark(refresh_token):
 """A short fingerprint of a refresh token, kept in KodiIOS.DriveSignedOut instead of the token: which saved sign-in Google refused."""
 import hashlib
 return hashlib.sha1(str(refresh_token or '').encode('utf-8')).hexdigest()[:12] if refresh_token else '1'

def refused(mark,drive_accounts):
 """True while the saved Drive sign-in is the one Google refused (mark from token_mark). Signing in again saves another token, which ends it at once."""
 if not mark:return False
 if mark=='1':return bool(drive_accounts)
 return any(token_mark(((a.get('access_tokens') or {}).get('refresh_token'))) == mark for a in drive_accounts)

def status(service,installed,get_setting,drive_accounts=(),own=None,drive_signed_out=False,own_refused=False):
 """{'signed','text','button','action'} for one service. get_setting(id) reads the add-on's setting ('' if unset);
 drive_accounts: Google Drive's saved accounts (dicts with a 'name')."""
 prefix=service.get('prefix','')
 if not installed:
  return {'signed':False,'text':'Not installed','button':'Install','action':'InstallAddon(%s)'%service['addon']}
 if service.get('own'):   # the app's own sign-in (debrid_token): not an add-on setting
  signed=bool(own and own(service['own']))
  if signed and own_refused:   # AllDebrid refused the saved key (blocked network, bad key): signed in on paper only, like Drive when Google refuses (ISSUE-531)
   return {'signed':False,'attention':True,'text':'Sign in required','button':'','action':service.get('again','RunScript(service.kodi.ios.bootstrap,debrid_signin_page,again)')}
  if signed:return {'signed':True,'text':'Signed in','button':'','action':service['manage']}
  return {'signed':False,'text':'Not signed in','button':'Sign In','action':service['sign_in']}
 if service.get('drive'):
  names=[str(a.get('name') or '').strip() for a in drive_accounts]
  if drive_accounts and drive_signed_out:   # Google refused the saved sign-in (invalid_grant): signed in on paper, no use in practice
   return {'signed':False,'attention':True,'text':'Sign in required','button':'','action':ATTENTION}
  if drive_accounts:
   shown=', '.join(n for n in names if n) or 'Signed in'
   return {'signed':True,'text':shown,'button':'','action':service['manage']}
  return {'signed':False,'text':'Not signed in','button':'Sign In','action':service['sign_in']}
 linked=[]
 for label,user_id,token_id in service['logins']:
  user=(get_setting(user_id) or '').strip() if user_id else ''
  token=(get_setting(token_id) or '').strip() if token_id else ''
  if user or token:linked.append((label,user))
 if not linked:
  return {'signed':False,'text':prefix+service.get('none','Not signed in'),'button':'Sign In','action':service['sign_in']}
 if len(service['logins'])==1:
  user=linked[0][1];text=(user or 'Signed in') if service.get('bare') else ('Signed in as %s'%user if user else 'Signed in')
 else:text='Signed in · '+', '.join(label for label,_ in linked)
 return {'signed':True,'text':prefix+text,'button':'','action':service['manage']}

def initials(name):
 words=[w for w in str(name or '').replace('_',' ').split() if w[:1].isalnum()]
 return ''.join(w[0] for w in words[:2]).upper() or '?'

def summary(states):
 """'3 of 5 services signed in' (services that are not installed do not count)."""
 present=[s for s in states if s['button']!='Install'];signed=sum(1 for s in present if s['signed'])
 if not present:return 'No account add-ons installed'
 return '%d of %d service%s signed in'%(signed,len(present),'' if len(present)==1 else 's')

def _positions(keys):
 """'only' | 'first' | 'mid' | 'last' for each visible row of one rounded group."""
 n=len(keys);return {k:('only' if n==1 else 'first' if i==0 else 'last' if i==n-1 else 'mid') for i,k in enumerate(keys)}

def layout(states,playlists):
 """Window properties for the Streaming and Your sources groups. Only the services someone is signed in to are listed (plus Add a service while one is
 left); with two signed in the green backup line shows, with one a grey line says what a second gives. Rows: pos.<key> is the rounded-group position."""
 props={};live=[]
 streams=[(n,st) for n,(svc,st) in enumerate(zip(SERVICES,states),1) if svc['section']==STREAM]
 for n,st in streams:
  if st['signed'] or st.get('attention'):live.append('acct.%d'%n)
 signed=sum(1 for _,st in streams if st['signed'] or st.get('attention'))
 can_add=signed<len(streams)
 rows=live+(['add'] if can_add else [])
 props.update({'pos.'+k:v for k,v in _positions(rows).items()})
 props['stream.add']='true' if can_add else ''
 props['stream.note']='';props['stream.note.ok']=''
 if signed>=2:props['stream.note.ok']='Backup ready. If one is down, Kodi uses the other.'
 elif signed==1:props['stream.note']='Sign in to a second service and Kodi switches to it when the first is down.'
 else:props['stream.note']='Add a service to start streaming without VPN.'
 shown=list(playlists)[:PLAYLISTS]
 keys=['src.%d'%i for i in range(1,len(shown)+1)]+['srcadd']
 props.update({'pos.'+k:v for k,v in _positions(keys).items()})
 for i in range(1,PLAYLISTS+1):
  pl=shown[i-1] if i<=len(shown) else None
  props['src.%d.name'%i]=(pl.get('name') or 'My IPTV') if pl else ''
  props['src.%d.sub'%i]=('{:,} channels'.format(int(pl.get('channels') or 0)) if pl and pl.get('channels') else 'Playlist') if pl else ''
 return props

def properties(states,profile_name,thumb='',playlists=()):
 """Window properties for portrait/IOSAccounts.xml: acct.<n>.* for service n (1-based, SERVICES order)."""
 # Kodi's stock profile picture (DefaultUser.png) is not a picture of anyone: show the initials instead.
 thumb='' if not thumb or 'DefaultUser' in thumb else thumb
 props={'name':profile_name or 'Master user','initials':initials(profile_name or 'Master user'),'thumb':thumb,
        'summary':summary(states)}
 for n,(service,state) in enumerate(zip(SERVICES,states),1):
  props.update({'acct.%d.name'%n:service['name'],'acct.%d.icon'%n:service['icon'],'acct.%d.tint'%n:service['tint'],
                'acct.%d.text'%n:state['text'],'acct.%d.signed'%n:'true' if state['signed'] else '',
                'acct.%d.button'%n:state['button'],'acct.%d.attention'%n:'true' if state.get('attention') else ''})
 props.update(layout(states,playlists))
 return props
