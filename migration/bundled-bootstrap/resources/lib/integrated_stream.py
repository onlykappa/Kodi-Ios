"""Resolve a verified torrent through the existing AllDebrid client, without Drive."""
import time
import alldebrid
import backup_playback


def resolve(candidate, request, token, cancel=lambda:False, api=None, clock=time.monotonic,
            sleep=time.sleep, timeout=90):
    import provider_fallback
    if not provider_fallback.verified([candidate],request,candidate.get('provider')):
        raise ValueError('Source does not match this title')
    digest=backup_playback.verify_torrent(candidate)
    api=api or alldebrid.AllDebrid(token)
    end=clock()+timeout
    def check():
        if cancel():raise provider_fallback.Canceled('Source search canceled')
        if clock()>=end:raise TimeoutError('AllDebrid is still fetching this version. Try again later.')
    check()
    ident,ready=api.add(digest)
    while not ready:
        check()
        code,_,_=api.status(ident)
        if code>=alldebrid.FAILED:raise RuntimeError('AllDebrid could not fetch this version. Choose another source.')
        ready=code==alldebrid.READY
        if not ready:sleep(.5)
    check()
    kind='episode' if request.get('media_type')=='episode' else 'movie'
    picked=alldebrid.pick(api.files(ident),kind,request.get('season'),request.get('episode'))
    if not picked:raise ValueError('This version has no matching video')
    check()
    url,_,_=api.unlock(picked[0][2])
    check()
    return url
