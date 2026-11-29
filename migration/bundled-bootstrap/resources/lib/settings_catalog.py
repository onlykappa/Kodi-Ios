"""One page for every Kodi settings category (owner-approved docs/design/settings-redesign-mockups.html, boards C to E and K): Kodi's own category pages become a list of groups with a
title, rows with grey values on the right and a chevron or a switch, and pickers. The content comes from Kodi: the order of the groups and their titles from its settings.xml
(system/settings/settings.xml), the settings themselves, their values, options, ranges and whether they are enabled from JSON-RPC (Settings.GetSettings), so every category of every section is
covered and a setting this platform does not have is simply absent. Pure functions (no Kodi): settings_category.py reads Kodi and draws. """
import re
import xml.etree.ElementTree as ET

LEVELS = ('basic', 'standard', 'advanced', 'expert')   # Kodi's own names, in order
LEVEL_NAMES = {'basic': 'Basic', 'standard': 'Standard', 'advanced': 'Advanced', 'expert': 'Expert'}
LEVEL_HELP = {'basic': 'Only the settings most people use', 'standard': 'The usual settings', 'advanced': 'More settings for people who know what they are changing',
              'expert': 'Every Kodi setting. Some of them can break playback'}
CHOICE_MAX = 400   # a list of options longer than this (a language list) is still a picker; it just scrolls

# short names for the settings whose Kodi label does not fit one line at the page's text size (the owner: one line, smaller text, nothing cut)
SHORT = {
    'Allow hardware acceleration - VTBox': 'Hardware acceleration (VTBox)',
    'Allow hardware acceleration - VideoToolbox': 'Hardware acceleration (VideoToolbox)',
    'Ignore different video versions on scan': 'Ignore other video versions',
    'Update library on startup': 'Update library at startup',
    'Hide progress of library updates': 'Hide library update progress',
    'Adjust display refresh rate': 'Display refresh rate',
}


def parse_groups(xml_text, section, category):
    """[(label id or None, [setting ids in order])] for one category of Kodi's settings.xml."""
    root = ET.fromstring(xml_text)
    for sec in root.findall('section'):
        if sec.get('id') != section:
            continue
        for cat in sec.findall('category'):
            if cat.get('id') != category:
                continue
            out = []
            for group in cat.findall('group'):
                label = group.get('label')
                out.append((int(label) if label and label.isdigit() else None, [s.get('id') for s in group.findall('setting') if s.get('id')]))
            return out
    return []


def category_title(xml_text, section, category):
    """The numeric label id of a category, or None."""
    root = ET.fromstring(xml_text)
    for sec in root.findall('section'):
        if sec.get('id') == section:
            for cat in sec.findall('category'):
                if cat.get('id') == category:
                    label = cat.get('label')
                    return int(label) if label and label.isdigit() else None
    return None


def kind_of(s):
    """What tapping the setting does: 'switch', 'choice' (a picker), 'number' (a stepper), 'text' (the keyboard) or 'native' (Kodi's own dialog: folders, add-ons, actions, multi-choice)."""
    control = (s.get('control') or {})
    ctype = control.get('type')
    stype = s.get('type')
    if stype == 'boolean':
        return 'switch'
    if stype in ('action', 'path', 'addon', 'list', 'date', 'time'):
        return 'native'
    if control.get('multiselect'):
        return 'native'
    if s.get('options'):
        return 'choice'
    if stype in ('integer', 'number'):
        if ctype == 'slider' or (s.get('minimum') is not None and s.get('maximum') is not None and s.get('maximum') > s.get('minimum')) or ctype in ('spinner', 'edit'):
            return 'number'
        return 'native'
    if stype == 'string' and ctype in ('edit', None):
        return 'text'
    return 'native'


def _percent(control):
    return str(control.get('format')) == 'percentage' or '%' in str(control.get('formatlabel') or '')


def short_value(text):
    """A value that fits one line beside its label: Kodi's 'Default DejaVu Sans' reads 'DejaVu Sans'."""
    text = str(text)
    return text[len('Default '):] if text.startswith('Default ') and len(text) > 16 else text


def value_text(s):
    """The grey value on the right of a row, one line."""
    kind = kind_of(s)
    value = s.get('value')
    control = s.get('control') or {}
    if kind == 'switch':
        return ''
    if kind == 'choice':
        for option in s.get('options') or []:
            if option.get('value') == value:
                return short_value(option.get('label') or '')
        return short_value(value)
    if kind == 'number':
        if isinstance(value, float):
            text = ('%.2f' % value).rstrip('0').rstrip('.')
        else:
            text = str(value)
        return text + (' %' if _percent(control) else '')
    if kind == 'text':
        if (s.get('control') or {}).get('hidden'):
            return '•' * min(8, len(str(value or '')))
        return str(value or '')
    return ''


