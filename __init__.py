# Pref Pass
# A "Pref" checkbox in the view layer's Data passes: the rest position (object
# space, before deformation) as an AOV, set up in every material at once.
# Author: Danilo de Lucio (danilodelucio.com)
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy
from bpy.app.handlers import persistent

from . import core, ui

_busy = False


def _guarded(func, *args):
    """Run a setup step without re-entering it from the updates it causes."""
    global _busy
    if _busy:
        return
    _busy = True
    try:
        func(*args)
    finally:
        _busy = False


def _on_toggle(view_layer, _context):
    if not view_layer.pref_pass:
        core.clear_view_layer(view_layer)
    _guarded(core.sync)


@persistent
def _on_depsgraph(_scene, depsgraph):
    # Not frame_change: this is here to set up materials and objects created
    # after the checkbox was turned on (new material, appended asset...), which
    # a frame change never reports. It only looks at the IDs in this update.
    if core.wanted():
        _guarded(core.sync_updates, depsgraph)


@persistent
def _on_render_init(_scene):
    # Command line / farm renders run on the main thread: a last check before
    # rendering. Inside Blender the depsgraph handler already kept things in line.
    if bpy.app.background:
        _guarded(core.sync)


_HANDLERS = (
    (bpy.app.handlers.depsgraph_update_post, _on_depsgraph),
    (bpy.app.handlers.render_init, _on_render_init),
)


def register():
    bpy.types.ViewLayer.pref_pass = bpy.props.BoolProperty(
        name="Pref",
        description=(
            "Rest position pass: each point's position in object space before any deformation, so it sticks "
            "to the surface for masks in comp. Adds the Pref AOV, its node group to every material and Rest "
            "Position to every mesh"
        ),
        default=False,
        options=set(),
        update=_on_toggle,
    )
    ui.register()
    # One more try once startup has finished, in case a render engine add-on
    # registers its Data passes panel after this one (runs once).
    bpy.app.timers.register(ui.register, first_interval=0.5)
    for handlers, func in _HANDLERS:
        if func not in handlers:
            handlers.append(func)


def unregister():
    if bpy.app.timers.is_registered(ui.register):
        bpy.app.timers.unregister(ui.register)
    for handlers, func in _HANDLERS:
        if func in handlers:
            handlers.remove(func)
    ui.unregister()
    del bpy.types.ViewLayer.pref_pass
