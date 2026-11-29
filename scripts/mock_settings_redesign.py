"""Writes docs/design/settings-redesign-mockups.html: every Settings page redone in the iOS Settings pattern (menus inside menus, inset grouped lists, grey values, pickers,
the detail level as a row, add-on settings as a menu instead of tabs). Owner, 2026-11-29: "i want a full redesign ... full mocks of all pages before u code them".
Evidence class: MOCKUP (docs/design/APPLE-UI-POLICY.md section 9): HTML in a browser, not Kodi. Setting names and values are examples of what Kodi and the add-ons really have.
usage: python3 -B scripts/mock_settings_redesign.py"""
import html
import sys
from pathlib import Path

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parents[1] / 'docs/design/settings-redesign-mockups.html'
e = html.escape

CSS = """
:root{--bg:#000;--s1:#1c1c1e;--s2:#2c2c2e;--grey:rgba(235,235,245,.6);--dim:rgba(235,235,245,.3);--sep:rgba(235,235,245,.16);
 --blue:#0a84ff;--bt:#4fa8ff;--green:#30d158;--orange:#ff9f0a;--red:#ff453a;--purple:#bf5af2;--teal:#64d2ff;--pink:#ff375f;--silver:#8e8e93}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0a0a0b;color:#fff;font-family:Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased;padding:32px 16px 64px}
.intro,.board,.notes{max-width:1280px;margin:0 auto}
.mk{display:inline-block;background:#ffd60a;color:#000;font-size:12px;font-weight:700;border-radius:6px;padding:3px 8px;margin-bottom:10px}
h1{font-size:34px;font-weight:800;letter-spacing:-.02em;margin-bottom:8px}
.intro p,.notes p,.notes li{color:#b4b4ba;font-size:15px;line-height:1.55;max-width:920px;margin-bottom:8px}
.notes ul{margin:4px 0 8px 22px}.notes b,.intro b{color:#fff}
.board{margin-top:34px;padding-top:16px;border-top:1px solid #26272b}
.board .n{color:var(--bt);font-size:13px;font-weight:700;letter-spacing:.06em}
.board h2{font-size:21px;font-weight:700;margin:2px 0 6px}
.board>p{color:var(--grey);font-size:14px;line-height:1.5;max-width:920px;margin-bottom:16px}
.shots{display:flex;gap:26px;flex-wrap:wrap;align-items:flex-start}
.slot{width:340px}
.cap{color:var(--grey);font-size:13px;line-height:1.45;margin-top:10px}.cap b{color:#fff}
.pframe{width:340px;aspect-ratio:402/874;border-radius:48px;padding:12px;background:linear-gradient(145deg,#3a3a3e,#151517 40%,#2a2a2d);box-shadow:0 30px 80px rgba(0,0,0,.6),inset 0 0 0 1.5px #4a4a4f}
.ps{position:relative;width:100%;height:100%;border-radius:38px;overflow:hidden;background:#000;padding:46px 14px 14px;font-size:14px}
.nav{display:flex;justify-content:space-between;align-items:center;height:36px;margin-bottom:2px}
.back{font-size:15px;color:var(--bt);font-weight:600;display:flex;align-items:center;gap:2px}.back i{font-style:normal;font-size:24px;font-weight:300;line-height:1}
.navt{font-size:16px;font-weight:700;position:absolute;left:0;right:0;text-align:center;top:52px;pointer-events:none}
.act{color:var(--bt);font-size:15px;font-weight:600}
.ps h3{font-size:31px;font-weight:800;letter-spacing:-.01em;margin:4px 2px 10px}
.search{background:var(--s2);border-radius:11px;height:36px;display:flex;align-items:center;gap:8px;padding:0 10px;color:var(--grey);font-size:15px;margin-bottom:12px}
.sh{color:var(--grey);font-size:12px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;margin:16px 8px 6px}
.grp{background:var(--s1);border-radius:14px;overflow:hidden}
.row{position:relative;display:flex;align-items:center;gap:10px;min-height:46px;padding:8px 12px}
.row+.row::before{content:"";position:absolute;top:0;left:12px;right:0;height:1px;background:var(--sep)}
.row.ic+.row.ic::before{left:58px}
.tile{width:30px;height:30px;border-radius:8px;flex:none;display:grid;place-items:center;font-size:15px;font-weight:700;color:#fff}
.row .t{flex:1 1 auto;min-width:0}.row .t b{display:block;font-weight:500;font-size:13.5px;line-height:1.28;white-space:nowrap}
.row .t span{display:block;color:var(--grey);font-size:12.5px;line-height:1.35;margin-top:1px}
.row .v{color:var(--grey);font-size:13.5px;text-align:right;line-height:1.28;flex:0 0 auto;white-space:nowrap}
.row .ch{color:var(--dim);font-size:17px;font-weight:600;flex:none;margin-left:-4px}
.row.off .t b{color:rgba(235,235,245,.62)}.row.off .v{color:rgba(235,235,245,.42)}
.row.blue .t b{color:var(--bt)}.row.red .t b{color:var(--red)}
.tg{flex:none;width:46px;height:28px;border-radius:14px;background:#39393d;position:relative}
.tg::after{content:"";position:absolute;top:2px;left:2px;width:24px;height:24px;border-radius:50%;background:#fff}
.tg.on{background:var(--green)}.tg.on::after{left:20px}
.foot{color:var(--grey);font-size:12.5px;line-height:1.4;margin:6px 10px 0}
.sl{display:block;padding:11px 12px 14px}.sl .top{display:flex;justify-content:space-between;font-size:13.5px;font-weight:500}.sl .top span{color:var(--grey);font-weight:400}
.track{position:relative;height:4px;border-radius:2px;background:rgba(235,235,245,.22);margin:15px 6px 0}.track i{position:absolute;left:0;top:0;bottom:0;background:var(--blue);border-radius:2px}
.track em{position:absolute;top:-10px;width:24px;height:24px;border-radius:50%;background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.5);margin-left:-12px}
.sw{width:22px;height:22px;border-radius:50%;border:1px solid rgba(255,255,255,.35);flex:none}
.prof{display:flex;gap:12px;align-items:center;background:var(--s1);border-radius:14px;padding:12px;margin-bottom:6px}
.prof .av{width:54px;height:54px;border-radius:50%;background:#7b88c4;display:grid;place-items:center;font-weight:700;font-size:20px;flex:none}
.prof b{display:block;font-size:17px}.prof span{display:block;color:var(--grey);font-size:12.5px;margin-top:2px}
.dim{position:absolute;inset:0;background:rgba(0,0,0,.6)}
.sheet{position:absolute;left:0;right:0;bottom:0;background:var(--s2);border-radius:24px 24px 0 0;padding:8px 14px 16px}
.grab{width:36px;height:5px;border-radius:3px;background:rgba(235,235,245,.3);margin:0 auto 8px}
.sheet h4{font-size:17px;font-weight:700;text-align:center;margin-bottom:10px}
.sheet .grp{background:var(--s1)}
.ck{color:var(--bt);font-size:17px;font-weight:700;flex:none}
.stp{display:flex;gap:0;background:var(--s2);border-radius:9px;overflow:hidden;flex:none}.stp div{width:42px;height:30px;display:grid;place-items:center;font-size:18px;font-weight:600}.stp div+div{border-left:1px solid var(--sep)}
.cards{display:flex;gap:10px;margin-bottom:8px}.cards .c{flex:1;background:var(--s1);border-radius:12px;padding:9px 10px;font-size:12.5px;line-height:1.35;color:var(--grey)}.cards .c b{display:block;color:#fff;font-size:14px;margin-bottom:2px}
.prim{height:46px;border-radius:23px;background:#fff;color:#000;display:grid;place-items:center;font-weight:700;font-size:15.5px;margin-top:10px}
.lock{display:flex;gap:9px;align-items:center;padding:10px 12px;font-size:13.5px;color:var(--grey);line-height:1.35}
.tree{display:flex;gap:14px;flex-wrap:wrap;align-items:stretch}
.tree .col{background:#121214;border:1px solid #26272b;border-radius:12px;padding:12px 14px;min-width:210px;max-width:290px;flex:1}
.tree .col h5{font-size:12px;letter-spacing:.06em;color:var(--bt);margin-bottom:6px;text-transform:uppercase}
.tree .col li{color:#c8c8ce;font-size:13px;line-height:1.5;margin-left:16px}
.tree .arrow{align-self:center;color:#55565c;font-size:26px}
table{border-collapse:collapse;width:100%;max-width:1180px;margin:8px 0 16px;font-size:13px}
th,td{border:1px solid #2a2b30;padding:8px 10px;text-align:left;vertical-align:top;line-height:1.45}th{background:#16171a;color:#d8d8de}td{color:#b4b4ba}
code{background:#16171a;padding:1px 5px;border-radius:4px;font-size:12px;color:#e8e8ee}
"""

