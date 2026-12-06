"""Exact pinned TMDb Helper presentation patch; OAuth stays in its own client."""
import hashlib
REL='resources/tmdbhelper/lib/api/trakt/authenticator.py'
SHA='fd4caac2d94ba866fcddfde81a513791c9b21beb1cf1458977c285fce4299424'
OLD='''        auth_dialog = DialogProgress()
        auth_dialog.create(self.auth_dialog_head, self.auth_dialog_text)
        return auth_dialog'''
NEW='''        import os,sys,xbmcaddon
        lib=os.path.join(xbmcaddon.Addon("service.kodi.ios.bootstrap").getAddonInfo("path"),"resources","lib")
        if lib not in sys.path:sys.path.insert(0,lib)
        import tmdb_signin
        return tmdb_signin.progress(self.user_code,self.expires_in)'''

def patch(data):
    if hashlib.sha256(data).hexdigest()!=SHA:raise ValueError('Pinned TMDb Helper Trakt authenticator changed')
    text=data.decode()
    if text.count(OLD)!=1:raise ValueError('TMDb Helper sign-in contract changed')
    text=text.replace(OLD,NEW)
    marker='        # We only ask once per instance to avoid spamming user with login prompts'
    if text.count(marker)!=1:raise ValueError('TMDb Helper automatic prompt contract changed')
    guard='        import xbmcgui\n        home=xbmcgui.Window(10000)\n        if home.getProperty("KodiIOS.Activating"):\n            return  # Do not place an optional sign-in dialog over initialization.\n'
    return text.replace(marker,guard+marker).encode()
