import importlib.util
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree as ET


SKIN = Path('root/usr/share/enigma2/AIOHD')
PLUGIN = Path('root/usr/lib/enigma2/python/Plugins/Extensions/AIONextStyle')
spec = importlib.util.spec_from_file_location('meridian_theme', PLUGIN / 'theme.py')
theme = importlib.util.module_from_spec(spec)
spec.loader.exec_module(theme)


class MeridianTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        main = ET.parse(SKIN / 'skin.xml')
        cls.screens = {}
        for include in main.findall('include'):
            path = Path('root') / include.get('filename').lstrip('/')
            cls.screens.update({e.get('name'): e for e in ET.parse(path).findall('screen')})
        cls.colors = {c.get('name'): c.get('value') for c in main.findall('colors/color')}

    def expand(self, name):
        for node in self.screens[name]:
            if node.tag == 'panel':
                yield from self.expand(node.get('name'))
            else:
                yield node

    def test_installed_assets_and_geometry_including_shared_panels(self):
        names = ('InfoBar', 'InfoBarLite', 'SecondInfoBar', 'ChannelSelection', 'Menu', 'Setup',
                 'GraphicalEPG', 'GraphicalEPGPIG', 'EPGSelection', 'EventView', 'EventViewSimple',
                 'EventViewEPGSelect', 'MoviePlayer', 'Volume', 'PluginBrowserList', 'PluginBrowserGrid',
                 'AIONextStyle', 'AIONextDashboard')
        for name in names:
            width, height = map(int, self.screens[name].get('size').split(','))
            for el in self.expand(name):
                if el.tag not in ('ePixmap', 'eLabel', 'widget'):
                    continue
                x, y = map(int, el.get('position').split(','))
                w, h = map(int, el.get('size').split(','))
                self.assertTrue(0 <= x < x+w <= width and 0 <= y < y+h <= height, (name, el.attrib))
                for attr in ('backgroundColor', 'foregroundColor', 'backgroundColorSelected'):
                    color = el.get(attr)
                    if color and not color.startswith('#'):
                        self.assertIn(color, self.colors, (name, color))
                if el.get('pixmap', '').startswith('meridian/'):
                    payload = (SKIN / el.get('pixmap')).read_bytes()
                    self.assertEqual(payload[:8], b'\x89PNG\r\n\x1a\n')
                    self.assertEqual(struct.unpack_from('>II', payload, 16), (w, h))
        family = ET.parse(SKIN / 'skin.xml').find("fonts/font[@name='MeridianDisplay']")
        font = Path('root') / family.get('filename').lstrip('/')
        self.assertEqual(font.read_bytes()[:4], b'\x00\x01\x00\x00')

    def test_lite_shows_epg_remaining_time_between_clock_and_progress(self):
        lite = self.screens['InfoBarLite']
        clock = lite.find("widget[@source='global.CurrentTime']")
        remaining = lite.find("widget[@source='session.Event_Now'][@render='Label']")
        progress = lite.find("widget[@source='session.Event_Now'][@render='Progress']")
        self.assertIsNotNone(remaining)
        converters = [(c.get('type'), c.text) for c in remaining.findall('convert')]
        self.assertEqual(converters, [('EventTime', 'Remaining'), ('RemainingToText', None)])
        self.assertEqual(progress.findtext('convert'), 'Progress')

        def box(widget):
            x, y = map(int, widget.get('position').split(','))
            w, h = map(int, widget.get('size').split(','))
            return x, y, x + w, y + h

        self.assertLessEqual(box(clock)[3], box(remaining)[1])
        self.assertLessEqual(box(remaining)[3], box(progress)[1])
        self.assertEqual(box(remaining)[2], box(clock)[2])
        self.assertEqual(box(remaining)[2], box(progress)[2])

    def test_native_entry_points_and_real_epg_selection(self):
        for name in ('GraphicalEPG', 'GraphicalEPGPIG'):
            elements = list(self.expand(name))
            names = {e.get('name') for e in elements}
            self.assertTrue({'list', 'bouquetlist', 'timeline_now', 'timeline_text'} <= names)
            self.assertTrue({'timeline%d' % n for n in range(6)} <= names)
            self.assertEqual(any(e.get('render') == 'Pig' for e in elements), name == 'GraphicalEPGPIG')
        single = list(self.expand('EPGSelection'))
        self.assertTrue(any(e.get('source') == 'Event' and e.findtext('convert') == 'title' for e in single))
        for mode in ('default', 'text', 'number', 'image', 'both'):
            self.assertIsNotNone(self.screens['Menu'].find(".//mode[@name='%s']" % mode))
        for name, source in [('PluginBrowserGrid', 'pluginGrid'), ('PluginBrowserList', 'pluginList')]:
            self.assertIn(source, [e.get('source') for e in self.expand(name)])

    def test_template_sizes_are_idempotent_and_keep_grid(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'skinTemplates.xml'
            shutil.copyfile(SKIN / path.name, path)
            grid = ET.tostring(ET.parse(path).find("template[@name='Grid']"))
            for key, (one, two, name_pt, event_pt, number_pt) in theme.SIZES.items():
                theme.apply_list_size(path, key)
                self.assertFalse(theme.apply_list_size(path, key))
                for name, rows in [('Default', one), ('2 Lines', two)]:
                    t = ET.parse(path).find("template[@name='%s']" % name)
                    self.assertEqual(t.get('fonts'), 'NextBold;%d,Next;%d,Next;%d,Next;21' % (name_pt, event_pt, number_pt))
                    self.assertTrue(all(int(m.get('itemHeight')) == 744 // rows for m in t.findall('mode')))
                self.assertEqual(ET.tostring(ET.parse(path).find("template[@name='Grid']")), grid)

    def test_upgrade_hooks_restore_4x_colour_surface_and_list_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sk = root / SKIN.relative_to('root')
            pl = root / PLUGIN.relative_to('root')
            sk.mkdir(parents=True)
            pl.mkdir(parents=True)
            shutil.copy(PLUGIN / 'theme.py', pl)
            old = (SKIN / 'skin.xml').read_text().replace(self.colors['nextAccent'], theme.PALETTES['violet'][0])
            old = old.replace('name="nextDock" value="' + self.colors['nextDock'], 'name="nextDock" value="#60101824')
            (sk / 'skin.xml').write_text(old)
            cfg = root / 'etc/enigma2/settings'
            cfg.parent.mkdir(parents=True)
            cfg.write_text('config.plugins.aionext.listSize=xlarge\n')
            env = dict(os.environ, IPKG_INSTROOT=tmp, D='')
            subprocess.run(['sh', 'control/preinst', 'upgrade'], env=env, check=True)
            shutil.copy(SKIN / 'skin.xml', sk)
            shutil.copy(SKIN / 'skinTemplates.xml', sk)
            # If package configuration had failed, a second preinst must keep the original snapshot.
            subprocess.run(['sh', 'control/preinst', 'upgrade'], env=env, check=True)
            for _ in range(2):
                subprocess.run(['sh', 'control/postinst', 'configure'], env=env, check=True, stdout=subprocess.PIPE)
            xml_path = sk / 'skin.xml'
            self.assertEqual(theme.current_palette(xml_path), 'violet')
            self.assertEqual(theme.current_surface(xml_path), 'cinema')
            self.assertFalse((sk / '.upgrade-style.xml').exists())
            tpl = ET.parse(sk / 'skinTemplates.xml').find("template[@name='Default']/mode")
            self.assertEqual(int(tpl.get('itemHeight')), 744 // 14)

    def test_clock_and_accent_readability_over_bright_video(self):
        def luminance(rgb):
            linear = [n / 12.92 if n <= .04045 else ((n + .055) / 1.055) ** 2.4 for n in rgb]
            return sum(c*k for c, k in zip(linear, (.2126, .7152, .0722)))
        def rgb(color):
            return [int(color[i:i+2], 16) / 255.0 for i in (3, 5, 7)]
        dock = theme.SURFACES['cinema'][3]
        transparency = int(dock[1:3], 16) / 255.0
        bg = luminance([transparency + (1 - transparency) * c for c in rgb(dock)])
        colours = [self.colors['nextText'], self.colors['nextMuted'], *(v[0] for v in theme.PALETTES.values())]
        for c in colours:
            self.assertGreaterEqual((luminance(rgb(c)) + .05) / (bg + .05), 4.5, c)


if __name__ == '__main__':
    unittest.main()
