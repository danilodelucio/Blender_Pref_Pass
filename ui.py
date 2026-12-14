# Pref Pass - the checkbox, drawn at the end of the view layer's Data passes
# panel (Cycles and EEVEE).
# Author: Danilo de Lucio (danilodelucio.com)
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy

# The Data passes panels the checkbox joins (whichever exist in this Blender).
_PANELS = ("CYCLES_RENDER_PT_passes_data", "VIEWLAYER_PT_eevee_layer_passes_data")


def _draw(self, context):
    view_layer = context.view_layer
    layout = self.layout
    layout.use_property_split = True
    layout.use_property_decorate = False
    # No heading: the row reads like one more of the panel's own passes.
    row = layout.row(align=True)
    row.prop(view_layer, "pref_pass", text="Pref")
    if view_layer.pref_pass:
        # Picks up materials/objects added later (automatic only with the
        # add-on's "Auto Update" preference on).
        row.operator("pref_pass.update", text="", icon="FILE_REFRESH")


_appended = []


def register():
    """Join the Data passes panels of the render engines."""
    for name in _PANELS:
        panel = getattr(bpy.types, name, None)
        if panel is not None and panel not in _appended:
            panel.append(_draw)
            _appended.append(panel)


def unregister():
    for panel in _appended:
        try:
            panel.remove(_draw)
        except (ValueError, RuntimeError):
            pass  # the engine already unregistered its panel
    _appended.clear()
