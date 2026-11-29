"""Writes docs/design/notifications-redesign-mockups.html: the Notifications list and one detail sheet per notification style (owner, 2026-11-29).
Evidence class: MOCKUP (docs/design/APPLE-UI-POLICY.md section 9): HTML in a browser, not Kodi. Posters are colour placeholders (artwork comes from TMDb at runtime and is never committed).
usage: python3 -B scripts/mock_notifications_redesign.py"""
import html
import sys
from pathlib import Path

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parents[1] / 'docs/design/notifications-redesign-mockups.html'
e = html.escape

CSS = """
:root{--bg:#000;--s1:#1c1c1e;--s2:#2c2c2e;--grey:rgba(235,235,245,.6);--dim:rgba(235,235,245,.3);--sep:rgba(235,235,245,.16);
 --blue:#0a84ff;--bt:#4fa8ff;--green:#30d158;--orange:#ff9f0a;--red:#ff453a;--purple:#bf5af2}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0a0a0b;color:#fff;font-family:Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased;padding:32px 16px 64px}
.intro,.board,.notes{max-width:1240px;margin:0 auto}
.mk{display:inline-block;background:#ffd60a;color:#000;font-size:12px;font-weight:700;border-radius:6px;padding:3px 8px;margin-bottom:10px}
h1{font-size:34px;font-weight:800;letter-spacing:-.02em;margin-bottom:8px}
.intro p,.notes p,.notes li{color:#b4b4ba;font-size:15px;line-height:1.55;max-width:900px;margin-bottom:8px}
.notes ul{margin:4px 0 8px 22px}.notes b,.intro b{color:#fff}
.board{margin-top:34px;padding-top:16px;border-top:1px solid #26272b}
.board .n{color:var(--bt);font-size:13px;font-weight:700;letter-spacing:.06em}
.board h2{font-size:21px;font-weight:700;margin:2px 0 6px}
.board>p{color:var(--grey);font-size:14px;line-height:1.5;max-width:900px;margin-bottom:16px}
.shots{display:flex;gap:26px;flex-wrap:wrap;align-items:flex-start}
.slot{width:340px}
.cap{color:var(--grey);font-size:13px;line-height:1.45;margin-top:10px}.cap b{color:#fff}
.pframe{width:340px;aspect-ratio:402/874;border-radius:48px;padding:12px;background:linear-gradient(145deg,#3a3a3e,#151517 40%,#2a2a2d);box-shadow:0 30px 80px rgba(0,0,0,.6),inset 0 0 0 1.5px #4a4a4f}
.ps{position:relative;width:100%;height:100%;border-radius:38px;overflow:hidden;background:#000;padding:44px 14px 16px;font-size:14px}
.nav{display:flex;justify-content:space-between;align-items:center;height:34px}
.back{font-size:26px;color:#fff;font-weight:300;padding-left:2px}.clear{color:var(--bt);font-size:15px;font-weight:600}
.ps h3{font-size:31px;font-weight:800;letter-spacing:-.01em;margin:2px 0 10px}
.seg{display:flex;background:var(--s1);border-radius:11px;padding:3px;margin-bottom:6px}
.seg div{flex:1;text-align:center;padding:8px 0;border-radius:9px;font-size:12.5px;font-weight:600;color:var(--grey)}.seg div.on{background:#48484a;color:#fff}
.sec{color:var(--grey);font-size:12px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;margin:14px 6px 6px}
.grp{background:var(--s1);border-radius:14px;overflow:hidden}
.nr{position:relative;display:flex;gap:11px;align-items:flex-start;padding:11px 12px;min-height:58px}
.nr+.nr::before{content:"";position:absolute;top:0;left:61px;right:0;height:1px;background:var(--sep)}
.lead{width:38px;height:38px;border-radius:10px;flex:none;display:grid;place-items:center;font-size:17px;font-weight:800}
.po{width:38px;height:56px;border-radius:6px;flex:none;display:grid;place-items:center;font-size:12px;font-weight:800;color:rgba(255,255,255,.85)}
.nr .t{flex:1;min-width:0}.nr .t b{display:block;font-size:14.5px;font-weight:700;line-height:1.25}
.nr.read .t b{font-weight:600}
.nr .t>span{display:block;color:var(--grey);font-size:12.5px;line-height:1.35;margin-top:2px}
.nr .t em{display:inline-block;font-style:normal;color:var(--bt);font-size:12.5px;font-weight:700;margin-top:4px}
.nr .r{flex:none;text-align:right;color:var(--grey);font-size:11.5px;display:flex;flex-direction:column;align-items:flex-end;gap:5px;padding-top:2px}
.dot{width:8px;height:8px;border-radius:50%;background:var(--blue)}
.chip{display:inline-block;font-size:11px;font-weight:700;border-radius:6px;padding:1px 6px;margin-left:6px;vertical-align:1px}
.chip.n{background:rgba(235,235,245,.12);color:var(--grey)}.chip.r{background:rgba(255,69,58,.18);color:var(--red)}
.gi{background:rgba(10,132,255,.2);color:var(--bt)}.gg{background:rgba(48,209,88,.18);color:var(--green)}.go{background:rgba(255,159,10,.2);color:var(--orange)}
.gr{background:rgba(255,69,58,.2);color:var(--red)}.gp{background:rgba(191,90,242,.2);color:var(--purple)}.gn{background:rgba(142,142,147,.22);color:#c7c7cc}
.run .nr{align-items:center;padding:9px 12px;min-height:60px}
.run .po{width:30px;height:44px}
.ring{flex:none;width:30px;height:30px;border-radius:50%;background:conic-gradient(var(--blue) var(--p),rgba(235,235,245,.2) 0);-webkit-mask:radial-gradient(farthest-side,transparent 66%,#000 68%);mask:radial-gradient(farthest-side,transparent 66%,#000 68%)}
.next{display:flex;gap:8px;padding:8px 6px 0;font-size:12.5px;color:var(--grey)}.next b{color:var(--bt);font-weight:600}
.dimall{position:absolute;inset:0;background:rgba(0,0,0,.62)}
.ghost{opacity:.5}
.sheet{position:absolute;left:0;right:0;bottom:0;top:66px;background:var(--s2);border-radius:24px 24px 0 0;padding:8px 14px 14px;overflow:hidden}
.grab{width:36px;height:5px;border-radius:3px;background:rgba(235,235,245,.3);margin:0 auto 8px}
.xr{display:flex;justify-content:flex-end;height:30px;margin-bottom:2px}
.x{width:30px;height:30px;border-radius:50%;background:rgba(118,118,128,.32);display:grid;place-items:center;color:var(--grey);font-weight:800;font-size:13px}
.hero{display:flex;gap:12px;align-items:flex-start;margin-bottom:12px}
.hero .po{width:64px;height:94px;border-radius:8px;font-size:15px}
.hero .lead{width:56px;height:56px;border-radius:14px;font-size:24px}
.hero .t{flex:1;min-width:0}.hero .t b{display:block;font-size:19px;font-weight:800;line-height:1.2}
.hero .t span{display:block;color:var(--grey);font-size:12.5px;margin-top:5px;line-height:1.35}
.card{background:var(--s1);border-radius:13px;padding:11px 12px;margin-bottom:10px}
.card .k{color:var(--grey);font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;margin-bottom:5px}
.card p{font-size:13.5px;line-height:1.42}.card p+p{margin-top:6px}.card p.g{color:var(--grey);font-size:12.5px}
.banner{display:flex;gap:9px;align-items:center;border-radius:12px;padding:10px 12px;margin-bottom:10px;font-size:13px;line-height:1.35}
.banner b{display:block;font-size:13.5px}.banner.o{background:rgba(255,159,10,.15)}.banner.o i{color:var(--orange)}.banner.g{background:rgba(48,209,88,.14)}.banner.g i{color:var(--green)}
.banner.r{background:rgba(255,69,58,.15)}.banner.r i{color:var(--red)}.banner i{font-style:normal;font-weight:800;font-size:17px}
.tl{padding:2px 0}.tl div{display:flex;gap:9px;font-size:13px;line-height:1.35;padding:5px 0}
.tl small{flex:none;width:40px;color:var(--grey);font-size:12px;padding-top:1px}
.tl i{flex:none;width:9px;height:9px;border-radius:50%;margin-top:4px}.tl .b{background:var(--blue)}.tl .o{background:var(--orange)}.tl .g{background:var(--green)}.tl .r{background:var(--red)}
.acts{background:var(--s1);border-radius:13px;overflow:hidden;margin-bottom:10px}
.acts .a{position:relative;display:flex;gap:10px;align-items:center;padding:10px 12px;min-height:50px}
.acts .a+.a::before{content:"";position:absolute;top:0;left:12px;right:0;height:1px;background:var(--sep)}
.acts .a .t{flex:1;min-width:0}.acts .a b{display:block;font-size:14.5px;font-weight:600}.acts .a b.bl{color:var(--bt)}.acts .a span{display:block;color:var(--grey);font-size:12px;margin-top:1px;line-height:1.3}
.ch{color:var(--dim);font-size:17px;font-weight:600}
.prim{height:48px;border-radius:24px;background:#fff;color:#000;display:grid;place-items:center;font-weight:700;font-size:15.5px;margin-bottom:10px}
.sec2{height:46px;border-radius:23px;background:#48484a;color:#fff;display:grid;place-items:center;font-weight:700;font-size:15px;margin-bottom:10px}
.mini{display:flex;gap:10px;align-items:center;padding:8px 12px}.mini+.mini{border-top:1px solid var(--sep)}
.mini .po{width:30px;height:44px;border-radius:5px;font-size:10px}.mini .t{flex:1;min-width:0}.mini b{display:block;font-size:13.5px;font-weight:600;line-height:1.25}.mini span{display:block;color:var(--grey);font-size:12px;margin-top:1px}
.mini .v{color:var(--grey);font-size:12px;flex:none;text-align:right}.mini .lead{width:30px;height:30px;border-radius:8px;font-size:13px}
.mono{font-family:ui-monospace,Menlo,monospace;font-size:11px;line-height:1.4;color:var(--grey);word-break:break-all}
.log{padding:8px 12px}.log+.log{border-top:1px solid var(--sep)}.log small{display:block;color:var(--grey);font-size:11px;margin-bottom:2px}
.two{display:flex;gap:8px;margin-bottom:10px}.two div{flex:1;height:44px;border-radius:22px;background:#48484a;display:grid;place-items:center;font-size:14px;font-weight:700}
.lay{display:flex;gap:30px;flex-wrap:wrap}
.hit{position:relative;width:250px;background:var(--s1);border-radius:10px}
.hit .row{height:86px;border-bottom:1px solid var(--sep);padding:10px 12px;font-size:12.5px;position:relative}
.hit .row b{display:block;font-size:13.5px}.hit .row span{color:var(--grey)}
.hit .zone{position:absolute;left:0;right:0;border:2px solid;border-radius:6px}
.hit .z1{background:rgba(255,69,58,.22);border-color:var(--red)}
.hit .zg{border-color:var(--green);background:rgba(48,209,88,.10)}
table{border-collapse:collapse;width:100%;max-width:1180px;margin:8px 0 16px;font-size:13px}
th,td{border:1px solid #2a2b30;padding:8px 10px;text-align:left;vertical-align:top;line-height:1.45}th{background:#16171a;color:#d8d8de}td{color:#b4b4ba}
code{background:#16171a;padding:1px 5px;border-radius:4px;font-size:12px;color:#e8e8ee}
"""

