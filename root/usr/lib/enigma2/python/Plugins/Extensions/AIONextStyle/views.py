"""Opt-in presets for OpenATV's own screen, list and picon selectors."""
VIEWS = {
    'pulse': ('ChannelSelectionDefault', 'Pulse'),
    'orbit': ('ChannelSelectionFocus', 'Orbit'),
    'classic': ('ChannelSelectionDefault', 'Default'),
    'double': ('ChannelSelectionDefault', '2 Lines'),
    'legacy': ('', None),
}


def choices(setting):
    if hasattr(setting, 'getChoices'):
        return setting.getChoices()
    return [v[0] if isinstance(v, tuple) else v for v in getattr(setting, 'choices', ())]


def supported(cfg):
    active = getattr(getattr(getattr(cfg, 'skin', None), 'primary_skin', None), 'value', '')
    section = getattr(cfg, 'channelSelection', None)
    if not active.endswith('AIOHD/skin.xml') or section is None:
        return []
    screens = choices(getattr(section, 'screenStyle', None))
    templates = choices(getattr(section, 'widgetStyle', None))
    return [key for key, (screen, template) in VIEWS.items()
            if screen in screens and (not template or template in templates)]


def apply_view(cfg, view, icons):
    if view == 'keep' and icons == 'auto':
        return False
    available = supported(cfg)
    if not available or (view != 'keep' and view not in available):
        return False
    section = cfg.channelSelection
    values = {}
    if view != 'keep':
        screen, template = VIEWS[view]
        values['screenStyle'] = screen
        if template:
            values['widgetStyle'] = template
    if icons == 'auto' and view in ('pulse', 'orbit'):
        icons = 'both'
    if icons != 'auto':
        values['showPicon'] = icons in ('both', 'logos')
        values['showServiceTypeIcon'] = icons in ('both', 'types')
    changed = False
    for name, value in values.items():
        field = getattr(section, name, None)
        if field is not None and field.value != value:
            field.value = value
            field.save()
            changed = True
    return changed
