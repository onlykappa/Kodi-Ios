"""plugin://service.kodi.ios.bootstrap/?action=play&type=movie&tmdb=..&imdb=..&title=..&year=.. : our own movie pipeline (resources/lib/own_pipeline.py).
Reached from the TMDb Helper player file ios.own.json. Other players (Umbrella, Elementum, ...) are untouched."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'resources','lib'))
import own_play
own_play.main(sys.argv)
