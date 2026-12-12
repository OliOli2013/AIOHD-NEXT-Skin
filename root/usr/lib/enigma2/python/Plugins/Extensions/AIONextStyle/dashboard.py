# -*- coding: utf-8 -*-
"""Read-only live receiver information; no external processes, no network."""
from time import time, monotonic, strftime, localtime
from os import statvfs
from enigma import eTimer, gRGB
from skin import colors
from Components.Sources.CanvasSource import CanvasSource
from .telemetry import History, INTERVAL, cpu_snapshot, net_snapshot, read, load_percent, rates, signal_values, scale
from .charts import gauge, palette, plot
from Screens.Screen import Screen
from Components.Label import Label
from Components.ActionMap import ActionMap
from .settings import tr


def memory_snapshot(path='/proc/meminfo'):
    values = {}
    with open(path, 'r') as handle:
        for line in handle:
            name, _, value = line.partition(':')
            if name in ('MemTotal', 'MemAvailable', 'MemFree', 'Buffers', 'Cached'):
                values[name] = int(value.split()[0])
    total = values['MemTotal']
    free = values.get('MemAvailable', sum(values.get(k, 0) for k in ('MemFree', 'Buffers', 'Cached')))
    return max(0, total - free) // 1024, total // 1024


def disk_snapshot(path):
    fs = statvfs(path)
    return fs.f_bavail * fs.f_frsize / (1024 ** 3), fs.f_blocks * fs.f_frsize / (1024 ** 3)