POSTERS = {
    'steel': ('#1d4e89', '#0b1f3a', 'MS'), 'cliff': ('#8c6d1f', '#2b2208', 'CB'), 'hunger': ('#7a1f1f', '#250909', 'HG'),
    'dune': ('#9b5a1a', '#2d1a08', 'DU'), 'paw': ('#2e6b4f', '#0c2419', 'PP'), 'dark': ('#4a3a7a', '#171028', 'TD'),
}


def poster(key, cls='po'):
    a, b, init = POSTERS[key]
    return '<div class="%s" style="background:linear-gradient(160deg,%s,%s)">%s</div>' % (cls, a, b, init)


def lead(glyph, tone, cls='lead'):
    return '<div class="%s %s">%s</div>' % (cls, tone, glyph)


def row(left, title, text, time, unread=False, chips='', fix='', read=False):
    return ('<div class="nr%s">%s<div class="t"><b>%s%s</b><span>%s</span>%s</div><div class="r">%s%s<span style="color:var(--dim);font-size:16px">›</span></div></div>' % (
        ' read' if read else '', left, e(title), chips, e(text), ('<em>%s ›</em>' % e(fix)) if fix else '', e(time), '<div class="dot"></div>' if unread else ''))


def phone(inner):
    return '<div class="pframe"><div class="ps">%s</div></div>' % inner