GLYPH = {'skin': ('✎', 'var(--purple)'), 'interface': ('◐', 'var(--blue)'), 'custom': ('≡', '#d1d1d6'), 'player': ('▶', 'var(--green)'), 'media': ('▤', 'var(--orange)'), 'library': ('▣', 'var(--blue)'),
         'upscale': ('✦', 'var(--purple)'), 'drive': ('☁', 'var(--blue)'), 'fav': ('★', 'var(--orange)'), 'update': ('↓', 'var(--green)'), 'recover': ('✚', 'var(--red)'), 'services': ('⌁', 'var(--teal)'),
         'system': ('⚙', 'var(--silver)'), 'display': ('▭', 'var(--blue)'), 'audio': ('♪', 'var(--orange)'), 'input': ('⌨', 'var(--silver)'), 'network': ('≋', 'var(--teal)'), 'power': ('ϟ', 'var(--green)'),
         'addons': ('◇', 'var(--purple)'), 'logging': ('☰', 'var(--silver)'), 'videos': ('▶', 'var(--blue)'), 'discs': ('◎', 'var(--silver)'), 'language': ('A', 'var(--teal)'), 'subs': ('cc', 'var(--green)'),
         'pictures': ('▨', 'var(--orange)'), 'general': ('⚙', 'var(--silver)'), 'widgets': ('▦', 'var(--blue)'), 'keys': ('⚿', 'var(--orange)'), 'tv': ('▭', 'var(--purple)'), 'play': ('▶', 'var(--green)'),
         'sort': ('⇅', 'var(--teal)'), 'expert': ('✦', 'var(--red)'), 'other': ('☰', 'var(--silver)'), 'trakt': ('T', 'var(--red)'), 'excl': ('⊘', 'var(--orange)'), 'scrob': ('◉', 'var(--green)'), 'sync': ('⟳', 'var(--blue)'), 'regional': ('◍', 'var(--blue)'),
         'screensaver': ('▭', 'var(--teal)'), 'lock': ('⛨', 'var(--orange)'), 'search': ('⌕', 'var(--silver)'), 'about': ('i', 'var(--silver)')}


def tile(key):
    g, c = GLYPH[key]
    return '<div class="tile" style="background:%s">%s</div>' % (c, e(g))


def row(label, value='', chev=False, key=None, sub='', toggle=None, off=False, cls=''):
    left = tile(key) if key else ''
    right = ''
    if value:
        right += '<div class="v">%s</div>' % e(value)
    if toggle is not None:
        right += '<div class="tg%s"></div>' % (' on' if toggle else '')
    if chev:
        right += '<div class="ch">›</div>'
    return '<div class="row%s%s%s">%s<div class="t"><b>%s</b>%s</div>%s</div>' % (' ic' if key else '', ' off' if off else '', (' ' + cls) if cls else '', left, e(label),
                                                                                  ('<span>%s</span>' % e(sub)) if sub else '', right)


