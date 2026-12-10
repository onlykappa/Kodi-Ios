"""Windows-only: stretch a column-placed app page (the phone's 1080-wide page) across the 1920x1080 canvas.

For pages whose body is rails and grids (Live): the page's own geometry is kept, only the horizontal frame changes. A control that is
972 wide (the content width between 54 margins) becomes 1776 wide (72 margins); a control that ends at the right margin moves with it;
a header action (Refresh, Edit) moves to the right edge; a full-width rule (1080) becomes 1920. Horizontal lists and vertical panels then
show more cards because their item layouts keep their own size. Item layouts are never touched, and ids, properties, actions and focus
order are not changed. Runs after headers.place on the page column.place wrote into 1080i.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

OLD_W, NEW_W = 972, 1776
SHIFT = 18                  # 54 -> 72 margin
RIGHT = 804                 # the right margin moves 804 (1776 - 972)
PAGES = ('IOSLive.xml',)


def _num(node, tag):
    try:
        return float(node.findtext(tag))
    except (TypeError, ValueError):
        return None


def _set(node, tag, value):
    child = node.find(tag)
    if child is not None:
        child.text = str(int(value))


def _spread(node, left, width):
    """Row contents on a wide card: centred things (team blocks, the time) keep their proportional centre, right-anchored things (a chevron, a count)
    keep to the right margin, left-anchored things (a logo, a name) stay at the left margin. Returns False when the rule for plain controls applies."""
    kind = node.get('type')
    align = node.findtext('align') or ''
    text = kind in ('label', 'textbox')
    if text:
        mode = 'centre' if align == 'center' else 'right' if align == 'right' else 'left'
    else:
        rel = (left + width / 2.0 - 54) / OLD_W
        mode = 'centre' if width >= 500 else 'left' if rel < 0.15 else 'right' if rel > 0.85 else 'centre'
    if mode == 'left':
        return False
    if mode == 'right':
        _set(node, 'left', left + RIGHT + SHIFT)
        return True
    centre = 54 + SHIFT + (left + width / 2.0 - 54) * NEW_W / OLD_W
    new_width = width * NEW_W / OLD_W if text else width
    _set(node, 'width', new_width)
    _set(node, 'left', centre - new_width / 2.0)
    return True


def _header(column):
    """The Sports sub pages carry their back arrow, Edit, title and sub line in the first group of the scrolling list: put the title beside the arrow."""
    lst = next((c for c in column.findall('control') if c.get('id') == '9300'), None)
    first = next(iter(lst.findall('control')), None) if lst is not None else None
    if first is None:
        return
    for node in first.findall('control'):
        if node.get('type') == 'label' and node.findtext('font') == 'p_large':
            _set(node, 'left', 144)
            _set(node, 'top', 5)
            _set(node, 'height', 108)
            node.find('font').text = 'wd_page'
        elif node.get('type') == 'label' and node.findtext('font') == 'p_sub':
            _set(node, 'left', 144)
            _set(node, 'top', 98)
            _set(node, 'height', 44)
            node.find('font').text = 'wd_caption'
    _set(first, 'height', 160)


def _walk(node):
    """Yield the controls of the page frame: plain controls and the frame groups (those that span the page), never the insides of
    a small group (their coordinates are relative to it), a list or a panel."""
    for child in node.findall('control'):
        if child.get('id') == '9200' and _num(child, 'height') == 150:
            _set(child, 'left', 420)                          # the skin's own tab bar stays a centred 1080 column
            continue
        yield child
        if child.get('type') == 'group' and _num(child, 'width') in (None, 1080, 1920):
            yield from _walk(child)
        elif child.get('type') == 'grouplist':
            yield from _walk(child)


def place(page_xml, stretch=False, header=False):
    root = ET.fromstring(page_xml)
    column = [c for c in root.find('controls').findall('control') if c.get('type') == 'group'][-1]
    _set(column, 'left', 0)
    _set(column, 'width', 1920)
    if header:
        _header(column)
        list_navigation(root)
    for node in _walk(column):
        left, width, top = _num(node, 'left'), _num(node, 'width'), _num(node, 'top')
        frame = node.get('type') in ('group', 'grouplist') and width in (None, 1080, 1920)
        if width == 1080:
            _set(node, 'width', 1920)
        elif frame or (left is None and width is None):
            continue                                           # a frame group only holds controls placed relative to it
        elif width == OLD_W:                                   # the content width: wider, same margin shifted
            _set(node, 'width', NEW_W)
            if left is not None:
                _set(node, 'left', left + SHIFT)
        elif stretch and left is not None and width is not None and node.get('type') in ('label', 'textbox', 'image', 'button', 'progress', 'group') and _spread(node, left, width):
            continue
        elif left is not None and width is not None and width >= 300 and left + width == 54 + OLD_W:
            _set(node, 'left', left + RIGHT + SHIFT)           # a button that ends at the right margin keeps to it
        elif left is not None:
            if top is not None and top < 160 and left >= 500 and node.get('type') != 'image':
                _set(node, 'left', left + RIGHT + SHIFT)       # header actions keep to the right edge
            else:
                _set(node, 'left', left + SHIFT)
    navigation(root)
    return ET.tostring(root, encoding='unicode')


HEADER = (9001, 9002, 9003)
TABS = (9200, 9201, 9202, 9203)
SKIP = (9106, 9107, 9108, 9109)          # the error / empty state buttons sit alone in the centre
REACH = 8                                # how many stops away Up / Down look for the next one that is on screen


def _stops(root):
    """The body's focus stops in page order with the condition under which each is on screen (its own and its groups' visible rules)."""
    out = []

    def walk(node, conds):
        for child in node.findall('control'):
            visible = child.findtext('visible')
            here = conds + (['[%s]' % visible] if visible else [])
            ident = child.get('id')
            if ident and child.get('type') in ('button', 'list', 'panel', 'fixedlist', 'wraplist') and int(ident) not in HEADER + TABS + SKIP:
                out.append((int(ident), ' + '.join(here) or 'true'))
            if child.get('type') in ('group', 'grouplist'):
                walk(child, here)

    walk(root.find('controls'), [])
    return out


def navigation(root):
    """Kodi does not move focus between the lists, panels and buttons of a scrolling page by itself: write Up / Down (and the header and tab rows'
    Left / Right) out. A target is tried in page order and the first one that is on screen wins (conditions), so hidden sections are skipped."""
    nodes = {int(c.get('id')): c for c in root.iter('control') if c.get('id')}

    def put(ident, tag, target, cond=None):
        node = nodes.get(ident)
        if node is not None and target in nodes:
            extra = ET.SubElement(node, tag)
            if cond and cond != 'true':
                extra.set('condition', cond)
            extra.text = str(target)

    for row in (HEADER, TABS):
        for a, b in zip(row, row[1:]):
            put(a, 'onright', b)
            put(b, 'onleft', a)
    for n, ident in enumerate(HEADER):
        put(ident, 'ondown', TABS[min(n * 2, len(TABS) - 1)])
    for n, ident in enumerate(TABS):
        put(ident, 'onup', HEADER[min(n // 2, len(HEADER) - 1)])
    stops = _stops(root)
    for i, (ident, _) in enumerate(stops):
        for target, cond in stops[i + 1:i + 1 + REACH]:
            put(ident, 'ondown', target, cond)
        for target, cond in reversed(stops[max(0, i - REACH):i]):
            put(ident, 'onup', target, cond)
        if i < REACH:
            for tab in TABS[:1]:
                put(ident, 'onup', tab)
    for ident in TABS:
        for target, cond in stops[:REACH]:
            put(ident, 'ondown', target, cond)


LISTS = ('IOSSportsUpcoming.xml', 'IOSSportsUpcomingLong.xml', 'IOSSportsLeagues.xml', 'IOSSportsGame.xml', 'IOSSportsGameFacts.xml', 'IOSSportsLive.xml')


CHIPS = range(40000, 41000)              # the Upcoming filter chips: one horizontal row whose variants share a slot


def list_navigation(root):
    """The same written-out Up / Down for the sub pages whose header sits in the scrolling list: back (9001) and Edit (9007), the filter chips
    when the page has them, then every tap area in page order (a target is tried in order, the first on screen wins)."""
    nodes = {int(c.get('id')): c for c in root.iter('control') if c.get('id')}

    def put(ident, tag, target, cond=None):
        node = nodes.get(ident)
        if node is not None and target in nodes:
            extra = ET.SubElement(node, tag)
            if cond and cond != 'true':
                extra.set('condition', cond)
            extra.text = str(target)

    stops = [(i, c) for i, c in _stops(root) if i not in CHIPS and i != 9007]
    chips = [(i, c) for i, c in _stops(root) if i in CHIPS]
    first_chip = [(i, c) for i, c in chips if i - CHIPS.start < 7]        # chip 0's size variants (ids CHIP + n * 7 + size - 2)
    below = first_chip + stops[:REACH]
    for top in (9001, 9007):
        for target, cond in below:
            put(top, 'ondown', target, cond)
    put(9001, 'onright', 9007)
    put(9007, 'onleft', 9001)
    for ident, _ in chips:
        put(ident, 'onup', 9001)
        for target, cond in stops[:REACH]:
            put(ident, 'ondown', target, cond)
    for i, (ident, _) in enumerate(stops):
        for target, cond in stops[i + 1:i + 1 + REACH]:
            put(ident, 'ondown', target, cond)
        for target, cond in reversed(stops[max(0, i - REACH):i]):
            put(ident, 'onup', target, cond)
        if i < REACH:
            for target, cond in first_chip:
                put(ident, 'onup', target, cond)
            put(ident, 'onup', 9001)


def live_now(page_xml):
    """Live Now (IOSSportsLive): the game cards keep their inner layout, which place() already spread over the page; the card pictures, their divider lines,
    the tap area and the event line were left at the old 992 / 904 width, so a card sat in the middle with its text hanging off it. The title goes beside
    the arrow like the other Sports pages."""
    root = ET.fromstring(page_xml)
    for node in root.iter('control'):
        left, width = _num(node, 'left'), _num(node, 'width')
        if left == 464 and width == 992:
            _set(node, 'left', 72)
            _set(node, 'width', 1776)
        elif left == 508 and width == 904:
            _set(node, 'left', 116)
            _set(node, 'width', 1688)
        elif left == 62 and width == 992 and node.get('type') == 'grouplist':
            _set(node, 'left', 72)
            _set(node, 'width', 1776)
    column = [c for c in root.find('controls').findall('control') if c.get('type') == 'group'][-1]
    for node in column.findall('control'):
        if node.get('type') == 'label' and node.findtext('label') == 'Live Now':
            _set(node, 'left', 172)
            _set(node, 'top', 6)
            _set(node, 'width', 1200)
            _set(node, 'height', 108)
            node.find('font').text = 'wd_page'
        elif node.get('type') == 'label' and (node.findtext('label') or '').endswith('Property(sub)]'):
            _set(node, 'left', 172)
            _set(node, 'top', 98)
            _set(node, 'width', 1200)
            _set(node, 'height', 44)
            node.find('font').text = 'wd_caption'
        elif node.get('id') == '9099':
            _set(node, 'top', 170)
            _set(node, 'height', 1080 - 170)
    return ET.tostring(root, encoding='unicode')


HERO_SCALE = 0.78


def game_hero(page_xml):
    """The game page's hero (the two crests, the time, the names) is drawn for a phone screen and fills a whole desktop window. It is scaled down about
    its own centre and slid back up to its top edge; the group's height shrinks with it so everything below moves up. Kodi zooms about the centre of the group's already shrunk box, hence the lift. The scale is a drawing effect only:
    Kodi maps the mouse through it, and the hero holds no controls."""
    root = ET.fromstring(page_xml)
    lst = next(c for c in root.iter('control') if c.get('id') == '9300')
    for node in lst.findall('control'):
        visible = node.findtext('visible') or ''
        height = _num(node, 'height')
        if node.get('type') == 'group' and 'hero.lines' in visible and height:
            _set(node, 'height', height * HERO_SCALE)
            lift = height * HERO_SCALE * (1 - HERO_SCALE) / 2
            node.append(ET.fromstring('<animation effect="zoom" start="%d" end="%d" time="0" center="auto" condition="true">Conditional</animation>'
                                      % (HERO_SCALE * 100, HERO_SCALE * 100)))
            node.append(ET.fromstring('<animation effect="slide" start="0,0" end="0,%d" time="0" condition="true">Conditional</animation>' % -lift))
    return ET.tostring(root, encoding='unicode')


def install(skin, pages=PAGES, lists=LISTS):
    done = []
    for name in lists:
        target = Path(skin) / '1080i' / name
        if not target.is_file():
            raise ValueError('Place the shared page first (column.install): ' + name)
        text = target.read_text(encoding='utf-8')
        new = place(text, stretch=True, header=True)
        if name == 'IOSSportsLive.xml':
            new = live_now(new)
        elif name == 'IOSSportsGame.xml':
            new = game_hero(new)
        if new != text:
            target.write_text(new, encoding='utf-8')
            done.append(name)
    for name in pages:
        target = Path(skin) / '1080i' / name
        if not target.is_file():
            raise ValueError('Place the shared page first (column.install): ' + name)
        text = target.read_text(encoding='utf-8')
        new = place(text)
        if new != text:
            target.write_text(new, encoding='utf-8')
            done.append(name)
    return done
