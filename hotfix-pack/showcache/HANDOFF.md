# showcache: show pages from a saved listing (PC #122 prototype, tested on the installed copy)

Goal (owner): a show page on screen in under 1 s, like the iPhone. Result with this prototype, real click on a Home poster: window + 6 seasons on screen 0.6 s after the click, episodes list filled 0.15 s after that (Stranger Things). Before: 2.5 s warm / 5 s cold; 830-episode season 15 s.

## What it is
Two files for the TMDb Helper overlay (`resources/` of plugin.video.themoviedb.helper):
- `showcache.py` (new, about 130 lines). `serve(argv)` hands Kodi a saved listing and returns True (the plugin then exits before importing anything heavy); `install(paramstring)` makes a live run save its listing; a saved listing older than 10 min is still shown and refreshed behind it (RunPlugin with a one-shot window property so the refresh builds live).
- `plugin.py` (4 changed lines): `import showcache`, `if showcache.serve(sys.argv): sys.exit()`, `showcache.install(...)` before `Router`.
Only `info=seasons` / `info=episodes` of `tmdb_type=tv` are cached (handle >= 0). Files: `addon_data/plugin.video.themoviedb.helper/showcache/<sha1 of the paramstring>.json` (about 100 KB a season list, 150 to 500 KB an episode list, 16 MB for 830 episodes).
It records what TMDb Helper's own `_ListItem` objects hold (label, label2, url, art, infolabels, unique_ids, cast, stream_details, infoproperties, context_menu, is_folder) plus the container's content, category, sort methods and properties, and replays them with the same calls `_ListItem.set_listitem` makes, so the skin sees the same properties (tvshow.tmdb_id, KodiIOS.PlayPath ... all in infoproperties). Hooked by patching `ContainerDirectoryCommon.add_items` / `finish_container`.

## Measured (PC #122, Windows, Kodi 21 / Python 3.8)
- plugin call through JSON-RPC, saved listing served: seasons 0.2 s, episodes 0.2 s (was 0.5 to 0.7 warm, 1.8 to 7 s cold at #122 before the precompile fix); `showcache: served 23 items in 0.013 s` is the in-plugin time, the rest is Kodi starting the plugin.
- 830 episodes: served in 0.8 s (was 4.9 s); the first live run that also WRITES it was slow (13 s once, JSON of 16 MB): consider storing only the first 200 episodes of a huge season, or compress.
- Real click Home poster to page: 0.6 s (Stranger Things, listing saved earlier by the warm pass).
- Refresh works: a listing aged 5000 s was shown at once and rewritten (5 s old) behind it.

## Needed before shipping (known gaps)
1. Watched state: the saved episodes carry playcount/resume from the time they were built. Delete the show's files (or just its episodes) on `Player.OnStop` / `VideoLibrary.OnUpdate` for that tmdb_id, or lower REFRESH for `info=episodes`. Without it a watched episode looks unwatched until the second open after it.
2. Cold first open is still the old 2 to 5 s. `show_warm.py` already calls Files.GetDirectory for seasons + season 1 of Home shows; with this hook that call now WRITES the saved listing, so warming is finally useful (it did nothing for Kodi's window cache before). It only runs when listing-cache copies are made (log showed `after=warm` not running when 0 copies were made): make it run each launch, and raise its LIMIT beyond 6.
3. Sign-in / settings changes (Trakt, language) leave old listings: clear the folder when those change, or add the setting values to the key.
4. Ship `__pycache__` for the add-on (see the precompile finding), otherwise the first call after install recompiles showcache + TMDb Helper.
5. Search-result and Library shows use other info= routes / Drive pages and are not covered (info=seasons and episodes only).
6. A clear button / size cap for the folder.
7. Windows only? Nothing in it is Windows specific; the iPhone build could use it too.