def slider(label, value, pct):
    return '<div class="sl"><div class="top">%s<span>%s</span></div><div class="track"><i style="width:%d%%"></i><em style="left:%d%%"></em></div></div>' % (e(label), e(value), pct, pct)


def grp(*rows):
    return '<div class="grp">%s</div>' % ''.join(rows)


def sh(text):
    return '<div class="sh">%s</div>' % e(text)


def foot(text):
    return '<div class="foot">%s</div>' % e(text)


def phone(inner):
    return '<div class="pframe"><div class="ps">%s</div></div>' % inner


def nav(back='Settings', right='', title=''):
    return '<div class="nav"><div class="back"><i>‹</i>%s</div>%s%s</div>' % (e(back), ('<div class="act">%s</div>' % e(right)) if right else '', ('<div class="navt">%s</div>' % e(title)) if title else '')


def page(back, title, body, right=''):
    return phone(nav(back, right) + '<h3>%s</h3>' % e(title) + body)


def sheet_over(behind, title, body, top):
    if behind.startswith('<div class="pframe"><div class="ps">'):      # the page behind the sheet is drawn without its own phone frame
        behind = behind[len('<div class="pframe"><div class="ps">'):-len('</div></div>')]
    return phone('<div style="opacity:.45">%s</div><div class="dim"></div><div class="sheet" style="top:%dpx"><div class="grab"></div><h4>%s</h4>%s</div>' % (behind, top, e(title), body))


def slot(frame, cap):
    return '<div class="slot">%s<div class="cap">%s</div></div>' % (frame, cap)


def board(letter, title, text, slots):
    return '<section class="board"><div class="n">%s</div><h2>%s</h2><p>%s</p><div class="shots">%s</div></section>' % (letter, e(title), text, ''.join(slots))


