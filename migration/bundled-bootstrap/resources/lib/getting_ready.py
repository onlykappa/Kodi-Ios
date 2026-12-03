"""The "Getting Kodi ready" screen: shown only on the first open, while the one-time set-up runs (owner-approved docs/design/getting-ready-mockups.html, 2026-12-03).

Kodi's own K mark on black, one thin blue line, a percentage and one status line. The K is drawn here from its four shapes (the repository takes no images: portrait.football
is the precedent) and written to the skin as extras/portrait/kodi_k.png. The service sets three Home window properties as set-up moves on (set_stage); the window only reads them.
Plain Python apart from the Screen class: no Kodi modules are imported at the top."""
import math

WINDOW = 'IOSGettingReady.xml'
PCT, STATUS, LEAD = 'KodiIOS.Ready.Pct', 'KodiIOS.Ready.Status', 'KodiIOS.Ready.Lead'
TEXTURE = 'kodi_k.png'
BLUE = 'FF12B2E7'
FIRST_LEAD = 'This only happens the first time.'
RESUME_LEAD = 'Picking up where it left off.'

# The service's startup stages (service.stage) and how far along they are, with the plain-words status for the person. Percentages are a guide, not a measurement:
# the log of the first open on the iPhone 7 (build 933) shows set-up taking about 89 s, most of it the skin copy (initialize) and the menu build.
STAGES = {
    'prepare': (2, 'Preparing the app'), 'navigation': (6, 'Preparing the app'), 'initialize': (12, 'Setting up add-ons'),
    'await_skin_confirmation': (42, 'Setting up add-ons'), 'skin_preferences': (52, 'Building Home'), 'phone_menus': (64, 'Building Home'),
    'build_views': (74, 'Building Home'), 'build_shortcuts': (82, 'Building Home'), 'generation_verified': (90, 'Loading your first rows'),
    'enable_addons': (95, 'Loading your first rows'), 'complete': (100, 'Loading your first rows'),
}


def progress(stage, last=0):
    """(percent, status) for a startup stage. Never goes backwards; a stage the table does not know keeps where it was."""
    pct, status = STAGES.get(stage, (last, ''))
    return max(pct, last), status


# --- the K, from its four shapes ------------------------------------------------------------------------------------
# Corner points of the four shapes in a 305 x 302 box (read off Kodi's own logo): the tall left shape, the right and bottom diamonds, the small triangle.
SHAPES = (((95, 50), (152, 0), (208, 62), (95, 173)),
          ((181, 146), (241, 90), (298, 146), (237, 208)),
          ((0, 147), (52, 94), (51, 204)),
          ((153, 180), (209, 236), (156, 296), (91, 241)))
BOX = (305, 302)
CORNER = 9      # the logo's corner radius in that box


def _ccw(points):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    return list(points) if area > 0 else list(reversed(points))


