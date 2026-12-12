"""Compact label for the selected service, without exposing media URLs."""
from Components.Converter.Converter import Converter
from Components.Element import cached
from Plugins.Extensions.AIONextStyle.services import service_kind, TYPES


class AIOServiceType(Converter):
    @cached
    def getText(self):
        ref = getattr(self.source, 'service', None)
        return TYPES[service_kind(ref)] if ref else ''

    text = property(getText)