def build():
    out = []
    # ---- A: map
    out.append('<section class="board"><div class="n">A · HOW IT IS ORGANISED</div><h2>Menus inside menus, like iOS Settings: one list per page, no tabs</h2>'
               '<p>Every page is a list. A row with a chevron opens the next list; a row with a switch or a grey value changes right there or in a small picker. The tabs and pills at the top of today\'s pages '
               '(Library / General / Videos, General / Widgets / Library / API Keys) become rows in a menu, one level up, so nothing is hidden sideways and nothing is cut off.</p>'
               '<div class="tree"><div class="col"><h5>1 · Settings</h5><ul><li>Account card</li><li>Skin, Interface, Customisation</li><li>Player, Media, Library, AI Upscale</li><li>Services, System, PVR, Games</li><li>Google Drive, Favourites, Updates, Recovery</li><li>Detail level</li></ul></div>'
               '<div class="arrow">›</div><div class="col"><h5>2 · A section</h5><ul><li>System: Display, Audio, Input, Network, Power saving, Add-ons, Logging</li><li>Player: Videos, Discs, Language, Subtitles, Pictures</li><li>Media, Interface, Services, PVR, Games the same way</li></ul></div>'
               '<div class="arrow">›</div><div class="col"><h5>3 · A category</h5><ul><li>Groups of rows (inset cards)</li><li>Switch, value, slider, colour, text, action rows</li><li>A group\'s footer explains it</li></ul></div>'
               '<div class="arrow">›</div><div class="col"><h5>4 · A picker</h5><ul><li>A small sheet of choices with a tick</li><li>Number: stepper or slider</li><li>Text: the iPhone keyboard</li></ul></div></div>'
               '<div class="tree" style="margin-top:14px"><div class="col"><h5>Add-on settings</h5><ul><li>Settings › System › Add-ons › an add-on, or its own Settings button</li></ul></div><div class="arrow">›</div>'
               '<div class="col"><h5>The add-on page</h5><ul><li>Its icon, name, version</li><li>Its categories as rows (what the tabs were)</li><li>Cancel and Done</li></ul></div><div class="arrow">›</div><div class="col"><h5>A category</h5><ul><li>Same list as any category</li></ul></div></div></section>')
    # ---- C: sections
    level = sh('Detail') + grp(row('Settings level', 'Standard', True)) + foot('Standard shows what most people need. Expert shows every Kodi setting.')
    system = grp(row('Display', '', True, 'display'), row('Audio', '', True, 'audio'), row('Input', '', True, 'input'), row('Network', '', True, 'network'),
                 row('Power saving', '', True, 'power'), row('Add-ons', '', True, 'addons'), row('Logging', '', True, 'logging'))
    player = grp(row('Videos', '', True, 'videos'), row('Discs', '', True, 'discs'), row('Language', '', True, 'language'), row('Subtitles', '', True, 'subs'), row('Pictures', '', True, 'pictures'))
    out.append(board('C · A SECTION', 'The category pills become a menu: just the name, an icon and a chevron',
                     'System, Player, Media, Interface, Services, PVR and Games all use this one page. No grey side text (owner: it only wrapped and added noise): the row is the name. One line under the list says what the section is for, and the Settings level row sits at the bottom (the Settings home page is not changed in this round).',
                     [slot(page('Settings', 'System', system + foot('Display, sound, input and the rest of how Kodi runs on this iPhone.') + level), '<b>C1.</b> System.'),
                      slot(page('Settings', 'Player', player + foot('How videos, music and pictures play, and which languages and subtitles they use.') + level), '<b>C2.</b> Player.')]))
    # ---- D: leaf pages
    display = (sh('General') + grp(row('Monitor', 'Default', True), row('Display mode', 'Full screen', True, off=True), row('Resolution', '1206 × 2622', False)) + foot('The iPhone picks the resolution; it cannot be changed.') +
               sh('Refresh rate') + grp(row('3:2 pulldown refresh rates', toggle=False, off=True), row('Double refresh rates', toggle=False, off=True)) + foot('These need a display that can change its refresh rate. This iPhone cannot, so they are off.') +
               sh('Stereoscopic 3D') + grp(row('Stereoscopic 3D mode', 'Disabled', True), row('Preferred mode', 'Same as movie', True)))
    subtitles = (grp(row('Test subtitles', 'Try these settings', True, cls='blue')) + foot('Opens a black player with sample subtitles. Change anything there, then apply it to every video.') + sh('Appearance') + grp(row('Position', 'Bottom', True), row('Font', 'DejaVu Sans', True), row('Size', '42', True), row('Style', 'Normal', True)) +
                 sh('Colour') + grp(row('Colour', '#FFFFFFFF', True, ), row('Border colour', '#FF000000', True)) +
                 sh('Effects') + grp(slider('Opacity', '100 %', 100), slider('Border size', '25 %', 25), slider('Blur', '0 %', 0), row('Background', 'None', True)))
    videos = (sh('Actions') + grp(row('Play next video automatically', toggle=True), row('Skip steps', '9 steps', True), row('Skip delay', '750 ms', True)) +
              sh('Playback') + grp(row('Sync playback to display', toggle=False), row('Minimise black bars', 'Off', True), row('Display 4:3 videos as', 'Normal', True)) +
              sh('Processing') + grp(row('Render method', 'Auto detect', True), row('Hardware acceleration (VTBox)', toggle=True)) + foot('Turn this off only if videos show wrong colours or stutter.'))
    out.append(board('D · A CATEGORY PAGE', 'Inset groups with a header and a footer; values in grey; the whole label always shows',
                     'Replaces Kodi\'s flat rows. A <b>choice</b> shows its value in grey with a chevron and opens a picker (board E); a <b>switch</b> toggles in place; a <b>slider</b> is two lines (label and value above, slider below) '
                     'so it is wide enough to use; a <b>colour</b> shows its swatch. Every row is <b>one line</b> in a smaller text (13 pt): long names are shortened ("Hardware acceleration (VTBox)") and long values move into the picker (Skip steps shows "9 steps"). '
                     'A row Kodi has switched off stays readable (65 % grey) and says why in its second line or the footer. There is no tab strip and no pill in the header: back, and the title.',
                     [slot(page('System', 'Display', display), '<b>D1.</b> Display (System).'), slot(page('Player', 'Subtitles', subtitles), '<b>D2.</b> Subtitles: sliders and colours.'),
                      slot(page('Player', 'Videos', videos), '<b>D3.</b> Videos: one line each.')]))
    # ---- E: pickers
    base_disp = page('System', 'Display', display)
    def crow(name, on=False, line=''):
        return '<div class="row"><div class="t"><b>%s</b>%s</div>%s</div>' % (e(name), ('<span>%s</span>' % e(line)) if line else '', '<div class="ck">✓</div>' if on else '')
    pick1 = sheet_over(base_disp, 'Monitor', grp(crow('Default', True), crow('Built-in display')) + '<div class="foot" style="text-align:center">Tap a choice. It is saved at once.</div>', 470)
    behind_v = page('Player', 'Videos', videos)
    circ = lambda g, dim=False: '<div style="width:62px;height:62px;border-radius:50%%;background:var(--s1);display:grid;place-items:center;font-size:30px;font-weight:400;line-height:1;%s">%s</div>' % ('color:rgba(235,235,245,.3)' if dim else '', g)
    pick2 = sheet_over(behind_v, 'Skip delay', '<div style="text-align:center;font-size:54px;font-weight:800;margin:8px 0 14px">1000</div>'
                       '<div style="display:flex;gap:22px;justify-content:center">%s%s</div><div class="foot" style="text-align:center;margin-top:14px">From 0 to 3000 · steps of 250 · saved as you tap</div>' % (circ('−'), circ('+')), 450)
    pick3 = sheet_over(behind_v, 'Skip steps', grp(row('-10 min', toggle=True), row('-5 min', toggle=True), row('-3 min', toggle=True), row('-60 s', toggle=True), row('-30 s', toggle=True), row('-10 s', toggle=False), row('+10 s', toggle=True)) +
                       '<div class="foot" style="text-align:center">Each switch is saved when you flip it.</div>', 300)
    out.append(board('E · PICKERS (UPDATED)', 'Every picker is the same plain sheet: a checkmark list, a number stepper, or switches. No Cancel or Done',
                     'Owner, 2026-11-29: the level picker "could be cleaner" and Cancel / Done are not needed because settings save as they change. So every picker follows the level picker (board L): a choice shows a blue checkmark on the one in use '
                     '(no arrows, no "Current" word), one short line at most, tap a row and the sheet closes. A number (E2) shows its value large with a dark grey minus and plus (the same buttons as the subtitle test) and its range; each tap saves. '
                     'A multi-choice (E3) is a list of switches that save as they flip. Swipe down or tap outside to close any of them. A very long list (languages) scrolls inside the same sheet.',
                     [slot(pick1, '<b>E1.</b> A choice (Monitor).'), slot(pick2, '<b>E2.</b> A number (Skip delay): new, was built without a mockup.'), slot(pick3, '<b>E3.</b> A multi-choice (Skip steps).')]))
    # ---- F: level (updated 2026-11-29)
    cat_level = page('Player', 'Videos', grp(row('Play next video automatically', '', True), row('Skip steps', '', True), row('Skip delay', '1000', True)) + '<div style="height:12px"></div>' +
                     grp(row('Display refresh rate', 'Off', True), row('Sync playback to display', toggle=False)) + '<div style="height:12px"></div>' + grp(row('Settings level', 'Standard', True)))
    sec_level = page('Settings', 'Player', player + foot('How videos, music and pictures play, and which languages and subtitles they use.') + '<div style="height:6px"></div>' + grp(row('Settings level', 'Standard', True, 'general')) +
                     foot('Standard shows the settings most people need.'))
    out.append(board('F · SETTINGS LEVEL (UPDATED)', 'The level is one row at the bottom of a page; the picker is board L',
                     'Built version: a category page that has settings hidden by the level (or is not on Standard) ends with a <b>Settings level</b> row showing the current level (F1). Tapping it opens the picker from board L. '
                     'The old "8 more settings in Expert · Show" line is gone. <b>To decide:</b> F2 shows the same row at the bottom of each section page (Player, System ...), so the level can be changed without opening a category. '
                     'Say yes and it is added there too; say no and it stays only on category pages.',
                     [slot(cat_level, '<b>F1.</b> Built: the row on a category page.'), slot(sec_level, '<b>F2.</b> Option: the same row on a section page.')]))
    # ---- G: add-on settings
    tmdb = (phone(nav('Settings') +
                  '<div style="text-align:center;margin:6px 0 12px"><div style="width:68px;height:68px;border-radius:16px;background:linear-gradient(145deg,#01b4e4,#0d253f);margin:0 auto 8px;display:grid;place-items:center;font-weight:800">T</div>'
                  '<b style="font-size:20px">TMDb Helper</b><div style="color:var(--grey);font-size:12.5px;margin-top:2px">Version 6.18.1 · Settings</div></div>' +
                  grp(row('General', 'Language, artwork', True, 'general'), row('Widgets', '', True, 'widgets'), row('Library', 'Kodi library', True, 'library'), row('API Keys', '2 set', True, 'keys')) +
                  foot('Changes save as you make them.')))
    tmdb_general = page('TMDb Helper', 'General', sh('Language') + grp(row('MPAA rating prefix', '', True), row('Language and country', 'English (US)', True), row('Ignore region release filter', toggle=False),
                                                              row('English plot fallback', toggle=False)) + sh('Artwork') + grp(row('TMDb artwork quality', 'Highest', True), row('Prefer fallbacks in English', toggle=False)) +
                        sh('Local information') + grp(row('Details from the Kodi library', 'Disabled', True), row('Refresh cached library details', '', False, cls='blue')) + foot('Adds text to the start of the MPAA rating. Cached items need to be refreshed.'), 'Done')
    trakt = page('Add-ons', 'Trakt', sh('Account') + grp(row('User', 'your-trakt-name', False), row('Authorise your Trakt account', '', True, cls='blue')) +
                 foot('How do I authorize the Trakt add-on to access my trakt.tv account?') + sh('Sync') + grp(row('Exclusions', '', True, 'excl'), row('Scrobbling', 'On', True, 'scrob'), row('Synchronisation', 'Every 6 hours', True, 'sync')) +
                 sh('Connection') + grp(row('Override proxy', toggle=False), row('Proxy URI', '', False, off=True), row('Proxy port', '0', False, off=True), row('Username', '', False, off=True), row('Password', '', False, off=True)) +
                 foot('Proxy fields turn on with Override proxy.') + sh('Advanced') + grp(slider('Startup delay (s)', '0', 0), row('Enable debug mode', toggle=False)))
    umb = page('Add-ons', 'Umbrella', sh('Appearance') + grp(row('Icon package', 'Umbrella', True), row('Menu icon type', 'Traditional', True), row('Provider labels, e.g. (IMDb)', toggle=True), row('Highlight colour', 'FFFFFF33', True)) +
               sh('Language') + grp(row('API language', 'English', True), row('Certification country', 'United States', True), row('Certification prefix', '', True)) +
               sh('Movie years') + grp(row('Movie year sort order', 'Popular', True), row('TMDb movie years: min votes', '500', True), row('IMDb movie years: min votes', '10000', True),
                                      row('API language for original titles', toggle=True)))
    out.append(board('G · ADD-ON SETTINGS', 'The add-on\'s tabs become a menu; every add-on gets the same pages',
                     'TMDb Helper, Trakt, Umbrella, Elementum and every other add-on use the same window, so one design covers them all. The page opens with the add-on\'s icon, name and version, then its categories as rows '
                     '(what were the General / Widgets / Library / API Keys tabs); each row opens a normal category page (G2 to G4). Owner, 2026-11-29: no Cancel and Done; every change saves as it is made and Back is how you finish. '
                     'Rows Kodi greys out until another setting is on (Proxy URI) stay readable and say what turns them on.',
                     [slot(tmdb, '<b>G1.</b> The add-on page: no tabs.'), slot(tmdb_general, '<b>G2.</b> A category (TMDb Helper › General).'), slot(trakt, '<b>G3.</b> Trakt: grouped, with dependent rows dimmed.'),
                      slot(umb, '<b>G4.</b> Umbrella: one line each.')]))
    # ---- L: level picker, second version (owner 2026-11-29: "2 could be cleaner")
    def level_row(name, line, on=False):
        return '<div class="row"><div class="t"><b>%s</b><span>%s</span></div>%s</div>' % (e(name), e(line), '<div class="ck">✓</div>' if on else '')
    behind = (nav('Player') + '<h3>Videos</h3>' + grp(row('Play next video automatically', '', True), row('Skip steps', '', True), row('Skip delay', '1000', True)) + '<div style="height:12px"></div>' +
                   grp(row('Display refresh rate', 'Off', True), row('Sync playback to display', toggle=False)) + '<div class="grp" style="margin-top:10px">' + row('Settings level', 'Standard', True) + '</div>')
    pick = lambda current, note: sheet_over(behind, 'Settings level', grp(level_row('Basic', 'Only what most people use', current == 'Basic'), level_row('Standard', 'The usual settings', current == 'Standard'),
                                                                        level_row('Advanced', 'More, for people who tune things', current == 'Advanced'), level_row('Expert', 'Every Kodi setting', current == 'Expert')) +
                                            '<div class="foot">%s</div>' % e(note), 360)
    out.append(board('L · SETTINGS LEVEL, CLEANER', 'The level picker: a checkmark instead of "Current", one short line each, no arrows',
                     'The first picker used chevrons (they mean "opens something") and a "Current" word, and the Expert line wrapped onto two lines. Now it is a plain choice list like iOS: a blue checkmark on the level in use, '
                     'one short line under each name, tap a row and the sheet closes (no Cancel needed: swipe down or tap outside). The note under the list changes with the level, so the warning only shows when Expert is on.',
                     [slot(pick('Standard', 'Standard shows the settings most people need.'), '<b>L1.</b> Standard is on.'), slot(pick('Expert', 'Expert shows every Kodi setting. Some of them can break playback.'), '<b>L2.</b> Expert is on: the warning appears.')]))
    # ---- M: add-on page, second version (owner 2026-11-29: no Cancel / Done, the category list cleaner)
    def addon_head(name, sub, glyph, grad):
        return ('<div style="text-align:center;margin:4px 0 14px"><div style="width:72px;height:72px;border-radius:17px;background:%s;margin:0 auto 9px;display:grid;place-items:center;font-weight:800;font-size:26px">%s</div>'
                '<b style="font-size:21px">%s</b><div style="color:var(--grey);font-size:12.5px;margin-top:3px">%s</div></div>') % (grad, glyph, e(name), e(sub))
    addon = phone(nav('Settings') + addon_head('TMDb Helper', 'Version 6.18.1', 'T', 'linear-gradient(145deg,#01b4e4,#0d253f)') +
                  grp(row('General', '', True, 'general', sub='Language, region, artwork'), row('Widgets', '', True, 'widgets', sub='Lists on your Home screen'), row('Library', '', True, 'library', sub='Kodi library and updates'),
                      row('API keys', '', True, 'keys', sub='TMDb, Trakt, Fanart')) + '<div style="height:10px"></div>' +
                  grp(row('Sync', '', True, 'sync', sub='Trakt and watched status'), row('Players', '', True, 'play', sub='Where videos open from'), row('Other', '', True, 'other', sub='Everything else'), row('Expert', '', True, 'expert', sub='For troubleshooting')) +
                  foot('Changes save as you make them. Back when you are done.'))
    cat = page('TMDb Helper', 'General', sh('Language') + grp(row('MPAA rating prefix', '', True), row('Language and country', 'English', True), row('Ignore region release filter', toggle=True),
                                                           row('Fallback English plot', toggle=False)) + sh('Artwork') + grp(row('TMDb artwork quality', 'Highest', True), row('Prefer fallbacks in English', toggle=False)) +
               sh('Local information') + grp(row('Details from Kodi library', 'Disabled', True), row('Refresh cached details', '', False, cls='blue')) + foot('Each switch is saved the moment you flip it.'))
    out.append(board('M · ADD-ON PAGE, CLEANER', 'No Cancel or Done; the category list has icons and one grey line of what is inside',
                     'Owner, 2026-11-29: settings save as they are changed, and Back is the way out (undoing a change is just changing it back), so Cancel and Done are gone from both pages. '
                     'The category list was flat rows with "15 settings" on each; now each row has an icon tile like iOS Settings, the name, and one grey line saying what is inside (written from the add-on\'s own setting names), then a chevron. '
                     'The add-on\'s icon, name and version sit above, as on iOS\'s app settings pages. The category page (M2) is the same page as every other category, with nothing at the bottom.',
                     [slot(addon, '<b>M1.</b> The add-on page.'), slot(cat, '<b>M2.</b> A category: nothing at the bottom, a switch saves when flipped.')]))
    # ---- H: customisation
    cust = page('Settings', 'Customisation', sh('Configure') + grp(row('Customise shortcuts and widgets', '', True), row('Focus widgets on startup', toggle=False)) +
                sh('Menu') + grp(row('Position', 'Top', True), row('Appearance', 'Text', True), row('Header', 'Date', True)) + sh('Spotlight') + grp(row('Slide', toggle=False), row('Button', 'Info', True)) +
                foot('How the Home and Library pages look and which rows they show.'))
    posterb = page('Customisation', 'Poster badges', sh('Badges') + grp(row('Show rating badge', toggle=True), row('Show new-episode badge', toggle=True), row('Show downloaded badge', toggle=False)) + foot('Small marks on posters.'))
    out.append(board('H · CUSTOMISATION', 'The pages that already look like Settings get the same rows',
                     'Customisation, Poster badges, Video controls, Tabs and rows, Info page and View types keep their contents; only the row look changes to match (grey values, chevrons, inset groups, footers).',
                     [slot(cust, '<b>H1.</b> Customisation.'), slot(posterb, '<b>H2.</b> A sub-page with switches.')]))
    # ---- I: search and states
    srch = phone('<div class="nav"><div class="back"><i>‹</i>Settings</div></div><h3>Search</h3><div class="search" style="color:#fff">⌕ subtitle<span style="margin-left:auto;color:var(--grey)">✕</span></div>' +
                 sh('Player › Subtitles') + grp(row('Size', '42', True), row('Font', 'Default DejaVu Sans', True), row('Background type', 'No background', True)) + sh('Player › Language') + grp(row('Preferred subtitle language', 'Original', True)) +
                 sh('Add-ons') + grp(row('OpenSubtitles', '', True, 'addons')))
    states = page('Player', 'Discs', sh('Blu-ray') + grp(row('Play Blu-ray discs with menus', toggle=False, off=True, sub='No Blu-ray drive')) + foot('This iPhone has no disc drive, so disc settings are read-only.') +
                  sh('Reset') + grp(row('Reset above settings to default', '', False, cls='red')) + foot('Asks first. Only the settings above are reset.'))
    out.append(board('I · SEARCH AND STATES', 'Search shows the page each result lives on; unavailable and destructive rows follow one rule',
                     'Search keeps working across every page (results grouped by where they are, each opening its picker or page). A row that cannot be used says why in a second line; a reset or other destructive row is red and asks first. '
                     'Nothing is dimmed below 65 % (today\'s 30 % is unreadable).', [slot(srch, '<b>I1.</b> Settings search.'), slot(states, '<b>I2.</b> Unavailable and destructive rows.')]))
    # ---- J: subtitle test
    sample = '<div style="position:absolute;left:0;right:0;bottom:%dpx;text-align:center;padding:0 22px"><span style="font-size:%dpx;color:%s;%s">This is how subtitles look.</span></div>'
    def player(rows_html, tab, size, color, extra_css):
        tabs = '<div style="display:flex;gap:8px;margin:2px 0 8px">%s</div>' % ''.join('<div style="flex:1;text-align:center;background:%s;color:%s;border-radius:18px;padding:8px 0;font-size:13px;font-weight:600">%s</div>' % (('#fff', '#000') if i == tab else ('var(--s2)', '#e5e5ea')) + (t,) if False else '<div style="flex:1;text-align:center;background:%s;color:%s;border-radius:18px;padding:8px 0;font-size:13px;font-weight:600">%s</div>' % (('#fff' if i == tab else 'var(--s2)'), ('#000' if i == tab else '#e5e5ea'), t) for i, t in enumerate(('Text', 'Colour', 'Background')))
        return phone('<div style="position:absolute;left:0;right:0;top:0;background:var(--s1);border-radius:0 0 22px 22px;padding:46px 14px 16px"><div style="display:flex;justify-content:space-between;color:var(--bt);font-size:15px;font-weight:600;height:30px"><span>Cancel</span><b style="color:#fff">Test subtitles</b><span>Preview</span></div>' + tabs + '<div class="grp">' + rows_html + '</div><div class="prim" style="margin-top:10px">Apply to all videos</div></div>' +
                     sample % (60, size, color, extra_css))
    btn = '<div style="width:34px;height:34px;border-radius:50%%;background:var(--s1);display:grid;place-items:center;font-weight:700;font-size:18px">%s</div>'
    dimmed = lambda g, d: g if not d else '<span style="color:rgba(235,235,245,.3)">%s</span>' % g
    step = lambda label, val, arrows=False, dec_dim=False, inc_dim=False: '<div class="row"><div class="t"><b>%s</b></div><div class="v">%s</div><div style="display:flex;gap:8px">%s%s</div></div>' % (label, val, btn % dimmed('‹' if arrows else '−', dec_dim), btn % dimmed('›' if arrows else '+', inc_dim))
    j1 = player(step('Size', '42') + step('Font', 'Default', True, True) + step('Position', 'Screen bottom', True) + step('Style', 'Normal', True, True), 0, 18, '#fff', 'text-shadow:0 0 3px #000,0 0 3px #000')
    j2 = player(step('Colour', 'Yellow', True) + step('Opacity', '100 %') + step('Border size', '25 %') + step('Border colour', 'Black', True), 1, 18, '#ffd60a', 'text-shadow:0 0 3px #000,0 0 3px #000')
    j3 = player(step('Background', 'Box', True) + step('Colour', 'Black', True) + step('Opacity', '70 %') + step('Blur', '0 %', False, True), 2, 18, '#fff', 'background:rgba(0,0,0,.7);padding:3px 8px;border-radius:4px')
    out.append(board('J · TEST SUBTITLES', 'A button opens a black player with sample subtitles: three tabs on a panel at the top',
                     'Owner: "a button that opens a black video player that has text as subtitles and we could test different styles ... then apply to all", and "position can be with size, font too; colour and border together". '
                     '<b>Test subtitles</b> (a row of Player) plays a black sample with a sample subtitle, drawn by Kodi itself. The panel is at the <b>top</b> (Kodi draws subtitles at the bottom of the screen, where a bottom panel would hide them) '
                     'and has three tabs: <b>Text</b> (size, font, position, style), <b>Colour</b> (colour, opacity, border size and colour) and <b>Background</b> (type, colour, opacity, blur). Numbers (size, opacity, border size, blur) step with − and +; choices (font, position, style, colour, background) switch with ‹ and ›; the sample changes at once. '
                     '<b>Preview</b> slides the panel away to see the whole screen (a Top of screen position needs it) and becomes <b>Controls</b>. <b>Apply to all videos</b> keeps the values (Kodi has one subtitle style for every video); Cancel puts everything back. <b>Updated 2026-11-29:</b> every − + ‹ › button is the same dark grey circle with its symbol exactly in the middle (an end of the range only dims the symbol), and choice values are short ("Screen bottom", "Default") so nothing ends in dots.',
                     [slot(j1, '<b>J1.</b> Text.'), slot(j2, '<b>J2.</b> Colour (and border).'), slot(j3, '<b>J3.</b> Background.')]))
    # ---- K: every other page
    regional = page('Interface', 'Regional', sh('Language') + grp(row('Language', 'English', True), row('Region', 'USA (12h)', True), row('Character set', 'Default', True)) + sh('Format') + grp(row('Timezone country', 'United States', True), row('Timezone', 'America/New_York', True), row('Short date', 'MM/DD/YYYY', True), row('Time format', '12 hour', True)) + foot('How dates, times and numbers are written.'))
    control = page('Services', 'Control', sh('Web server') + grp(row('Allow remote control via HTTP', toggle=False), row('Port', '8080', True, off=True), row('Username', 'kodi', True, off=True), row('Password', '', True, off=True)) +
                   foot('Port, username and password turn on with the switch above.') + sh('Remote control') + grp(row('Allow other programs to control', toggle=False), row('Allow other systems to control', toggle=False)))
    network = page('System', 'Network', sh('Connection') + grp(row('Use HTTP proxy server', toggle=False), row('Proxy type', 'HTTP', True, off=True), row('Server', '', True, off=True), row('Port', '8080', True, off=True)) +
                   sh('Name') + grp(row('Device name', 'Kodi iOS', True)) + foot('The name other devices see.'))
    out.append(board('K · THE OTHER PAGES', 'Yes: the same pages cover every settings page, Kodi\'s own and every add-on\'s',
                     'The category pages are generated from Kodi\'s own list of settings, so every category in System, Player, Media, Interface, Services, PVR and Games, and every add-on\'s settings, get this layout with no per-page drawing. '
                     'The pages I drew first were the ones from your screenshots; K1 to K3 show three more with other kinds of rows (a dependent group, text and number fields, a long list). The list of what is covered is in the notes.',
                     [slot(regional, '<b>K1.</b> Interface › Regional.'), slot(control, '<b>K2.</b> Services › Control: dependent rows.'), slot(network, '<b>K3.</b> System › Network.')]))
    # ---- notes
    notes = ('<section class="notes"><div class="n" style="color:var(--bt);font-size:13px;font-weight:700;letter-spacing:.06em;margin-top:34px">FOR THE CODING AGENT</div><h2 style="font-size:21px;margin:2px 0 8px">How it is built, and what does not change</h2>'
             '<p><b>Why this needs new windows.</b> Kodi draws its settings pages from a few row templates (button, switch, spinner, slider, edit, colour). They cannot wrap a long label, cannot colour a value differently from its label, cannot round a group\'s corners '
             'and cannot open a picker. I tested label wrapping in the desktop rig: it is not supported on those templates. So category pages, add-on pages and pickers are drawn by our own windows (like Profiles, Accounts and the section pages already are), '
             'reading and writing the settings through Kodi\'s own APIs, so every page and every add-on is covered without per-page work.</p>'
             '<p><b>What is covered.</b></p><table><tr><th>Section</th><th>Categories (all use the category page)</th></tr>'
             '<tr><td>System</td><td>Display, Audio, Input, Network, Power saving, Add-ons, Logging</td></tr>'
             '<tr><td>Player</td><td>Videos, Discs, Language, Subtitles, Pictures (Subtitles also gets the test player)</td></tr>'
             '<tr><td>Media</td><td>Library, Videos, Music, Pictures, Games, file lists</td></tr>'
             '<tr><td>Interface</td><td>Skin, Regional, Screensaver, Master lock, Startup window</td></tr>'
             '<tr><td>Services</td><td>General, Control, Weather, UPnP, AirPlay, ...</td></tr>'
             '<tr><td>PVR and Games</td><td>All their categories</td></tr>'
             '<tr><td>Every add-on</td><td>The add-on page, then its categories (TMDb Helper, Trakt, Umbrella, Elementum, any other)</td></tr>'
             '<tr><td>Skin and Customisation</td><td>Fuse\'s own list pages (skin_list_page) and Customisation: same row look, same pickers</td></tr></table>'
             '<table><tr><th>Piece</th><th>Source of the content</th><th>Writes with</th></tr>'
             '<tr><td>Category pages (Display, Subtitles, Videos ...)</td><td><code>Settings.GetCategories</code> and <code>Settings.GetSettings</code> (JSON-RPC): label, help text, type, options, min / max, level, whether it is enabled</td><td><code>Settings.SetSettingValue</code></td></tr>'
             '<tr><td>Add-on settings</td><td>the add-on\'s <code>resources/settings.xml</code> (categories, groups, settings, dependencies) and its <code>strings.po</code> labels</td><td><code>xbmcaddon.Addon.setSetting</code> on Done</td></tr>'
             '<tr><td>Section pages</td><td>existing <code>section_page.py</code> / <code>section_rows.py</code> (icons, summaries)</td><td>-</td></tr>'
             '<tr><td>Settings level</td><td><code>Settings.GetSettingValue(&quot;general.settinglevel&quot;)</code></td><td><code>Settings.SetSettingValue</code></td></tr>'
             '<tr><td>Text, password, file and folder, colour</td><td>Kodi\'s own dialogs (keyboard, file browser), opened from the row</td><td>the dialog</td></tr></table>'
             '<ul><li>Reuse <code>settings_page</code> (row, card, header helpers, switch and chevron textures), <code>section_rows</code>, <code>choice_sheet</code> (the picker sheet), <code>status_ui</code>; add no new colour, radius or font size (policy section 4).</li>'
             '<li>Every row at least 118 x 118 units and <b>one line</b> in a smaller text (13 pt, <code>p_foot</code>; owner: wrapping rows are worse): the app shortens the long names it knows (a small table: "Hardware acceleration (VTBox)") and moves long values into the picker; an unknown add-on label that still does not fit gets a second line rather than being cut (DEC-050), which should be rare. Disabled rows no dimmer than 65 %; tap targets per row, exactly its own size (as in the Notifications fix).</li>'
             '<li>The Settings home page (the old board B) is not changed in this round: the Settings level row sits at the bottom of each section page instead.</li><li>Landscape (video OSD settings) and Fuse\'s own dialogs stay as they are.</li>'
             '<li>Roll out in steps: the shared row look and the picker first, then category pages, then add-on pages. Each step is a pull request with desktop-rig screenshots with the longest real labels (Umbrella), and a device check.</li></ul>'
             '<p><b>To decide:</b> (1) the Standard / Expert row (board F; now at the bottom of each section page) or keep a pill; (2) decided: no Cancel and Done on add-on pages (settings save as they change, Back is the way out); was: whether they stay (Kodi only saves add-on settings on OK); (3) an "unsaved changes" mark on the add-on page.</p></section>')
    intro = ('<div class="intro"><span class="mk">MOCKUP</span><h1>Settings: one iOS-style design for every page</h1>'
             '<p>Owner, 2026-11-29: the settings pages are hard to read (tabs and pills hard to see, flat rows, "…" everywhere) and should follow Apple\'s Settings: menus inside menus. '
             'Mockup in a browser (not Kodi, not the phone). The names and values are examples of real Kodi and add-on settings. Nothing is coded yet; this is for approval.</p></div>')
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Settings redesign mockups</title><style>%s</style></head><body>%s%s%s</body></html>'
            % (CSS, intro, ''.join(out), notes))


if __name__ == '__main__':
    OUT.write_text(build(), encoding='utf-8')
    print(OUT)
