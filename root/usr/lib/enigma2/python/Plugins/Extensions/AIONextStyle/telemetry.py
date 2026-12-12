"""Bounded, monotonic receiver telemetry. A missing measurement stays missing."""
from collections import deque
from math import ceil, floor, log10

INTERVAL = 2
WINDOW = 120


def cpu_snapshot(path='/proc/stat'):
    with open(path) as source:
        fields = source.readline().split()
    if not fields or fields[0] != 'cpu' or len(fields) < 5:
        return None
    values = list(map(int, fields[1:9]))  # guest time is already counted in user/nice
    return sum(values), sum(values[3:5])


def net_snapshot(path='/proc/net/dev'):
    ports = {}
    with open(path) as source:
        for line in source:
            name, sep, values = line.partition(':')
            name = name.strip()
            fields = values.split()
            if sep and name != 'lo' and len(fields) >= 9:
                ports[name] = (int(fields[0]), int(fields[8]))
    return ports


def read(reader):
    try:
        return reader()
    except (OSError, ValueError, IndexError, KeyError):
        return None


def load_percent(previous, current):
    if previous and current:
        elapsed, idle = (new - old for old, new in zip(previous, current))
        if elapsed > 0 and 0 <= idle <= elapsed:
            return round(100 * (elapsed - idle) / elapsed)
    return None


def rates(previous, current, seconds):
    if not previous or not current or previous.keys() != current.keys() or seconds <= 0:
        return None, None
    total = [0, 0]
    for name in current:
        for i in (0, 1):
            delta = current[name][i] - previous[name][i]
            if delta < 0:  # adapter reset or counter wrap
                return None, None
            total[i] += delta
    return tuple(n * 8 / (seconds * 1000000) for n in total)


def signal_values(data):
    def value(key, alias, limit):
        v = data.get(key, data.get(alias))
        if isinstance(v, int) and 0 <= v <= limit:
            return v
        return None

    def percent(key, alias):
        v = value(key, alias, 65535)
        return None if v is None else round(v * 100 / 65535)

    return (percent('tuner_signal_quality', 'snr'), percent('tuner_signal_power', 'agc'),
            value('tuner_bit_error_rate', 'ber', 0xFFFFFFFE))


def scale(points):
    peak = max([1] + [v for _, a, b in points for v in (a, b) if v is not None])
    step = 10 ** floor(log10(peak))
    return next(f * step for f in (1, 2, 5, 10) if f * step >= peak)


class History:
    def __init__(self):
        self.items = deque(maxlen=WINDOW // INTERVAL + 2)

    def append(self, now, first, second):
        while self.items and self.items[0][0] < now - WINDOW:
            self.items.popleft()
        self.items.append((now, first, second))