def head(title='Notifications', tab='All'):
    tabs = ''.join('<div class="%s">%s</div>' % ('on' if t == tab else '', t) for t in ('All', 'General', 'Downloads', 'Problems'))
    return ('<div class="nav"><span class="back">‹</span><span class="clear">Clear All</span></div><h3>%s</h3><div class="seg">%s</div>' % (e(title), tabs))


def running():
    return ('<div class="sec">Running now</div><div class="grp run">'
            '<div class="nr">%s<div class="t"><b>Dune: Part Two</b><span>4K · 20.9 MB/s · 5 min left</span></div><div class="ring" style="--p:64%%"></div></div>'
            '<div class="nr">%s<div class="t"><b>Man Of Steel</b><span>Copying to Drive · 38 %%</span></div><div class="ring" style="--p:38%%"></div></div></div>'
            '<div class="next"><span>Up next: 2 more downloads</span><b>Library status</b></div>') % (poster('dune'), poster('steel'))


def sheet(inner, behind=''):
    return phone('<div class="ghost">%s</div><div class="dimall"></div><div class="sheet"><div class="grab"></div><div class="xr"><div class="x">✕</div></div>%s</div>' % (behind, inner))


def tech(sub='What the app logged · Share log'):
    return '<div class="acts"><div class="a"><div class="t"><b>Technical details</b><span>%s</span></div><div class="ch">›</div></div></div>' % e(sub)