def number_range(s):
    """(minimum, maximum, step) of a number setting, with Kodi's missing percent range filled in (0 to 100 in fives)."""
    control = s.get('control') or {}
    low, high, step = s.get('minimum'), s.get('maximum'), s.get('step') or 1
    if _percent(control) and not (high or 0) > (low or 0):
        return 0, 100, 5
    if low is None or high is None or high <= low:
        return None
    return low, high, step


def short_label(text):
    return SHORT.get(text, text)


def rows(groups, settings, localize, level='standard'):
    """The page: [{'type': 'title'|'row', ...}] in Kodi's order. `groups` from parse_groups, `settings` {id: JSON-RPC setting}, `localize(id) -> text`."""
    out = []
    for label_id, ids in groups:
        shown = [settings[i] for i in ids if i in settings]
        if not shown:
            continue
        title = localize(label_id) if label_id else ''
        out.append({'type': 'title', 'label': title})
        for s in shown:
            out.append({'type': 'row', 'id': s['id'], 'label': short_label(str(s.get('label') or s['id'])), 'kind': kind_of(s), 'value': value_text(s), 'on': bool(s.get('value')) if s.get('type') == 'boolean' else False,
                        'enabled': bool(s.get('enabled', True)), 'help': str(s.get('help') or ''), 'setting': s})
    return out


def hidden_count(all_ids, shown_ids):
    return len(set(all_ids) - set(shown_ids))


def step_value(s, direction):
    """A number setting one step up or down, or None at its end."""
    span = number_range(s)
    if not span:
        return None
    low, high, size = span
    value = s.get('value')
    nxt = max(low, min(high, value + direction * size))
    if isinstance(size, float) or isinstance(value, float):
        nxt = round(nxt, 2)
    return None if nxt == value else nxt


def option_rows(s):
    """[(label, value)] for a choice's picker."""
    return [(str(o.get('label') or o.get('value')), o.get('value')) for o in s.get('options') or []]


PALETTE = (('White', 'FFFFFFFF'), ('Yellow', 'FFFFD60A'), ('Cyan', 'FF64D2FF'), ('Green', 'FF30D158'), ('Orange', 'FFFF9F0A'), ('Pink', 'FFFF6AB0'), ('Grey', 'FFAEAEB2'), ('Black', 'FF000000'))


def setting_labels(xml_text, section, category):
    """{setting id: label id} of a category, for the settings Kodi's JSON-RPC leaves out."""
    root = ET.fromstring(xml_text)
    out = {}
    for sec in root.findall('section'):
        if sec.get('id') != section:
            continue
        for c in sec.findall('category'):
            if c.get('id') == category:
                for st in c.iter('setting'):
                    label = st.get('label')
                    if st.get('id') and label and label.isdigit():
                        out[st.get('id')] = int(label)
    return out


def synthesize(missing, labels, get_value, localize):
    """Settings Kodi's JSON-RPC does not list but reads and writes by name (the subtitle colour pickers and the background opacity): {id: setting} in the JSON-RPC shape."""
    out = {}
    for sid in missing:
        if not (sid.endswith('colorpick') or sid.endswith('bgopacity') or sid.endswith('shadowopacity')):
            continue
        value = get_value(sid)
        if value is None:
            continue
        label = localize(labels[sid]) if sid in labels else sid
        if sid.endswith('colorpick'):
            options = [{'label': name, 'value': code} for name, code in PALETTE]
            if str(value).upper() not in [code for _, code in PALETTE]:
                options.append({'label': '#' + str(value).upper(), 'value': value})
            out[sid] = {'id': sid, 'label': label, 'type': 'string', 'value': value, 'options': options, 'enabled': True, 'control': {'type': 'list'}, 'help': ''}
        else:
            out[sid] = {'id': sid, 'label': label, 'type': 'integer', 'value': value, 'minimum': 0, 'maximum': 100, 'step': 5, 'enabled': True, 'control': {'type': 'slider', 'format': 'percentage'}, 'help': ''}
    apply_dependencies(out, None)
    return out


def apply_dependencies(synth, settings):
    """The enabled / disabled rules Kodi's own page applies to those settings: the border colour only with a border, the background's colour and opacity only with a box, the shadow's only with a shadow."""
    pool = dict(settings or {})
    pool.update(synth)
    border = (pool.get('subtitles.bordersize') or {}).get('value')
    kind = (pool.get('subtitles.backgroundtype') or {}).get('value')
    for sid, s in synth.items():
        if sid == 'subtitles.bordercolorpick' and border is not None:
            s['enabled'] = bool(border)
        elif sid in ('subtitles.bgcolorpick', 'subtitles.bgopacity') and kind is not None:
            s['enabled'] = kind in (2, 3)
        elif sid in ('subtitles.shadowcolorpick', 'subtitles.shadowopacity') and kind is not None:
            s['enabled'] = kind == 1
