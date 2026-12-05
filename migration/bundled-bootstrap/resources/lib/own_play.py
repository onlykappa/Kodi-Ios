"""Kodi side of the own movie pipeline: read the plugin URL, run own_pipeline, hand the link to Kodi (setResolvedUrl, so TMDb Helper, Trakt and the
resume point see a normal play). Words shown to the person never name a source."""
import urllib.parse


def params(argv):
    query=argv[2][1:] if len(argv)>2 and argv[2].startswith('?') else (argv[2] if len(argv)>2 else '')
    return {k:v[0] for k,v in urllib.parse.parse_qs(query).items()}


def tell(text):
    try:
        import xbmcgui
        xbmcgui.Dialog().notification('Kodi',text,xbmcgui.NOTIFICATION_INFO,6000)
    except Exception:pass


def play_item(url,values):
    import xbmcgui
    item=xbmcgui.ListItem(path=url)
    tag=item.getVideoInfoTag()
    tag.setMediaType('movie');tag.setTitle(values.get('title') or '')
    try:tag.setYear(int(values.get('year') or 0))
    except (TypeError,ValueError):pass
    if values.get('tmdb'):tag.setUniqueIDs({'tmdb':str(values['tmdb'])},'tmdb')
    if values.get('imdb'):tag.setIMDBNumber(values['imdb'])
    return item


def main(argv):
    import xbmc,xbmcgui,xbmcplugin
    import debrid_pick,debrid_token,independent_sites,integrated_stream,own_pipeline
    handle=int(argv[1]) if len(argv)>1 else -1
    values=params(argv)
    def done(url=None):
        if handle<0:return
        if url:xbmcplugin.setResolvedUrl(handle,True,play_item(url,values))
        else:xbmcplugin.setResolvedUrl(handle,False,xbmcgui.ListItem())
    request=own_pipeline.request_from_params(values) if values.get('action')=='play' else None
    if request is None:
        own_pipeline.line(None,'play result=unsupported type=%s'%own_pipeline._word(values.get('type')))
        tell('This title cannot be played this way yet');return done()
    monitor=xbmc.Monitor()
    token=debrid_token.get()
    pool=debrid_pick.services(alldebrid_token=token)
    result=own_pipeline.run(request,
        lambda request,cancel=None,timeout=0:independent_sites.search_all(request,cancel=cancel,timeout=timeout),
        pool,token,integrated_stream.resolve,cancel=monitor.abortRequested)
    if result.kind==own_pipeline.PLAY:return done(result.url)
    tell({own_pipeline.NO_SERVICE:'Sign in to a streaming service in Accounts. Streaming from peers needs a VPN.',
          own_pipeline.NONE:'No source found for this title',
          own_pipeline.FAILED:'None of the sources would start. Try again later.'}.get(result.kind,''))
    done()
