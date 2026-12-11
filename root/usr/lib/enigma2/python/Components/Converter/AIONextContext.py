# -*- coding: utf-8 -*-
"""Programme title and live EPG progress for skin widgets."""
from time import time
from Components.Converter.Converter import Converter
from Components.Converter.Poll import Poll
from Components.Element import cached
from Components.config import config


def event_percent(begin, duration, now):
    if duration <= 0 or now < begin or now >= begin + duration:
        return None
    return max(0, min(100, int((now - begin) * 100 / duration)))


class AIONextContext(Poll, Converter):
    def __init__(self, argument):
        Converter.__init__(self, argument)
        Poll.__init__(self)
        self.show_title = argument == 'title'
        if not self.show_title:
            self.poll_interval = 15000
            self.poll_enabled = True

    @cached
    def getText(self):
        try:
            event = self.source.event
            if self.show_title:
                title = (event.getEventName() or '').strip() if event is not None else ''
                if title:
                    return title
                return 'Brak informacji o programie' if config.osd.language.value.startswith('pl') else 'No programme information'
            if event is not None:
                value = event_percent(event.getBeginTime(), event.getDuration(), time())
                if value is not None:
                    return '%d%%' % value
        except Exception:
            pass
        return '—'

    text = property(getText)