def slot(frame, caption):
    return '<div class="slot">%s<div class="cap">%s</div></div>' % (frame, caption)


def board(letter, title, text, slots):
    return '<section class="board"><div class="n">%s</div><h2>%s</h2><p>%s</p><div class="shots">%s</div></section>' % (letter, e(title), text, ''.join(slots))


BEHIND = '<div class="nav"><span class="back">‹</span></div><h3>Notifications</h3>'


def build():
    out = []
    # ---- A: the list
    today = ''.join([
        row(lead('◆', 'gn'), 'Elementum', 'Nothing found for that search', '13m', unread=True),
        row(lead('!', 'gr'), 'Sign in to Google Drive again', 'Copies and preparation are waiting for it', '16m', unread=True, chips='<span class="chip r">×11</span>', fix='Fix'),
        row(lead('↓', 'gi'), 'Update available: build 827', 'Tap to see what is new and install it', '29m', unread=True),
        row(lead('◇', 'gp'), '6 add-on updates', 'Elementum, Streaming, TMDb Helper and 3 more', '3h', read=True),
    ])
    earlier = ''.join([
        row(poster('cliff'), 'The Further Mis-Adventures of Cliff Booth (2026)', 'Removed 2 duplicate sources from the list', '14h', read=True),
        row(poster('hunger'), 'The Hunger Games: Sunrise on the Reaping (2026)', 'Sources checked', '14h', read=True),
        row(lead('✓', 'gg'), 'Uploaded to Google Drive', '3 videos are now in Kodi Downloads', '1d', read=True),
    ])
    a1 = phone(head() + running() + '<div class="sec">Today</div><div class="grp">' + today + '</div>')
    a2 = phone('<div class="nav"><span class="back">‹</span><span class="clear">Clear All</span></div><div class="sec" style="margin-top:2px">Earlier</div><div class="grp">' + earlier +
               row(lead('✓', 'gg'), 'Import finished', 'Your backup was restored: 4 profiles, 212 favourites', '2d', read=True) +
               row(lead('i', 'go'), 'AI Upscale test queued', 'It starts between conversions. Keep Kodi open and the phone plugged in.', '2d', read=True) + '</div>')
    a3 = phone(head(tab='Problems') + '<div class="sec">Needs you</div><div class="grp">' +
               row(lead('!', 'gr'), 'Sign in to Google Drive again', 'Copies and preparation are waiting for it', '16m', unread=True, chips='<span class="chip r">×11</span>', fix='Fix') +
               row(poster('steel'), "Man Of Steel is waiting", 'AllDebrid blocked the sign-in from this network. It tries again by itself.', '1d', fix='See what to do') +
               '</div><div class="sec">Resolved</div><div class="grp">' +
               row(lead('!', 'go'), 'Downloads stopped', 'The service started again by itself', '3d', read=True) + '</div>')
    a4 = phone(head(tab='Downloads') + '<div class="sec">Today</div><div class="grp">' +
               row(lead('✓', 'gg'), 'Uploaded to Google Drive', '3 videos are now in Kodi Downloads', '1d', read=True) + '</div>' +
               '<div style="text-align:center;margin-top:90px;color:var(--grey);font-size:13px;line-height:1.5;padding:0 30px"><b style="display:block;color:#fff;font-size:17px;margin-bottom:6px">That is all</b>Running downloads stay at the top of All.</div>')
    out.append(board('A · THE LIST', 'Same top bar, a clean list under it',
                     'The Notifications top (back, Clear All, the large title and the All / General / Downloads / Problems bar) is unchanged. Underneath: the Running now cards keep their poster, the speed line and the progress ring '
                     '(the ring and "20.9 MB/s" stay). Messages are one grouped card per day: a coloured tile for what it is (blue download, green done, red or orange problem, purple add-on, grey for everything else) '
                     'or the title\'s poster when the notice names a movie or show. Titles are white sentence case (the yellow ALL CAPS comes from other add-ons and is cleaned), wrap to two or three lines and are never cut off; '
                     'one summary line under each says what happened in plain words; time and the unread dot sit on the right with a chevron, so the whole row reads as tappable.',
                     [slot(a1, '<b>A1 · All.</b> Running now, then Today. Unread rows are bold with a blue dot; "Fix ›" stays on the problem it can fix.'),
                      slot(a2, '<b>A2 · Scrolled to Earlier.</b> A named movie shows its poster; long titles wrap.'),
                      slot(a3, '<b>A3 · Problems.</b> What needs you first, with a plain line each; resolved ones below.'),
                      slot(a4, '<b>A4 · Downloads.</b> Only download and Drive messages; the running cards stay on All.')]))
    # ---- B: tap areas
    one = ''.join('<div class="row"><b>%s</b><span>%s</span></div>' % (t, s) for t, s in (('Elementum', 'Not Found'), ('Sign in to Google Drive again', 'Copies and preparation wait for it'), ('Update available: build 827', 'Tap to update')))
    old = '<div class="hit">%s<div class="zone z1" style="top:0;height:190px"></div></div>' % one
    new = '<div class="hit">%s<div class="zone zg" style="top:0;height:86px"></div><div class="zone zg" style="top:86px;height:86px"></div><div class="zone zg" style="top:172px;height:86px"></div></div>' % one
    out.append('<section class="board"><div class="n">B · THE TAPS</div><h2>Why you had to tap lower, and the fix</h2><p>The notification page is built from stacked pieces (title, text, Fix, end). The tap area of a row is one button with a fixed extra reach (it was sized for the tallest possible row), '
               'so on a normal row it reaches about 208 units (77 pt) into the row below it: deeper than a whole one-line row. Only the first row (Elementum) has nothing above it, which is why only it opened. '
               'Not checked on the phone: the cause is read from the page code (<code>notifications_skin.message</code>, the tap of height <code>h + 4*TEXT_LINE + 6 + 70 + END_H</code>) and matches your description; the fix is rig-checked.</p>'
               '<div class="lay"><div><div class="hit-h" style="font-size:13px;margin-bottom:6px"><b>Today</b> <span style="color:var(--grey)">one row\'s tap area (red) lies over the next rows</span></div>%s</div>'
               '<div><div style="font-size:13px;margin-bottom:6px"><b>New</b> <span style="color:var(--grey)">every row is exactly its own tap area (green), at least 44 pt tall</span></div>%s</div></div>'
               '<p style="margin-top:12px;color:#b4b4ba">New rule for the page: each piece of a row (title part, text part, Fix part, end part) carries its own full-width button of exactly its own height, all opening the same notification; the Fix button stays on top of its own part. '
               'No button reaches beyond its piece. A row is never shorter than 118 units (44 pt).</p></section>' % (old, new))
    # ---- C: title notice
    c1 = sheet('<div class="hero">%s<div class="t"><b>The Further Mis-Adventures of Cliff Booth (2026)</b><span>General · 14 h ago · from the streaming search</span></div></div>'
               '<div class="card"><div class="k">What happened</div><p>While looking for sources for this movie, 2 repeated links were removed from the list. Nothing is wrong and nothing was lost.</p></div>'
               '<div class="prim">Open movie</div><div class="two"><div>Download</div><div>Play</div></div>' % poster('cliff') + tech(), BEHIND)
    c2 = sheet('<div class="hero">%s<div class="t"><b>The Hunger Games: Sunrise on the Reaping (2026)</b><span>General · 14 h ago · from the streaming search</span></div></div>'
               '<div class="card"><div class="k">What happened</div><p>The streaming search mentioned this movie but gave no details. It is usually just a progress note while sources are checked.</p><p class="g">Shown instead of an empty box.</p></div>'
               '<div class="prim">Open movie</div><div class="two"><div>Download</div><div>Play</div></div>' % poster('hunger') + tech(), BEHIND)
    out.append(board('C · A NOTICE THAT NAMES A MOVIE OR SHOW', 'The poster, plain words, then what you can do with the title',
                     'Today these show no picture and then the unrelated log lines. The page gets the title\'s poster (the app already finds posters for downloads, <code>transfer_artwork</code>), the title cleaned to sentence case and one plain "What happened" card. '
                     'Open, Download and Play go to the same pages as everywhere else. Posters in these mockups are colour placeholders: the real ones come from TMDb at runtime and are never stored in the repository.',
                     [slot(c1, '<b>C1.</b> A message with text.'), slot(c2, '<b>C2.</b> A title with no message: it still says something useful.')]))
    # ---- D: engine message
    d1 = sheet('<div class="hero">%s<div class="t"><b>Elementum</b><span>General · 13 min ago · source engine</span></div></div>'
               '<div class="card"><div class="k">What happened</div><p>Elementum looked for a match in its sources and found nothing for the last search.</p></div>'
               '<div class="card"><div class="k">What you can try</div><p>Search again in a minute: new releases often appear later.</p><p>Pick another version in Choose a version.</p></div>'
               '<div class="acts"><div class="a"><div class="t"><b class="bl">Open Download problems</b><span>Everything that stopped, in one place</span></div><div class="ch">›</div></div></div>' % lead('◆', 'gn') + tech(), BEHIND)
    out.append(board('D · A MESSAGE FROM THE SOURCE ENGINE', 'A one-word toast becomes a sentence and two things to try',
                     'Kodi add-ons send short toasts ("Not Found", "Failed"). The page translates the known ones (<code>notice_help</code> table) and adds the search that was running when it appeared; an unknown toast shows its own words under "What happened" and hides "What you can try".',
                     [slot(d1, '<b>D1.</b> "Not Found" explained.')]))
    # ---- E: problem with a poster
    e1 = sheet('<div class="hero">%s<div class="t"><b>Man Of Steel is waiting</b><span>Problem · 1 d ago · Google Drive copy</span></div></div>'
               '<div class="banner o"><i>◔</i><div><b>Waiting, not stopped</b>It tries again by itself; nothing needs doing unless it keeps waiting.</div></div>'
               '<div class="card"><div class="k">What happened</div><p>AllDebrid blocked the sign-in from this network. Copies wait and carry on by themselves once it lets them in.</p></div>'
               '<div class="card"><div class="k">What the app did</div><div class="tl"><div><small>07:10</small><i class="b"></i>Started copying it to Google Drive</div><div><small>12:18</small><i class="o"></i>Waited its turn behind the other downloads</div><div><small>12:18</small><i class="o"></i>AllDebrid refused the sign-in; the next try is in about 5 minutes</div></div></div>'
               '<div class="prim">Retry now</div>' % poster('steel'), BEHIND)
    e2 = sheet('<div class="acts"><div class="a"><div class="t"><b class="bl">Open Accounts</b><span>Check AllDebrid is signed in</span></div><div class="ch">›</div></div>'
               '<div class="a"><div class="t"><b>Open Download problems</b><span>Everything that stopped, in one place</span></div><div class="ch">›</div></div></div>' + tech(), BEHIND)
    out.append(board('E · A PROBLEM THAT NAMES A MOVIE', 'Poster, what state it is in, what the app did in plain steps, then the fixes',
                     'This is the Man Of Steel notice. The raw log lines (one line cut off with an ellipsis today) are replaced by three plain steps with times; the orange banner says whether you need to act. '
                     'Fixes (Retry now, Open Accounts, Open Download problems) keep today\'s actions. The page is taller than the screen, so it scrolls; E2 is the part below.',
                     [slot(e1, '<b>E1.</b> The top of the page.'), slot(e2, '<b>E2.</b> Scrolled: the other fixes and Technical details.')]))
    # ---- F: google sign in
    f1 = sheet('<div class="hero">%s<div class="t"><b>Sign in to Google Drive again</b><span>Problem · 16 min ago · happened 11 times</span></div></div>'
               '<div class="banner r"><i>!</i><div><b>Needs you</b>Copies and preparation are paused until you sign in.</div></div>'
               '<div class="card"><div class="k">What happened</div><p>Google signed the app out of your Drive. Nothing was deleted; waiting items start by themselves once you sign in.</p></div>'
               '<div class="card"><div class="k">Waiting for it · 3</div><div style="margin:4px -12px -11px"><div class="mini">%s<div class="t"><b>Man Of Steel</b><span>Copy to Drive</span></div></div><div class="mini">%s<div class="t"><b>Dune: Part Two</b><span>Preparing for AirPlay</span></div></div><div class="mini">%s<div class="t"><b>Paw Patrol: The Movie</b><span>Preparing for AirPlay</span></div></div></div></div>'
               '<div class="prim">Sign in to Google Drive</div>' % (lead('!', 'gr'), poster('steel'), poster('dune'), poster('paw')), BEHIND)
    out.append(board('F · SIGN IN AGAIN', 'One page for the notice that repeats: what is waiting, one button that fixes it',
                     'The ×11 repeats fold into one line ("happened 11 times"). The page lists what is waiting on it with posters, and the single primary button is the fix.', [slot(f1, '<b>F1.</b> Needs you: one primary button.')]))
    # ---- G: app update
    g1 = sheet('<div class="hero">%s<div class="t"><b>Kodi iOS r10, build 827</b><span>Update · 29 min ago</span></div></div>'
               '<div class="card"><div class="k">Your version</div><p>Build 825 is installed. Build 826 was replaced by 827, so only the newest is listed.</p></div>'
               '<div class="card"><div class="k">What is new</div><div class="tl"><div><i class="g"></i>Sports: source rows show picture size and speed</div><div><i class="g"></i>Game info under the sources</div><div><i class="g"></i>Sports opens on the first tap</div></div><p class="g">From the release notes. If a build has none, this card is left out.</p></div>'
               '<div class="prim">Update now</div><div class="sec2">Remind me later</div>' % lead('↓', 'gi') + tech('What the app logged'), BEHIND)
    out.append(board('G · APP UPDATE', 'Which build, what changed, one button',
                     'Several "available" notices fold into the newest. "Update now" is what tapping the old notice did. The What is new list comes from the release notes of the build (the workflow can put the notes in the release text).', [slot(g1, '<b>G1.</b> Update available.')]))
    # ---- H: addons
    def addon(name, a, b, tone='gp'):
        return '<div class="mini">%s<div class="t"><b>%s</b></div><div class="v">%s → %s</div></div>' % (lead('◇', tone), name, a, b)
    h1 = sheet('<div class="hero">%s<div class="t"><b>6 add-on updates</b><span>General · 3 h ago</span></div></div>'
               '<div class="card"><div class="k">What happened</div><p>Newer versions of 6 add-ons are available. Updating keeps them working with the sources they read.</p></div>'
               '<div class="card" style="padding:0">%s</div><div class="prim">Update all</div>' % (lead('◇', 'gp'),
               ''.join([addon('Elementum', '0.1.58', '0.1.59'), addon('Streaming', '7.2.1', '7.2.2'), addon('TMDb Helper', '6.18.1', '6.18.2'), addon('ResolveURL', '5.1.40', '5.1.41'), addon('Trakt', '3.7.0', '3.7.1'), addon('Skin helpers', '1.4.0', '1.4.1')])) + tech('What the app logged'), BEHIND)
    out.append(board('H · ADD-ON UPDATES', 'Each add-on with its versions; one button to update them all',
                     'Names and versions are sample data in this mockup; the real list comes from the add-on updater.', [slot(h1, '<b>H1.</b> Add-on updates.')]))
    # ---- I: uploaded
    i1 = sheet('<div class="hero">%s<div class="t"><b>Uploaded to Google Drive</b><span>Downloads · 1 d ago</span></div></div>'
               '<div class="banner g"><i>✓</i><div><b>Done</b>3 videos are in Kodi Downloads and ready to watch.</div></div>'
               '<div class="card" style="padding:0"><div class="mini">%s<div class="t"><b>Man Of Steel</b><span>2160p · 14.2 GB</span></div></div><div class="mini">%s<div class="t"><b>Dune: Part Two</b><span>1080p · 6.1 GB</span></div></div><div class="mini">%s<div class="t"><b>Paw Patrol: The Movie</b><span>1080p · 3.4 GB</span></div></div></div>'
               '<div class="prim">Open Library</div>' % (lead('✓', 'gg'), poster('steel'), poster('dune'), poster('paw')) + tech('What the app logged'), BEHIND)
    out.append(board('I · FINISHED', 'Good news is short and shows what arrived',
                     'The posters and sizes come from the copies themselves; "Open Library" goes to Library status.', [slot(i1, '<b>I1.</b> Uploaded to Google Drive.')]))
    # ---- J: technical details
    j1 = sheet('<div class="hero">%s<div class="t"><b>Technical details</b><span>Man Of Steel is waiting</span></div></div>'
               '<div class="card"><div class="k">What the app did</div><div class="tl"><div><small>07:10</small><i class="b"></i>Copy started</div><div><small>12:18</small><i class="o"></i>Tries again after the other downloads</div><div><small>12:18</small><i class="o"></i>AllDebrid blocked this sign-in</div></div></div>'
               '<div class="card" style="padding:0"><div class="log"><small>12:18:04 · AllDebrid</small><div class="mono">Man Of Steel: AllDebrid blocked this sign-in; open the AllDebrid email to allow this network</div></div><div class="log"><small>12:18:03 · copy</small><div class="mono">retry scheduled in 300 s</div></div></div>'
               '<div class="two"><div>Share log</div><div>Copy</div></div><p style="color:var(--grey);font-size:12px;line-height:1.4">Only the lines about this notification are shown. The full log is in the shared file.</p>' % lead('i', 'gn'), BEHIND)
    out.append(board('J · TECHNICAL DETAILS', 'Only the lines about this notice, in order, with the raw text wrapped',
                     'Today this area lists whatever was logged at the same minute (a Crew version check, a TMDb Helper error), which is why it explains nothing. It now shows the app\'s own plain steps first, '
                     'then the raw lines that belong to this notification (matched by title and time window, nothing unrelated), wrapped in full and never cut with "…". Share log and Copy stay.', [slot(j1, '<b>J1.</b> The shared detail sheet.')]))
    # ---- notes
    notes = ('<section class="notes"><div class="n" style="color:var(--bt);font-size:13px;font-weight:700;letter-spacing:.06em;margin-top:34px">FOR THE CODING AGENT</div><h2 style="font-size:21px;margin:2px 0 8px">What each style needs</h2>'
             '<table><tr><th>Style</th><th>Page</th><th>Data it needs</th><th>Actions (all exist today)</th></tr>'
             '<tr><td>General from another add-on (movie or show named)</td><td>C</td><td>cleaned title, poster (<code>transfer_artwork</code>), message text, add-on, time</td><td>Open movie / show, Download, Play</td></tr>'
             '<tr><td>General toast (Elementum "Not Found")</td><td>D</td><td>known-toast table in <code>notice_help</code>, the text itself</td><td>Open Download problems</td></tr>'
             '<tr><td>Problem naming a title</td><td>E</td><td>poster, <code>notice_help.explain</code> (happened, fixes, timeline)</td><td>Retry now, Open Accounts, Open Download problems</td></tr>'
             '<tr><td>Problem, repeated (Drive sign-in)</td><td>F</td><td>repeat count, what is waiting (Library index entries in the waiting states)</td><td>Sign in to Google Drive</td></tr>'
             '<tr><td>App update</td><td>G</td><td>build, installed build, release notes</td><td>Update now (today\'s tap action)</td></tr>'
             '<tr><td>Add-on updates</td><td>H</td><td>add-on names and versions from the updater</td><td>Update all (today\'s action)</td></tr>'
             '<tr><td>Drive upload done</td><td>I</td><td>the videos and posters from the Library index</td><td>Open Library status</td></tr>'
             '<tr><td>Anything else (import finished, AI Upscale, info)</td><td>C layout with a tile instead of a poster</td><td>title, text</td><td>its saved action</td></tr></table>'
             '<p><b>Do not change</b> how notifications are created, grouped, folded or marked read, the Running now cards, their rings and speeds, or the top bar. Only how rows look, how taps are sized and what the detail pages show.</p>'
             '<ul><li>Reuse <code>status_ui</code> helpers, the sheet frame of the approved status sheet (grabber, ✕, <code>SURFACE2</code>), <code>notice_help.explain</code>, <code>notice_models</code>, <code>transfer_artwork.describe</code>, <code>notices.excerpt</code> (extend it to match by title) and the tokens in policy section 4.3; add no new colour, radius or font size.</li>'
             '<li>Text is never cut: wrap rows and cards to the lines they need (<code>lines_in</code>), the rule of DEC-050; a longest-title render in the desktop rig must show no "…".</li>'
             '<li>Every tap target at least 118 x 118 units, each piece of a row with its own exact-height button (board B).</li>'
             '<li>Yellow ALL CAPS titles from other add-ons: strip the colour markup and set sentence case in the row and the page (keep the original in Technical details).</li>'
             '<li>Check in the desktop Kodi rig (<code>kodi_rig.py</code>) with real long text, label screenshots as rig, and ask for a device check. This file is a mockup only.</li></ul>'
             '<p><b>To decide before coding:</b> the details are drawn as the existing bottom sheet (same frame as the approved status sheet). If you would rather have them as full pages, the content is identical.</p></section>')
    intro = ('<div class="intro"><span class="mk">MOCKUP</span><h1>Notifications: a cleaner list and a page for every kind of notice</h1>'
             '<p>Owner, 2026-11-29: the notification logic works and stays; the look of the list, the taps and the detail pages change. Mockup in a browser (not Kodi, not the phone); posters are placeholders. '
             'Keeps: the top bar, the Running now cards with progress rings and speeds. Changes: the list under the bar (A), the tap areas (B), and nine detail pages (C to J) that replace the raw log lines with plain words, a poster for movies and a clear next step.</p></div>')
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Notifications redesign mockups</title><style>%s</style></head><body>%s%s%s</body></html>'
            % (CSS, intro, ''.join(out), notes))


if __name__ == '__main__':
    OUT.write_text(build(), encoding='utf-8')
    print(OUT)
