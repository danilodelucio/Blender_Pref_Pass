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
    # Only with "Auto Update" on in the add-on preferences (off by default):
    # sets up materials and objects created after the checkbox was turned on.
    # Otherwise the Update button next to the checkbox does it on demand.
    if not core.auto_update():
        return
    if core.wanted():
        _guarded(core.sync_updates, depsgraph)


class PREF_PASS_OT_update(bpy.types.Operator):
    """Set up the materials and objects added since the Pref pass was turned on"""
    bl_idname = "pref_pass.update"
    bl_label = "Update Pref Pass"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, _context):
        return core.wanted()

    def execute(self, _context):
        _guarded(core.sync)
        return {"FINISHED"}


class PREF_PASS_AP_preferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    auto_update: bpy.props.BoolProperty(
        name="Auto Update",
        description=(
            "Set up new materials and objects as soon as they are added (uses a depsgraph handler). "
            "Off: use the Update button next to the Pref checkbox"
        ),
        default=False,
    )

    def draw(self, _context):
        self.layout.prop(self, "auto_update")


@persistent
def _on_render_init(_scene):
    # Command line / farm renders run on the main thread: a last check before
    # rendering (new materials picked up even without Auto Update).
    if bpy.app.background:
        _guarded(core.sync)


_CLASSES = (PREF_PASS_OT_update, PREF_PASS_AP_preferences)

_HANDLERS = (
    (bpy.app.handlers.depsgraph_update_post, _on_depsgraph),
    (bpy.app.handlers.render_init, _on_render_init),
)


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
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
    for handlers, func in _HANDLERS:
        if func not in handlers:
            handlers.append(func)


def unregister():
    for handlers, func in _HANDLERS:
        if func in handlers:
            handlers.remove(func)
    ui.unregister()
    del bpy.types.ViewLayer.pref_pass
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
