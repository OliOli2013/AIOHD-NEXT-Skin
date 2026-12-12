"""Classify Enigma2 service references locally, without resolving stream URLs."""
from os.path import join

ICON_ROOT = '/usr/share/enigma2/AIOHD/pulse'
TYPES = {
    'sat': 'DVB-S', 'cable': 'DVB-C', 'aerial': 'DVB-T', 'iptv': 'IPTV',
    'radio': 'RADIO', 'webradio': 'IP RADIO', 'dab': 'DAB+', 'hdmi': 'HDMI',
    'file': 'MEDIA', 'catchup': 'REPLAY', 'folder': 'BUKIET', 'marker': 'MARKER',
    'group': 'ALT', 'tv': 'TV',
}


def service_kind(ref):
    if hasattr(ref, 'toString'):
        ref = ref.toString()
    if not isinstance(ref, str):
        return 'tv'
    parts = ref.split(':', 10)
    try:
        system, flags = int(parts[0]), int(parts[1])
        if flags & 64:
            return 'marker'
        if flags & 128:
            return 'group'
        if flags & 3:
            return 'folder'
        if system == 4115:
            return 'dab'
        if system == 8192:
            return 'hdmi'
        audio = int(parts[2], 16) in (2, 10)
        namespace = int(parts[6], 16) >> 16
    except (ValueError, IndexError):
        return 'tv'
    path = parts[10].lower() if len(parts) == 11 else ''
    if path.startswith(('/', '%2f', 'file:', 'file%3a')):
        return 'file'
    if 'catchupdays=' in path or 'catchupdays%3d' in path:
        return 'catchup'
    if '://' in path or '%3a//' in path or '%3a%2f%2f' in path or system in (4097, 5001, 5002, 8193):
        return 'webradio' if audio else 'iptv'
    if audio:
        return 'radio'
    if system in (1, 257):
        return {0xFFFF: 'cable', 0xEEEE: 'aerial'}.get(namespace, 'sat')
    return 'tv'


def icon_path(key):
    return join(ICON_ROOT, key + '.png')


def install_icons(service_list, loader):
    """Only modify this templated list. Keep the receiver's own picon resolver first."""
    if getattr(service_list, '_aio_icons', False):
        return
    original = service_list.buildOptionEntryServicePicon
    original_type = service_list.buildOptionEntryServicePixmap
    cache = {}

    def image(key):
        if key not in cache:
            try:
                cache[key] = loader(path=icon_path(key), cached=True)
            except (OSError, RuntimeError, TypeError):
                cache[key] = None
        return cache[key]

    def logo(ref):
        return original(ref) or image('logo-' + service_kind(ref))

    def icon(ref):
        return image(service_kind(ref)) or original_type(ref)

    service_list.buildOptionEntryServicePicon = logo
    service_list.buildOptionEntryServicePixmap = icon
    for attr, key in (('picFolder', 'folder'), ('picMarker', 'marker'), ('picCrypto', 'lock'),
                      ('picRecord', 'record'), ('picFavorites', 'favorite')):
        pixmap = image(key)
        if pixmap is not None:
            setattr(service_list, attr, pixmap)
    service_list._aio_icons = True