class AIONextDashboard(Screen):
    skin = '''<screen name="AIONextDashboard" position="center,center" size="1500,850" title="AIOHD NEXT / Live Center" flags="wfNoBorder" backgroundColor="#000B111A">
      <eLabel position="0,0" size="1500,5" backgroundColor="#0034D6CF" />
      <eLabel text="NEXT / LIVE CENTER" position="38,28" size="970,68" font="Regular;42" foregroundColor="#00F2F5FA" backgroundColor="#000B111A" />
      <widget name="clock" position="1030,28" size="430,68" font="Regular;32" halign="right" foregroundColor="#0034D6CF" backgroundColor="#000B111A" />
      <eLabel position="38,118" size="920,300" backgroundColor="#00141E2A" zPosition="-1" />
      <eLabel text="01 / LIVE" position="64,136" size="860,40" font="Regular;24" foregroundColor="#0034D6CF" backgroundColor="#00141E2A" />
      <widget name="channel" position="64,184" size="860,54" font="Regular;36" foregroundColor="#00F2F5FA" backgroundColor="#00141E2A" noWrap="1" />
      <widget name="event" position="64,248" size="860,72" font="Regular;29" foregroundColor="#00F2F5FA" backgroundColor="#00141E2A" />
      <widget name="next" position="64,334" size="860,62" font="Regular;23" foregroundColor="#00ADBACA" backgroundColor="#00141E2A" />
      <eLabel position="978,118" size="484,300" backgroundColor="#00141E2A" zPosition="-1" />
      <eLabel text="02 / SIGNAL" position="1004,136" size="432,40" font="Regular;24" foregroundColor="#0034D6CF" backgroundColor="#00141E2A" />
      <widget name="signal" position="1004,186" size="432,200" font="Regular;30" foregroundColor="#00F2F5FA" backgroundColor="#00141E2A" />
      <eLabel position="38,438" size="920,300" backgroundColor="#00141E2A" zPosition="-1" />
      <eLabel text="03 / SYSTEM" position="64,456" size="860,40" font="Regular;24" foregroundColor="#0034D6CF" backgroundColor="#00141E2A" />
      <widget name="system" position="64,512" size="860,200" font="Regular;30" foregroundColor="#00F2F5FA" backgroundColor="#00141E2A" />
      <eLabel position="978,438" size="484,300" backgroundColor="#00141E2A" zPosition="-1" />
      <eLabel text="04 / MEDIA" position="1004,456" size="432,40" font="Regular;24" foregroundColor="#0034D6CF" backgroundColor="#00141E2A" />
      <widget name="media" position="1004,512" size="432,200" font="Regular;28" foregroundColor="#00F2F5FA" backgroundColor="#00141E2A" />
      <widget name="hint" position="38,772" size="1424,48" font="Regular;24" foregroundColor="#00ADBACA" backgroundColor="#000B111A" />
    </screen>'''

    def __init__(self, session):
        Screen.__init__(self, session)
        for name in ('clock', 'channel', 'event', 'next', 'signal', 'system', 'media', 'mode',
                     'primaryA', 'primaryB', 'network', 'rx', 'tx', 'maxRate', 'midRate',
                     'cpu', 'ram', 'disk', 'serviceTitle', 'systemTitle', 'now1', 'now2'):
            self[name] = Label('—')
        for name in ('signalPlot', 'trafficPlot', 'cpuRing', 'ramRing', 'diskRing'):
            self[name] = CanvasSource()
        self['hint'] = Label(tr('OK   Odśwież        EXIT   Zamknij        •        Historia z ostatnich 120 s        •        Pomiar co 2 s',
                                'OK   Refresh        EXIT   Close        •        Last 120 seconds        •        Sample every 2 seconds'))
        self['network'].setText(tr('Sieć tunera', 'Receiver traffic'))
        self['serviceTitle'].setText(tr('Teraz na antenie', 'Now playing'))
        self['systemTitle'].setText(tr('Zasoby odbiornika', 'Receiver resources'))
        for key in ('now1', 'now2'):
            self[key].setText(tr('teraz', 'now'))
        self['actions'] = ActionMap(['OkCancelActions'], {'cancel': self.close, 'ok': self.refresh}, -1)
        self.timer = eTimer()
        self.connection = None
        try:
            self.connection = self.timer.timeout.connect(self.refresh)
        except AttributeError:
            self.timer.callback.append(self.refresh)
        self.onShow.append(self.start)
        self.onHide.append(self.stop)
        self.onClose.append(self.shutdown)

    def start(self):
        self.trace, self.traffic = History(), History()
        self.previous_cpu = self.previous_net = self.last_tick = self.source_id = None
        self.colors = palette({key: colors[key].argb() if key in colors else default for key, default in (
            ('nextCard', 0x141E2A), ('nextTrack', 0x2B3C4D), ('nextAccent', 0xD5EAA2))})
        for i, key in enumerate(('primaryA', 'primaryB', 'rx', 'tx')):
            if self[key].instance is not None:
                self[key].instance.setForegroundColor(gRGB(self.colors[2 + i % 2]))
        self.refresh()
        self.timer.start(INTERVAL * 1000, False)

    def stop(self):
        self.timer.stop()

    def shutdown(self):
        self.stop()
        if self.connection is not None:
            self.connection = None
        elif hasattr(self.timer, 'callback') and self.refresh in self.timer.callback:
            self.timer.callback.remove(self.refresh)

    def service_info(self):
        nav = self.session.nav
        service = info = source_id = None
        channel = event = following = '—'
        try:
            service = nav.getCurrentService()
            ref = nav.getCurrentlyPlayingServiceReference()
            if ref:
                source_id = hash(ref.toString())
            info = service and service.info()
            if info:
                channel = info.getName() or channel
                current = info.getEvent(0)
                if current:
                    event = current.getEventName() or event
                    duration = current.getDuration()
                    if duration > 0:
                        remaining = max(0, int((current.getBeginTime() + duration - time()) / 60))
                        event += tr('   ·   %d min do końca', '   ·   %d min left') % remaining
                nxt = info.getEvent(1)
                if nxt:
                    following = strftime('%H:%M', localtime(nxt.getBeginTime())) + '   ' + (nxt.getEventName() or '—')
        except (AttributeError, RuntimeError, TypeError, ValueError, OSError, OverflowError):
            pass
        self['channel'].setText(channel)
        self['event'].setText(event)
        self['next'].setText(following)
        data = {}
        try:
            fe = service and service.frontendInfo()
            if fe:
                try:
                    status = fe.getFrontendStatus()
                except TypeError:
                    status = fe.getFrontendStatus(data)
                if isinstance(status, dict):
                    data = status
        except (AttributeError, TypeError, RuntimeError, OSError):
            pass
        return source_id, signal_values(data)

    def refresh(self):
        self['clock'].setText(strftime('%d.%m.%Y  %H:%M:%S'))
        identity, (snr, agc, ber) = self.service_info()
        tick = monotonic()
        seconds = tick - self.last_tick if self.last_tick is not None else 0
        # The OK button can refresh EPG text without distorting the sample interval.
        if self.last_tick is not None and seconds < INTERVAL * 0.8:
            return
        cpu_data, net_data = read(cpu_snapshot), read(net_snapshot)
        cpu = load_percent(self.previous_cpu, cpu_data)
        rx, tx = rates(self.previous_net, net_data, seconds)
        self.previous_cpu, self.previous_net, self.last_tick = cpu_data, net_data, tick
        used, total = read(memory_snapshot) or (None, None)
        free, capacity = read(lambda: disk_snapshot('/')) or (None, None)
        ram = round(100 * used / total) if total else None
        disk = max(0, min(100, round(100 * (1 - free / capacity)))) if capacity else None
        self['system'].setText('RAM   %d / %d MiB' % (used, total) if total else 'RAM   —')
        storage = (tr('Root   %.1f GiB wolne', 'Root   %.1f GiB free') % free) if capacity else 'Root   —'
        try:
            count = len(self.session.nav.getRecordings())
            storage += tr('     •     Aktywne nagrania  %d', '     •     Recordings  %d') % count
        except (AttributeError, RuntimeError, TypeError):
            pass
        self['media'].setText(storage)
        for i, (key, value) in enumerate((('cpu', cpu), ('ram', ram), ('disk', disk))):
            self[key].setText(percent(value))
            gauge(self[key + 'Ring'], value, self.colors, i)

        dvb = snr is not None or agc is not None
        if self.source_id != (identity, dvb):
            self.trace.items.clear()
            self.source_id = (identity, dvb)
        a, b = (snr, agc) if dvb else (cpu, ram)
        self.trace.append(tick, a, b)
        self['mode'].setText(tr('Sygnał DVB', 'DVB signal') if dvb else tr('Obciążenie', 'System load'))
        self['primaryA'].setText(('SNR   ' if dvb else 'CPU   ') + percent(a))
        self['primaryB'].setText(('AGC   ' if dvb else 'RAM   ') + percent(b))
        summary = 'BER   ' + ('—' if ber is None else str(ber))
        if self['mode'].instance is None:  # compact fallback on other skins
            summary = 'SNR   %s\nAGC   %s\n%s' % (percent(snr), percent(agc), summary)
        self['signal'].setText(summary if dvb else tr('Brak danych DVB', 'No DVB data'))
        plot(self['signalPlot'], self.trace.items, tick, 100, self.colors)

        self.traffic.append(tick, rx, tx)
        peak = scale(self.traffic.items)
        self['maxRate'].setText('%g' % peak)
        self['midRate'].setText('%g' % (peak / 2))
        for key, value in (('rx', rx), ('tx', tx)):
            rate = '—' if value is None else '%.2f' % value
            self[key].setText('%s   %s Mb/s' % (key.upper(), rate))
        plot(self['trafficPlot'], self.traffic.items, tick, peak, self.colors)


def percent(value):
    return '—' if value is None else '%d%%' % value
