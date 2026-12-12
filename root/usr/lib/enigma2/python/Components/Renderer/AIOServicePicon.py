"""AIOHD service glyphs for both the tuned and the highlighted reference."""
from os.path import exists
from enigma import ePixmap
from skin import parseScale
from Components.Renderer.Renderer import Renderer
from Components.Renderer import Picon
from Components.config import config
from Plugins.Extensions.AIONextStyle.services import service_kind, icon_path


class AIOServicePicon(Renderer):
    GUI_WIDGET = ePixmap

    def __init__(self):
        Renderer.__init__(self)
        self.role = 'type'
        self.last = None

    def applySkin(self, desktop, parent):
        attrs = []
        for key, value in self.skinAttributes:
            if key == 'role':
                self.role = value
            else:
                attrs.append((key, value))
        self.skinAttributes = attrs
        result = Renderer.applySkin(self, desktop, parent)
        self.changed((self.CHANGED_DEFAULT,))
        return result

    def postWidgetCreate(self, instance):
        self.last = None

    def picture(self, ref):
        kind = service_kind(ref)
        if self.role == 'logo':
            if not getattr(getattr(config.usage, 'showpicon', None), 'value', True):
                return ''
            try:
                name = ref.toString()
                dab = getattr(Picon, 'getDABImage', None)
                lookup = Picon.getPiconName
                if not hasattr(self.source, 'serviceref'):
                    lookup = getattr(Picon, 'getChannelSelectionPiconName', lookup)
                path = (dab and kind == 'dab' and dab(name)) or lookup(name)
                if path and exists(path):
                    return path
            except (AttributeError, OSError, TypeError, RuntimeError):
                pass
            return icon_path('logo-' + kind)
        return icon_path(kind)

    def changed(self, what):
        if self.instance is None:
            return
        ref = getattr(self.source, 'serviceref', None)
        if ref is None:
            ref = getattr(self.source, 'service', None)
        path = self.picture(ref) if ref and what[0] != self.CHANGED_CLEAR else ''
        if path != self.last:
            self.last = path
            if path and exists(path):
                self.instance.setPixmapScale(parseScale('centerScaled'))
                self.instance.setPixmapFromFile(path)
                self.instance.show()
            else:
                self.instance.hide()