def _inset(points, r):
    """The convex polygon with every edge moved inwards by r."""
    pts = _ccw(points)
    lines = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        nx, ny = dy / length, -dx / length        # outward normal of a counter-clockwise polygon in y-down coordinates is (dy, -dx)
        lines.append((nx, ny, nx * a[0] + ny * a[1] - r))
    out = []
    for i in range(len(lines)):
        a1, b1, c1 = lines[i - 1]
        a2, b2, c2 = lines[i]
        det = a1 * b2 - a2 * b1
        out.append(((c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det))
    return out


def _signed(points, x, y):
    """Signed distance from (x, y) to a convex polygon: negative inside."""
    pts = _ccw(points)
    inside = -1e9
    near = 1e9
    for a, b in zip(pts, pts[1:] + pts[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        inside = max(inside, (dy * (x - a[0]) - dx * (y - a[1])) / length)
        t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / (length * length)))
        near = min(near, math.hypot(x - a[0] - t * dx, y - a[1] - t * dy))
    return inside if inside < 0 else near


def k_png(size=240, png=None):
    """The K as PNG bytes, size pixels wide, white-blue on transparent. png(width, height, pixel) is portrait.png (passed in so this file stays standalone)."""
    if png is None:
        import portrait
        png = portrait.png
    scale = size / BOX[0]
    height = max(1, round(BOX[1] * scale))
    # One distance per pixel (not a grid of samples): a rounded shape is its corner polygon moved in by CORNER, then grown by CORNER; the pixel's coverage is
    # 0.5 minus that distance in pixels. A shape is only measured near its own box, which keeps this to well under a second on a phone.
    shapes = []
    for s in SHAPES:
        xs, ys = [q[0] for q in s], [q[1] for q in s]
        shapes.append((_inset(s, CORNER), min(xs) - 3, max(xs) + 3, min(ys) - 3, max(ys) + 3))
    top, bottom = (0x9A, 0xDC, 0xF7), (0x12, 0xB2, 0xE7)       # the light edge and the Kodi blue of the logo

    def pixel(px, py):
        x, y = (px + .5) / scale, (py + .5) / scale
        best = 1e9
        for poly, x0, x1, y0, y1 in shapes:
            if x0 <= x <= x1 and y0 <= y <= y1:
                best = min(best, _signed(poly, x, y) - CORNER)
        alpha = max(0.0, min(1.0, .5 - best * scale))
        if alpha <= 0:
            return (0, 0, 0, 0)
        k = py / max(1, height - 1)
        return (int(top[0] + (bottom[0] - top[0]) * k), int(top[1] + (bottom[1] - top[1]) * k), int(top[2] + (bottom[2] - top[2]) * k), int(255 * alpha))
    return png(size, height, pixel)


# --- the window -----------------------------------------------------------------------------------------------------
def page(p):
    """portrait/IOSGettingReady.xml: black, the K, a title, one status line, one thin blue line."""
    side, width = p.SIDE + 36, p.WIDTH - 2 * (p.SIDE + 36)
    k_w = 340
    k_h = round(k_w * BOX[1] / BOX[0])
    body = p.backdrop()
    body += p.image((p.WIDTH - k_w) // 2, 430, k_w, k_h, p.MEDIA + TEXTURE, p.WHITE)
    body += '<control type="group"><bottom>270</bottom><width>%d</width><height>520</height>' % p.WIDTH
    body += p.label(side, 0, width, 80, '[B]Getting Kodi ready[/B]', 'p_title', p.WHITE, 'center')
    body += p.textbox(side, 96, width, 120, '$INFO[Window(Home).Property(%s)]' % LEAD, 'p_body', p.GREY)
    body += ('<control type="progress"><left>%d</left><top>250</top><width>%d</width><height>8</height><info>Window(Home).Property(%s)</info>'
             '<texturebg border="4" colordiffuse="33FFFFFF">%spill_96.png</texturebg><midtexture border="4" colordiffuse="%s">%spill_96.png</midtexture>'
             '<lefttexture /><righttexture /><overlaytexture /></control>') % (side, width, PCT, p.MEDIA, BLUE, p.MEDIA)
    body += p.label(side, 280, width - 160, 56, '$INFO[Window(Home).Property(%s)]' % STATUS, 'p_foot', p.GREY)
    body += p.label(side + width - 160, 280, 160, 56, '$INFO[Window(Home).Property(%s)] %%' % PCT, 'p_foot', p.GREY, 'right')
    body += p.textbox(side, 380, width, 120, '[B]Stay in Kodi[/B] until this finishes. Leaving pauses it.', 'p_foot', p.GREY)
    body += '</control>'
    return ('<?xml version="1.0" encoding="UTF-8"?><!-- Kodi-iOS: first-open Getting ready screen -->'
            '<window type="dialog"><defaultcontrol always="true">9300</defaultcontrol><controls>'
            '<control type="button" id="9300"><left>0</left><top>0</top><width>%d</width><height>%d</height><texturefocus /><texturenofocus /></control>'
            % (p.WIDTH, p.HEIGHT) + body + '</controls></window>')


def files(p):
    xml = page(p).encode()
    out = {folder + '/' + WINDOW: xml for folder in ('portrait', '1080i')}
    out['extras/portrait/' + TEXTURE] = k_png(240, p.png)
    return out


# --- running it ------------------------------------------------------------------------------------------------------
class Screen:
    """Opens the window without blocking once Home is up, keeps it up (a skin reload closes dialogs) and updates the three properties.
    Kodi modules are passed in: show_window(name) returns the opened window, home_ready() says whether Home is showing."""

    def __init__(self, xbmc, xbmcgui, show_window, home_ready, log=lambda text: None):
        self.xbmc, self.show_window, self.home_ready, self.log = xbmc, show_window, home_ready, log
        self.pct = 0
        self.stop = False
        self.window = None
        self.home = xbmcgui.Window(10000)

    def start(self, resume=False):
        import threading
        self.home.setProperty(LEAD, RESUME_LEAD if resume else FIRST_LEAD)
        self.home.setProperty(PCT, '0')
        self.home.setProperty(STATUS, 'Resuming set-up' if resume else 'Preparing the app')
        threading.Thread(target=self._keep, daemon=True).start()

    def _open(self):
        try:
            self.window = self.show_window(WINDOW)
        except Exception as error:      # never hold set-up back for a picture
            self.window = None
            self.log('getting ready: could not open (%s)' % type(error).__name__)

    def _keep(self):
        monitor = self.xbmc.Monitor()
        while not self.stop and not monitor.waitForAbort(0.5):
            try:
                if not self.home_ready():
                    continue
                if self.window is None or not self.xbmc.getCondVisibility('Window.IsActive(%d)' % self.window.getId()):
                    self._open()
            except Exception:
                self.window = None

    def set_stage(self, stage):
        self.pct, status = progress(stage, self.pct)
        self.home.setProperty(PCT, str(self.pct))
        if status:
            self.home.setProperty(STATUS, status)

    def finish(self):
        self.stop = True
        try:
            if self.window is not None:
                self.window.close()
        except Exception:
            pass
        for key in (PCT, STATUS, LEAD):
            self.home.clearProperty(key)
