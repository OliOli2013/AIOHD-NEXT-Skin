"""Receiver-independent regression tests for Meridian Pulse."""
import importlib
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
from xml.etree import ElementTree as ET

EXTENSIONS = Path('root/usr/lib/enigma2/python/Plugins/Extensions')
SKIN = Path('root/usr/share/enigma2/AIOHD')
with patch.object(sys, 'path', [str(EXTENSIONS)] + sys.path):
    from AIONextStyle import charts, services, telemetry, views


class Field:
    def __init__(self, value, options=()):
        self.value = value
        self.options = options
        self.saved = 0

    def getChoices(self):
        return list(self.options)

    def save(self):
        self.saved += 1


class TestLists(unittest.TestCase):
    def setUp(self):
        self.xml = ET.parse(SKIN / 'skinfiles/skin_channelselection.xml')
        self.tpl = ET.parse(SKIN / 'skinTemplates.xml')
        screens = [''] + [s.get('name') for s in self.xml.findall("screen[@base='ChannelSelection']")]
        styles = [s.get('name') for s in self.tpl.findall("template[@component='serviceList']")]
        self.section = NS(screenStyle=Field('', screens), widgetStyle=Field('Default', styles),
                          showPicon=Field(False), showServiceTypeIcon=Field(False))
        self.config = NS(skin=NS(primary_skin=Field('AIOHD/skin.xml')), channelSelection=self.section)

    def test_native_presets_are_opt_in(self):
        self.assertEqual(views.supported(self.config), list(views.VIEWS))
        self.assertFalse(views.apply_view(self.config, 'keep', 'auto'))
        self.assertFalse(self.section.showPicon.value)
        self.assertTrue(views.apply_view(self.config, 'orbit', 'auto'))
        self.assertTrue(self.section.showPicon.value and self.section.showServiceTypeIcon.value)
        self.assertEqual(self.section.widgetStyle.value, 'Orbit')
        self.assertEqual(self.section.screenStyle.value, 'ChannelSelectionFocus')
        self.assertFalse(views.apply_view(self.config, 'orbit', 'auto'))
        self.assertEqual(self.section.widgetStyle.saved, 1)
        self.assertTrue(views.apply_view(self.config, 'pulse', 'types'))
        self.assertFalse(self.section.showPicon.value)
        self.assertTrue(self.section.showServiceTypeIcon.value)
        self.assertTrue(views.apply_view(self.config, 'legacy', 'auto'))
        self.assertEqual(self.section.screenStyle.value, '')

    def test_unsupported_image_and_other_skin(self):
        self.assertEqual(views.supported(NS()), [])
        self.section.widgetStyle.options.remove('Orbit')
        self.assertFalse(views.apply_view(self.config, 'orbit', 'both'))
        self.assertFalse(self.section.showPicon.value)
        self.config.skin.primary_skin.value = 'MetrixHD/skin.xml'
        self.assertEqual(views.supported(self.config), [])

    def test_screens_and_tile_bounds(self):
        for key in ('pulse', 'orbit'):
            screen, name = views.VIEWS[key]
            panel = self.xml.find("screen[@name='%s']/panel" % screen).get('name')
            content = self.xml.find("screen[@name='%s']" % panel)
            self.assertEqual(content.find("widget[@name='list']").get('size'), '1060,744')
            self.assertEqual(content.find("widget[@render='Pig']") is None, key == 'orbit')
            self.assertEqual(len(content.findall("widget/convert[@type='AIONextEvent']")), 8)
            self.assertIn('configure_channel_list(self)', content.findtext('applet'))
            for item in content:
                if item.get('position'):
                    x, y = map(int, item.get('position').split(','))
                    w, h = map(int, item.get('size').split(','))
                    self.assertTrue(0 <= x < x+w <= 1920 and 0 <= y < y+h <= 1080)
            template = self.tpl.find("template[@name='%s']" % name)
            self.assertEqual({m.get('name') for m in template}, {'other', 'bouquets', 'services'})
            for mode in template:
                width, height = int(mode.get('itemWidth')), int(mode.get('itemHeight'))
                grid = key == 'orbit' and mode.get('name') != 'other'
                self.assertEqual(mode.get('orientation'), 'grid' if grid else 'vertical')
                self.assertEqual((1032 // width, 744 // height), (3, 3) if grid else (1, 7))
                if mode.get('name') != 'other':
                    indexes = {el.get('index') for el in mode}
                    self.assertTrue({'Picon', 'ServiceTypeImage', 'ServiceName', 'Progress', 'Title1'} <= indexes)
                    if key == 'pulse':
                        self.assertTrue({'StartTime1', 'StartTime2', 'Title2'} <= indexes)
                for el in mode:
                    x, y = map(int, el.get('position').split(','))
                    w, h = map(int, el.get('size').split(','))
                    self.assertTrue(0 <= x < x+w <= width and 0 <= y < y+h <= height, el.attrib)
                    if el.get('index') == 'Picon':
                        for ratio in (167, 235, 250):
                            self.assertLessEqual(x + h * ratio // 100, 285 if grid else 240)

    def test_service_types_and_embedded_assets(self):
        for expected, service in {
            'sat': '1:0:19:A:2:3:820000:0:0:0:',
            'aerial': '1:0:1:1:2:3:EEEE0000:0:0:0:',
            'cable': '1:0:1:1:2:3:FFFF0000:0:0:0:',
            'radio': '1:0:A:1:2:3:820000:0:0:0:',
            'iptv': '5002:0:1:0:0:0:0:0:0:0:https%3A//example.invalid/tv',
            'webradio': '4097:0:2:0:0:0:0:0:0:0:http://example.invalid/audio',
            'catchup': '1:0:1:0:0:0:0:0:0:0:https%3a//example.invalid/?catchupdays=2',
            'file': '4097:0:1:0:0:0:0:0:0:0:/media/hdd/movie.ts',
            'folder': '1:7:1:0:0:0:0:0:0:0:FROM BOUQUET',
            'marker': '1:64:0:0:0:0:0:0:0:0:',
            'group': '1:134:1:0:0:0:0:0:0:0:',
            'dab': '4115:0:2:0:0:0:0:0:0:0:',
            'hdmi': '8192:0:1:0:0:0:0:0:0:0:',
            'tv': 'invalid'
        }.items():
            self.assertEqual(services.service_kind(NS(toString=lambda: service)), expected)
            for prefix in ('', 'logo-'):
                png = SKIN / 'pulse' / (prefix + expected + '.png')
                self.assertEqual(png.read_bytes()[:8], b'\x89PNG\r\n\x1a\n')

    def test_original_logo_has_priority_and_cache_is_per_list(self):
        calls = []
        obj = NS(buildOptionEntryServicePicon=lambda ref: 'installed' if ref == 'hit' else None,
                 buildOptionEntryServicePixmap=lambda ref: 'original')
        def loader(path, cached):
            calls.append(path)
            return Path(path).name
        services.install_icons(obj, loader)
        first = obj.buildOptionEntryServicePicon
        services.install_icons(obj, loader)
        self.assertIs(obj.buildOptionEntryServicePicon, first)
        self.assertEqual(first('hit'), 'installed')
        ref = '4097:0:1:0:0:0:0:0:0:0:https%3a//example.invalid'
        for _ in range(10):
            self.assertEqual(first(ref), 'logo-iptv.png')
            self.assertEqual(obj.buildOptionEntryServicePixmap(ref), 'iptv.png')
        self.assertEqual(len(calls), 7)
        self.assertTrue(all('example.invalid' not in p for p in calls))


class Canvas:
    def __init__(self):
        self.clear()
        self.flushes = 0

    def clear(self):
        self.ops = []

    def fill(self, x, y, w, h, color):
        self.ops.append((x, y, x + w - 1, y + h - 1))

    def line(self, x, y, u, v, color):
        self.ops.append((x, y, u, v))

    def flush(self):
        self.flushes += 1


class TestTelemetry(unittest.TestCase):
    def test_proc_samples_and_units(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'data'
            self.assertIsNone(telemetry.read(lambda: telemetry.cpu_snapshot(path)))
            path.write_text('cpu  150 10 40 400 20 1 4 5 99 10\ncpu0  0 0 0 0')
            self.assertEqual(telemetry.cpu_snapshot(path), (630, 420))
            path.write_text('lo: 997 0 0 0 0 0 0 0 10\neth0: 2000000 0 0 0 0 0 0 0 1000000\n')
            net = telemetry.net_snapshot(path)
        self.assertEqual(net, {'eth0': (2000000, 1000000)})
        self.assertEqual(telemetry.rates({'eth0': (0, 0)}, net, 2), (8, 4))
        for bad in (None, {}, {'wlan0': (0, 0)}, {'eth0': (5000000, 1000000)}):
            self.assertEqual(telemetry.rates(bad, net, 2), (None, None))
        self.assertEqual(telemetry.load_percent((400, 200), (500, 220)), 80)
        self.assertIsNone(telemetry.load_percent((400, 200), (300, 220)))

    def test_dvb_units_missing_and_sentinels(self):
        self.assertEqual(telemetry.signal_values({'tuner_signal_quality': 65535, 'agc': 32768,
                                                 'tuner_bit_error_rate': 137}), (100, 50, 137))
        self.assertEqual(telemetry.signal_values({'snr': 65536, 'agc': -1, 'ber': -1}), (None, None, None))
        self.assertEqual(telemetry.signal_values({'snr': 0, 'agc': 0, 'ber': 0}), (0, 0, 0))
        self.assertEqual(telemetry.scale([(1, None, 2.71), (3, 0, 1)]), 5)

    def test_bounded_history_and_chart_geometry(self):
        h = telemetry.History()
        for i in range(500):
            h.append(i * 2, i % 2 * 100, None if i % 3 else 90)
        self.assertEqual(len(h.items), 61)
        self.assertEqual(h.items[0][0], 878)
        canvas = Canvas()
        colors = (0, 1, 2, 3)
        charts.plot(canvas, h.items, 998, 100, colors)
        self.bounds(canvas, *charts.PLOT)
        self.assertLess(len(canvas.ops), 400)
        for value in (None, 0, 50, 100):
            charts.gauge(canvas, value, colors, 0)
            self.bounds(canvas, *charts.DIAL)
        self.assertEqual(canvas.flushes, 5)
        screen = ET.parse(SKIN / 'skinfiles/skin_meridian.xml').find("screen[@name='AIONextDashboard']")
        sizes = {e.get('source'): tuple(map(int, e.get('size').split(',')))
                 for e in screen.findall("widget[@render='Canvas']")}
        self.assertEqual(sizes, {**dict.fromkeys(('signalPlot', 'trafficPlot'), charts.PLOT),
                                 **dict.fromkeys(('cpuRing', 'ramRing', 'diskRing'), charts.DIAL)})

    def bounds(self, canvas, width, height):
        for x, y, u, v in canvas.ops:
            self.assertTrue(0 <= x < width and 0 <= u < width and 0 <= y < height and 0 <= v < height)


class Screen(dict):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.onShow, self.onHide, self.onClose = [], [], []

    def close(self):
        for callback in self.onClose:
            callback()


class Timer:
    def __init__(self):
        self.callback = []
        self.interval = 0

    def start(self, interval, once):
        self.interval = interval

    def stop(self):
        self.interval = 0


class Label:
    def __init__(self, text):
        self.text = text
        self.instance = NS(setForegroundColor=lambda color: None)

    def setText(self, text):
        self.text = text


class TestScreen(unittest.TestCase):
    def test_dashboard_timer_dvb_to_iptv_restart_and_manual_ok(self):
        modules = {
            'enigma': NS(eTimer=Timer, gRGB=lambda c: c), 'skin': NS(colors={}),
            'Components.Sources.CanvasSource': NS(CanvasSource=Canvas),
            'Screens.Screen': NS(Screen=Screen), 'Components.Label': NS(Label=Label),
            'Components.ActionMap': NS(ActionMap=lambda *args: args),
            'AIONextStyle.settings': NS(tr=lambda pl, en: pl),
        }
        def status(data):
            data.update(snr=65535, agc=0, ber=37)
        service = NS(info=lambda: None, frontendInfo=lambda: NS(getFrontendStatus=status))
        nav = NS(getCurrentService=lambda: service, getRecordings=lambda: [],
                 getCurrentlyPlayingServiceReference=lambda: NS(toString=lambda: 'selected'))
        with patch.dict(sys.modules, modules):
            mod = importlib.import_module('AIONextStyle.dashboard')
            mod.monotonic = iter([1, 1.1, 3, 5, 7, 9]).__next__
            mod.memory_snapshot = lambda: (256, 1024)
            mod.disk_snapshot = lambda path: (1, 4)
            mod.net_snapshot = lambda: {'eth0': (50, 100)}
            mod.cpu_snapshot = iter([(100, 50), (200, 125), (300, 180), (400, 200), (500, 300)]).__next__
            screen = mod.AIONextDashboard(NS(nav=nav))
            screen.onShow[0]()
            self.assertEqual(screen.timer.interval, 2000)
            self.assertEqual(screen['signal'].text, 'BER   37')
            self.assertEqual(screen['primaryA'].text, 'SNR   100%')
            self.assertEqual(screen['disk'].text, '75%')
            self.assertEqual(screen['cpu'].text, '—')
            screen.refresh()
            self.assertEqual(len(screen.trace.items), 1)
            screen.timer.callback[0]()
            self.assertEqual(screen['cpu'].text, '25%')
            self.assertEqual(len(screen.trace.items), 2)
            service.frontendInfo = lambda: None
            screen.refresh()
            self.assertEqual(screen['primaryA'].text, 'CPU   45%')
            self.assertEqual(len(screen.trace.items), 1)
            self.assertEqual(len(screen.traffic.items), 3)
            screen.onHide[0]()
            self.assertEqual(screen.timer.interval, 0)
            screen.onShow[0]()
            self.assertEqual(len(screen.traffic.items), 1)
            self.assertEqual(screen['cpu'].text, '—')
            screen.close()
            self.assertEqual(screen.timer.interval, 0)
            self.assertEqual(screen.timer.callback, [])

    def test_renderer_selection_and_playback(self):
        class Renderer:
            CHANGED_CLEAR = 2
            CHANGED_DEFAULT = 0

            def applySkin(self, desktop, parent):
                return True
        fake = NS(usage=NS(showpicon=Field(True)))
        modules = {
            'enigma': NS(ePixmap=object), 'skin': NS(parseScale=lambda s: 7),
            'Components.Renderer.Renderer': NS(Renderer=Renderer),
            'Components.Renderer': NS(Picon=NS(getPiconName=lambda ref: 'channel.png',
                                                getChannelSelectionPiconName=lambda ref: 'list.png')),
            'Components.config': NS(config=fake), 'Plugins.Extensions.AIONextStyle.services': services,
        }
        with patch.dict(sys.modules, modules):
            spec = importlib.util.spec_from_file_location('pulse_renderer', EXTENSIONS.parents[1] /
                                                         'Components/Renderer/AIOServicePicon.py')
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            mod.exists = lambda path: True
            ref = NS(toString=lambda: '1:0:1:0:0:0:EEEE0000:0:0:0:')
            renderer = mod.AIOServicePicon()
            changes = []
            renderer.source = NS(service=ref)
            renderer.instance = NS(setPixmapScale=lambda flags: None, setPixmapFromFile=changes.append,
                                   show=lambda: None, hide=lambda: changes.append('hidden'))
            renderer.skinAttributes = [('role', 'logo'), ('size', '120,120')]
            renderer.applySkin(None, None)
            self.assertEqual(changes[-1], 'list.png')
            renderer.source = NS(serviceref=ref)
            renderer.changed((1,))
            self.assertEqual(changes[-1], 'channel.png')
            fake.usage.showpicon.value = False
            renderer.changed((1,))
            self.assertEqual(changes[-1], 'hidden')
            renderer.role = 'type'
            renderer.changed((1,))
            self.assertTrue(changes[-1].endswith('/aerial.png'))
            renderer.changed((renderer.CHANGED_CLEAR,))
            self.assertEqual(changes[-1], 'hidden')
