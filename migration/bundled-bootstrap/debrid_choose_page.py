"""Streaming service: choose AllDebrid or TorBox. The sheet is the app's choice sheet; the logic is resources/lib/debrid_choose_ui.py."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'resources','lib'))

def run(argv=()):
 import xbmc,xbmcgui,xbmcvfs
 import choice_sheet,debrid_choose_ui,setup_state
 here=os.path.dirname(os.path.abspath(__file__))
 choose=lambda spec:choice_sheet.choose(spec,xbmcgui=xbmcgui,xbmc=xbmc,path=here)
 signed={'alldebrid':setup_state.own_signed('alldebrid'),'torbox':setup_state.own_signed('torbox')}
 advice=setup_state.debrid_advice_now(xbmcvfs)
 key=debrid_choose_ui.run(choose,xbmc.executebuiltin,signed,advice)
 xbmc.log('Kodi iOS streaming service choice: %s'%(key or 'none'),xbmc.LOGINFO)

if __name__=='__main__':run(sys.argv[1:])
