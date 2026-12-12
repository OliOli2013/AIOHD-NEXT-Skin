"""Native eCanvas plots. Coordinates are shared with the Full HD skin."""
from math import cos, sin, pi
from .telemetry import WINDOW, INTERVAL

PLOT = (950, 218)
DIAL = (152, 152)


def palette(colors):
    # Use a cool or warm counter-colour depending on the selected theme.
    accent = colors['nextAccent']
    other = 0x7AD9FF if (accent >> 16) > (accent & 255) else 0xFFBD77
    return colors['nextCard'], colors['nextTrack'], accent, other


def plot(canvas, points, now, limit, colors):
    bg, grid, first, second = colors
    width, height = PLOT
    canvas.clear()
    canvas.fill(0, 0, width, height, bg)
    for i in range(5):
        canvas.fill(6, 6 + round(i * (height - 13) / 4), width - 12, 1, grid)
        canvas.fill(6 + round(i * (width - 13) / 4), 6, 1, height - 12, grid)
    for column, color in ((1, first), (2, second)):
        last = None
        for row in points:
            tick, v = row[0], row[column]
            if v is None or tick < now - WINDOW or tick > now:
                last = None
                continue
            x = width - 7 - round((now - tick) / WINDOW * (width - 13))
            y = height - 7 - round(min(1, max(0, v / limit)) * (height - 13))
            if last is not None and tick - last[0] <= INTERVAL * 1.6:
                steep = abs(y - last[2]) > x - last[1]
                for offset in (-1, 0, 1):
                    dx, dy = (offset, 0) if steep else (0, offset)
                    canvas.line(last[1] + dx, last[2] + dy, x + dx, y + dy, color)
            else:
                canvas.fill(x-2, y-2, 5, 5, color)
            last = (tick, x, y)
        if last is not None:
            _, x, y = last
            canvas.fill(x-4, y-4, 9, 9, color)
            canvas.fill(x-1, y-1, 3, 3, bg)
    canvas.flush()


def gauge(canvas, value, colors, index):
    bg, grid, accent, other = colors
    canvas.clear()
    canvas.fill(0, 0, DIAL[0], DIAL[1], bg)
    color = (accent, other, 0xE2B891)[index]
    steps = 42
    count = 0 if value is None else round(value * steps / 100)
    for i in range(steps):
        angle = pi * (0.72 + 1.56 * i / (steps - 1))
        x, y = round(76 + 65*cos(angle)), round(76 + 65*sin(angle))
        canvas.fill(x-3, y-3, 7, 7, color if i < count else grid)
    canvas.flush()
