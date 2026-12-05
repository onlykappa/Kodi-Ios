"""Resolve a verified torrent through the signed-in debrid services (AllDebrid, TorBox), without Drive.

debrid_pick runs the whole resolve on the first usable service and, when that service is down, refused or rejects the account, on the next one
(the same item, nothing for the person to do). A torrent the service itself could not fetch is not retried elsewhere."""
import time
import alldebrid
import backup_playback


def resolve(candidate, request, token, cancel=lambda:False, api=None, clock=time.monotonic,
            sleep=time.sleep, timeout=90, pool=None, log=lambda text:None):
    import provider_fallback
    if not provider_fallback.verified([candidate],request,candidate.get('provider')):
        raise ValueError('Source does not match this title')
    digest=backup_playback.verify_torrent(candidate)
    end=clock()+timeout
    def check(label='AllDebrid'):
        if cancel():raise provider_fallback.Canceled('Source search canceled')
        if clock()>=end:raise TimeoutError('%s is still fetching this version. Try again later.'%label)
    check()
    def through(api,label):
        ident,ready=api.add(digest)
        while not ready:
            check(label)
            code,_,_=api.status(ident)
            if code>=alldebrid.FAILED:raise RuntimeError('%s could not fetch this version. Choose another source.'%label)
            ready=code==alldebrid.READY
            if not ready:sleep(.5)
        check(label)
        kind='episode' if request.get('media_type')=='episode' else 'movie'
        picked=alldebrid.pick(api.files(ident),kind,request.get('season'),request.get('episode'),offset=request.get('absolute_base'))
        if not picked:raise ValueError('This version has no matching video')
        check(label)
        url,_,_=api.unlock(picked[0][2])
        check(label)
        return url
    if api is not None:return through(api,'AllDebrid')
    import debrid_pick
    pool=pool if pool is not None else debrid_pick.services(alldebrid_token=token)
    if not pool:pool=debrid_pick.services(alldebrid_token=token or 'unset')   # a caller that passed a key means AllDebrid is signed in
    return debrid_pick.attempt(pool,lambda service:through(service.make(),service.label),log)[1]
