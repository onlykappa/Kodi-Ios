"""Use the app's existing source picker without invoking Umbrella."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'resources','lib'))

def run():
    import base64,json,xbmc,xbmcgui,source_match,umbrella_picker,provider_fallback_hooks as hooks
    try:
        value=json.loads(base64.urlsafe_b64decode(sys.argv[1]).decode())
        exp=source_match.expected(value['kind'],[value['title']],tmdb=value['tmdb'],year=value.get('year'),
                                  season=value.get('season'),episode=value.get('episode'))
        if not value['tmdb'] or not value['title']:raise ValueError('Missing title details')
        deck=umbrella_picker.load()
        selected=hooks._resolved(deck,exp,value['title'],'stream')
        if selected:hooks.dispatch(selected)
        else:xbmcgui.Dialog().ok('Stream','No matching sources were found. Try again later.')
    except hooks.broker().Canceled:return
    except Exception as error:
        xbmc.log('Kodi iOS integrated stream: '+type(error).__name__,xbmc.LOGWARNING)
        xbmcgui.Dialog().ok('Stream','This source could not be opened. Try another version.')
if __name__=='__main__':run()
