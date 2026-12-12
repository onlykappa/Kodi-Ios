"""Windows-only: Kodi's own two-column settings windows become category chips on top and one wide column below.

Player, Interface, Media, Services, System, Skin and Profile settings come from Fuse's shared includes (a 380 wide category list on the left, the
settings in a narrow box on the right). Here the categories run along the top as chips (scrolling sideways when there are many), the level
button and its icon sit at the right end of that row, and the settings fill one panel from margin to margin (72 px). The Fuse footer label is
hidden. Add-on settings dialogs and the add-on browser are not touched (they use other includes and the unchanged width constant).
Every replacement asserts that the Fuse text is there, so a skin update that moves it fails loudly instead of silently skipping.
"""
from pathlib import Path

CHIP_W = 300
ROW_W = 1480                  # chips scroll inside this
LEVEL_X = 1500
ICON_X = 1700

def _sat_button(id_, label, x, step, onleft, onright):
    return (
        '                                <control type="button" id="%d">\n'
        '                                    <left>%d</left>\n                                    <width>76</width>\n                                    <height>64</height>\n                                    <centertop>50%%</centertop>\n'
        '                                    <label>%s</label>\n                                    <font>font_main</font>\n                                    <align>center</align>\n                                    <aligny>center</aligny>\n                                    <textoffsetx>0</textoffsetx>\n'
        '                                    <textcolor>dialog_fg_70</textcolor>\n                                    <focusedcolor>black</focusedcolor>\n'
        '                                    <texturenofocus colordiffuse="$VAR[Color_DialogBorder]" border="40">common/menu.png</texturenofocus>\n'
        '                                    <texturefocus border="40" colordiffuse="$VAR[ColorHighlight]">common/menu.png</texturefocus>\n'
        '                                    <onclick>RunScript(service.kodi.windows.bootstrap,saturation,step,%d)</onclick>\n'
        '                                    <onleft>%s</onleft>\n                                    <onright>%s</onright>\n                                    <ondown>5</ondown>\n'
        '                                </control>\n' % (id_, x, label, step, onleft, onright))


SATURATION = (
    '                                <control type="group">\n'
    '                                    <visible>Window.IsActive(osdvideosettings)</visible>\n'
    '                                    <right>110</right>\n                                    <width>500</width>\n                                    <height>80</height>\n                                    <centertop>50%</centertop>\n'
    '                                    <control type="label">\n                                        <left>0</left>\n                                        <width>240</width>\n                                        <height>80</height>\n'
    '                                        <label>Saturation</label>\n                                        <font>font_main</font>\n                                        <align>right</align>\n                                        <aligny>center</aligny>\n                                        <textcolor>dialog_fg_70</textcolor>\n'
    '                                    </control>\n'
    '                                    <control type="label">\n                                        <left>248</left>\n                                        <width>80</width>\n                                        <height>80</height>\n                                        <label>$INFO[Window(Home).Property(WinSaturation)]</label>\n                                        <visible>!String.IsEmpty(Window(Home).Property(WinSaturation))</visible>\n                                        <font>font_main</font>\n                                        <align>right</align>\n                                        <aligny>center</aligny>\n                                        <textcolor>dialog_fg_70</textcolor>\n                                    </control>\n'
    '                                    <control type="label">\n                                        <left>248</left>\n                                        <width>80</width>\n                                        <height>80</height>\n                                        <label>+0</label>\n                                        <visible>String.IsEmpty(Window(Home).Property(WinSaturation))</visible>\n                                        <font>font_main</font>\n                                        <align>right</align>\n                                        <aligny>center</aligny>\n                                        <textcolor>dialog_fg_70</textcolor>\n                                    </control>\n'
    + _sat_button(9701, '-', 338, -5, '9701', '9702') + _sat_button(9702, '+', 424, 5, '9701', '90001') +
    '                                </control>\n')


