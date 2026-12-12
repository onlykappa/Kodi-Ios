"""Stage Windows Home into an isolated Kodi skin copy; iOS sources stay read-only."""
import argparse
import importlib.util
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skin', type=Path, required=True)
    parser.add_argument('--fixture', type=Path, help='Explicit rig-only metadata JSON; omit for shared real content routes')
    args = parser.parse_args()
    skin = args.skin.resolve()
    if skin.is_relative_to(ROOT):
        parser.error('Skin staging must be outside the source checkout')
    apply(skin, args.fixture)


def ship_generated_include(skin):
    """Fuse's Includes.xml loads `script-skinvariables-generator-includes-.xml` (the Skin Variables script writes it later, once per profile). Until then Kodi logged
    "Error loading include file" on every skin load (PC log 2026-12-12). An empty include file stops that; the script overwrites it when it generates the real one."""
    target = Path(skin) / '1080i' / 'script-skinvariables-generator-includes-.xml'
    if target.parent.is_dir() and not target.exists():
        target.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<includes>\n</includes>\n', encoding='utf-8')


def apply(skin, fixture=None):
    """Every Windows desktop screen, in order. Also used by the payload build so the package has the same pages as the rig."""
    args = type('Args', (), {'fixture': fixture})
    spec = importlib.util.spec_from_file_location('windows_home', ROOT / 'migration/windows/ui/home.py')
    module = importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    if args.fixture:
        addons = skin.parent
        preview = addons / 'plugin.video.kodi.windows.preview'
        preview.mkdir(exist_ok=True)
        shutil.copy2(ROOT / 'migration/windows/ui/preview.py', preview / 'default.py')
        shutil.copy2(args.fixture, preview / 'fixtures.json')
        (preview / 'addon.xml').write_text('<addon id="plugin.video.kodi.windows.preview" name="Windows rig metadata" version="1.0.0" provider-name="Kodi rig"><requires><import addon="xbmc.python" version="3.0.1"/></requires><extension point="xbmc.python.pluginsource" library="default.py"><provides>video</provides></extension></addon>')
    module.install(skin, bool(args.fixture))
    ship_generated_include(skin)
    spec = importlib.util.spec_from_file_location('windows_column', ROOT / 'migration/windows/ui/column.py')
    column = importlib.util.module_from_spec(spec);spec.loader.exec_module(column)
    print('Placed in landscape:', ', '.join(column.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_title', ROOT / 'migration/windows/ui/title.py')
    title = importlib.util.module_from_spec(spec);spec.loader.exec_module(title)
    print('Title details:', ', '.join(title.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_status', ROOT / 'migration/windows/ui/status.py')
    status = importlib.util.module_from_spec(spec);spec.loader.exec_module(status)
    print('Library status:', ', '.join(status.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_startup', ROOT / 'migration/windows/ui/startup.py')
    startup = importlib.util.module_from_spec(spec);spec.loader.exec_module(startup)
    print('Start-up loader:', ', '.join(startup.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_watch', ROOT / 'migration/windows/ui/watch.py')
    watch = importlib.util.module_from_spec(spec);spec.loader.exec_module(watch)
    spec = importlib.util.spec_from_file_location('windows_show', ROOT / 'migration/windows/ui/show.py')
    show = importlib.util.module_from_spec(spec);spec.loader.exec_module(show)
    print('Show page:', ', '.join(show.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_grid', ROOT / 'migration/windows/ui/grid.py')
    grid = importlib.util.module_from_spec(spec);spec.loader.exec_module(grid)
    print('Poster grid:', ', '.join(grid.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_settings', ROOT / 'migration/windows/ui/settings.py')
    settings = importlib.util.module_from_spec(spec);spec.loader.exec_module(settings)
    spec = importlib.util.spec_from_file_location('windows_sports', ROOT / 'migration/windows/ui/sports.py')
    sports = importlib.util.module_from_spec(spec);spec.loader.exec_module(sports)
    print('Sports home:', ', '.join(sports.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_headers', ROOT / 'migration/windows/ui/headers.py')
    headers = importlib.util.module_from_spec(spec);spec.loader.exec_module(headers)
    print('Page headings:', ', '.join(headers.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_wide', ROOT / 'migration/windows/ui/wide.py')
    wide = importlib.util.module_from_spec(spec);spec.loader.exec_module(wide)
    print('Wide pages:', ', '.join(wide.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_tabbar', ROOT / 'migration/windows/ui/tabbar.py')
    tabbar = importlib.util.module_from_spec(spec);spec.loader.exec_module(tabbar)
    print('Settings home:', ', '.join(settings.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_quality', ROOT / 'migration/windows/ui/quality.py')
    quality = importlib.util.module_from_spec(spec);spec.loader.exec_module(quality)
    spec = importlib.util.spec_from_file_location('windows_sheets', ROOT / 'migration/windows/ui/sheets.py')
    sheets = importlib.util.module_from_spec(spec);spec.loader.exec_module(sheets)
    print('Season sheets:', ', '.join(sheets.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_contextmenu', ROOT / 'migration/windows/ui/contextmenu.py')
    contextmenu = importlib.util.module_from_spec(spec);spec.loader.exec_module(contextmenu)
    print('Long-press menu:', ', '.join(contextmenu.install(skin)))
    print('Quality picker:', ', '.join(quality.install(skin)))
    print('Stream or download:', ', '.join(watch.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_favourites', ROOT / 'migration/windows/ui/favourites.py')
    favourites = importlib.util.module_from_spec(spec);spec.loader.exec_module(favourites)
    print('Favourites:', ', '.join(favourites.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_livetabs', ROOT / 'migration/windows/ui/livetabs.py')
    livetabs = importlib.util.module_from_spec(spec);spec.loader.exec_module(livetabs)
    print('Live tabs:', ', '.join(livetabs.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_liveedit', ROOT / 'migration/windows/ui/liveedit.py')
    liveedit = importlib.util.module_from_spec(spec);spec.loader.exec_module(liveedit)
    print('Live edit:', ', '.join(liveedit.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_player', ROOT / 'migration/windows/ui/player.py')
    player = importlib.util.module_from_spec(spec);spec.loader.exec_module(player)
    print('Video controls:', ', '.join(player.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_onboarding', ROOT / 'migration/windows/ui/onboarding.py')
    onboarding = importlib.util.module_from_spec(spec);spec.loader.exec_module(onboarding)
    print('First-run checklist:', ', '.join(onboarding.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_signin', ROOT / 'migration/windows/ui/signin.py')
    signin = importlib.util.module_from_spec(spec);spec.loader.exec_module(signin)
    print('Sign-in sheets:', ', '.join(signin.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_accountspage', ROOT / 'migration/windows/ui/accountspage.py')
    accountspage = importlib.util.module_from_spec(spec);spec.loader.exec_module(accountspage)
    print('Accounts:', ', '.join(accountspage.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_profilespage', ROOT / 'migration/windows/ui/profilespage.py')
    profilespage = importlib.util.module_from_spec(spec);spec.loader.exec_module(profilespage)
    print('Profiles:', ', '.join(profilespage.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_providerspage', ROOT / 'migration/windows/ui/providerspage.py')
    providerspage = importlib.util.module_from_spec(spec);spec.loader.exec_module(providerspage)
    print('Providers:', ', '.join(providerspage.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_driveaccountspage', ROOT / 'migration/windows/ui/driveaccountspage.py')
    driveaccountspage = importlib.util.module_from_spec(spec);spec.loader.exec_module(driveaccountspage)
    print('Google Drive accounts:', ', '.join(driveaccountspage.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_header', ROOT / 'migration/windows/ui/header.py')
    header = importlib.util.module_from_spec(spec);spec.loader.exec_module(header)
    spec = importlib.util.spec_from_file_location('windows_exitcard', ROOT / 'migration/windows/ui/exitcard.py')
    exitcard = importlib.util.module_from_spec(spec);spec.loader.exec_module(exitcard)
    print('Exit card:', ', '.join(exitcard.install(skin)) or 'already placed')
    print('Home top bar:', ', '.join(header.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_hubs', ROOT / 'migration/windows/ui/hubs.py')
    hubs = importlib.util.module_from_spec(spec);spec.loader.exec_module(hubs)
    print('Library and Search hubs:', ', '.join(hubs.install(skin)))
    print('Tab bar hides until the mouse reaches the bottom:', ', '.join(tabbar.install(skin)))
    spec = importlib.util.spec_from_file_location('windows_fullwidth', ROOT / 'migration/windows/ui/fullwidth.py')
    fullwidth = importlib.util.module_from_spec(spec);spec.loader.exec_module(fullwidth)
    print('Full width (every page still in the phone column):', ', '.join(fullwidth.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_addonbrowser', ROOT / 'migration/windows/ui/addonbrowser.py')
    addonbrowser = importlib.util.module_from_spec(spec);spec.loader.exec_module(addonbrowser)
    print('Add-ons window:', ', '.join(addonbrowser.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_settingscat', ROOT / 'migration/windows/ui/settingscat.py')
    settingscat = importlib.util.module_from_spec(spec);spec.loader.exec_module(settingscat)
    print('Kodi settings windows (chips on top, one column):', ', '.join(settingscat.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_keyboard', ROOT / 'migration/windows/ui/keyboard.py')
    keyboard = importlib.util.module_from_spec(spec);spec.loader.exec_module(keyboard)
    print('Text entry (typing on the PC keyboard, no on-screen keys):', ', '.join(keyboard.install(skin)) or 'already placed')
    spec = importlib.util.spec_from_file_location('windows_toasts', ROOT / 'migration/windows/ui/toasts.py')
    toasts = importlib.util.module_from_spec(spec);spec.loader.exec_module(toasts)
    print('Toasts (Elementum housekeeping and add-on updates are not drawn):', ', '.join(toasts.install(skin)) or 'none')
    print('Staged Windows Home; fixture metadata:', bool(args.fixture))


if __name__ == '__main__':
    main()