EDITS = {
    'Includes_Settings.xml': [
        ('            <nested />\n            <width>380</width>', '            <nested />\n            <width>1800</width>'),
        ('        <control type="group">\n            <nested />\n            <top>180</top>\n            <bottom>100</bottom>\n            <left>40</left>\n            <right>-100</right>',
         '        <control type="group">\n            <nested />\n            <top>130</top>\n            <height>80</height>\n            <left>72</left>\n            <width>1776</width>'),
        ('                <left>460</left>\n                <right>80</right>\n                <bottom>160</bottom>\n                <top>160</top>',
         '                <left>72</left>\n                <right>72</right>\n                <bottom>140</bottom>\n                <top>240</top>'),
        ('                <nested />\n                <include>Furniture_Footer_Left</include>\n', '                <nested />\n'),
        # Profile settings' left column (Login screen, Auto login) runs along the top too
        ('        <control type="grouplist" id="$PARAM[id]">\n            <nested />\n            <top>180</top>\n            <bottom>100</bottom>\n            <left>40</left>\n            <right>-100</right>',
         '        <control type="grouplist" id="$PARAM[id]">\n            <nested />\n            <orientation>horizontal</orientation>\n            <itemgap>12</itemgap>\n            <top>130</top>\n            <height>80</height>\n            <left>72</left>\n            <width>1776</width>'),
        # the Skin Settings list of categories runs sideways too
        ('                <nested />\n                <itemlayout height="80">',
         '                <nested />\n                <orientation>horizontal</orientation>\n                <itemlayout height="80" width="%d">' % CHIP_W),
        ('                <focusedlayout height="80">', '                <focusedlayout height="80" width="%d">' % CHIP_W),
    ],
    'SettingsCategory.xml': [
        ('              <onright>5</onright>\n              <onup>20</onup>\n              <ondown>20</ondown>\n              <bottom>160</bottom>',
         '              <orientation>horizontal</orientation>\n              <itemgap>12</itemgap>\n              <width>%d</width>\n              <height>80</height>\n'
         '              <ondown>5</ondown>\n              <onright>20</onright>\n              <onup>20</onup>' % ROW_W),
        ('              <width>settings_category_w</width>\n              <bottom>80</bottom>\n              <left>0</left>',
         '              <width>200</width>\n              <textcolor>00000000</textcolor>\n              <focusedcolor>00000000</focusedcolor>\n              <top>0</top>\n              <height>80</height>\n              <left>%d</left>' % LEVEL_X),
        ('              <right>50</right>\n              <bottom>80</bottom>', '              <left>%d</left>\n              <top>0</top>' % ICON_X),
        ('      <width>settings_category_w</width>\n      <description>Default Category Button</description>',
         '      <width>%d</width>\n      <description>Default Category Button</description>' % CHIP_W),
    ],
    # Video / audio / subtitle settings pop-ups (DialogSettings): a narrower centred card, one column, no side panel holding only Close (the X in the header closes it)
    'Dialog_DialogSettings.xml': [
        ('                <include>Dimension_DialogHugeMenu</include>\n                <include>Animation_BounceIn_Dialog</include>',
         '                <include>Dimension_DialogWideMenu</include>\n                <include>Animation_BounceIn_Dialog</include>'),
        ('                    <param name="dialog_size">Dimension_DialogHugeMenu</param>', '                    <param name="dialog_size">Dimension_DialogWideMenu</param>'),
        ('                            <include>Size_LeftGroup_Main</include>\n', ''),
        # Video settings only: a Saturation pill (- value +) in the header, next to the X. Kodi's own dialog cannot take extra rows, so it sits above them.
        ('                                <include>Part_CloseButton</include>\n', '                                <include>Part_CloseButton</include>\n' + SATURATION),
        ('                                    <onright>61</onright>\n                                    <pagecontrol>61</pagecontrol>\n                                    <include>Size_Grouplist_Pad</include>',
         '                                    <onright>61</onright>\n                                    <onup>9702</onup>\n                                    <pagecontrol>61</pagecontrol>\n                                    <include>Size_Grouplist_Pad</include>'),
        # the four groups of Kodi's list (stream, picture, 3D, defaults) get a gap between them, like the cards on the approved board
        ('        <control type="image" id="11">\n            <visible>false</visible>\n        </control>',
         '        <control type="image" id="11">\n            <width>100%</width>\n            <height>36</height>\n        </control>'),
        ('                        <!-- Right -->\n                        <include content="Part_Button_Grouplist">\n                            <param name="onleft">61</param>\n                            <param name="items">$PARAM[items]</param>\n                        </include>\n', ''),
    ],
    'SettingsProfile.xml': [
        ('              <disabledcolor>main_fg_12</disabledcolor>\n            </include>\n            <include content="Settings_Button">',
         '              <disabledcolor>main_fg_12</disabledcolor>\n              <width>260</width>\n            </include>\n            <include content="Settings_Button">'),
        ('              <right>40</right>\n            </include>\n          </include>\n        </include>', '              <width>420</width>\n            </include>\n          </include>\n        </include>'),
    ],
    'SkinSettings.xml': [
        ('              <right>40</right>\n', '              <width>%d</width>\n              <height>80</height>\n' % ROW_W),
        ('              <right>50</right>\n              <bottom>80</bottom>', '              <left>%d</left>\n              <top>0</top>' % ICON_X),
    ],
}


def _edit(text, old, new, where):
    assert text.count(old) == 1, 'Fuse text for %s not found exactly once' % where
    return text.replace(old, new, 1)


def install(skin):
    base = Path(skin) / '1080i'
    done = []
    for name, edits in EDITS.items():
        path = base / name
        text = path.read_text(encoding='utf-8')
        if 'Windows chips' in text:
            continue
        for old, new in edits:
            text = _edit(text, old, new, '%s: %s' % (name, old.strip()[:40]))
        head, sep, rest = text.partition('\n') if text.startswith('<?xml') else ('', '', text)
        text = head + sep + '<!-- Windows chips -->\n' + rest
        path.write_text(text, encoding='utf-8')
        done.append(name)
    return done
