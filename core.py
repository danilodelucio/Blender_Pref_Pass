# Pref Pass - the setup itself: the view layer AOV, the shared node group, one
# group node per material and the Rest Position option on mesh objects.
# Author: Danilo de Lucio (danilodelucio.com)
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy

PASS_NAME = "Pref"                 # the AOV, so the pass / EXR layer name
GROUP_NAME = "Pref Pass"           # the shared shader node group
ATTRIBUTE = "rest_position"        # written by Object.add_rest_position_attribute
GROUP_TAG = "pref_pass_group"      # ID property marking our node group (survives a rename)
REST_TAG = "pref_pass_rest"        # object ID property: we turned its Rest Position on

# session_uid of the materials already set up this session, so the depsgraph
# handler skips them with a set lookup instead of walking their nodes again.
_done = set()


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------

def wanted():
    """Whether any view layer of any scene asks for the Pref pass."""
    return any(vl.pref_pass for sc in bpy.data.scenes for vl in sc.view_layers)


def auto_update():
    """The add-on preference: follow new materials/objects with the depsgraph handler."""
    addon = bpy.context.preferences.addons.get(__package__)
    return bool(addon and addon.preferences and addon.preferences.auto_update)


def _editable(idblock):
    return idblock.library is None and getattr(idblock, "override_library", None) is None


# ---------------------------------------------------------------------------
# Node group
# ---------------------------------------------------------------------------

def find_group():
    for group in bpy.data.node_groups:
        if group.get(GROUP_TAG) and group.bl_idname == "ShaderNodeTree":
            return group
    return None


def ensure_group():
    """The shared node group: Attribute (rest_position) -> AOV Output (Pref).
    Rebuilt when someone emptied or broke it."""
    group = find_group()
    if group is None:
        group = bpy.data.node_groups.new(GROUP_NAME, "ShaderNodeTree")
        group[GROUP_TAG] = True
    nodes = group.nodes
    attr = next((n for n in nodes if n.bl_idname == "ShaderNodeAttribute"), None)
    aov = next((n for n in nodes if n.bl_idname == "ShaderNodeOutputAOV"), None)
    if attr is None:
        attr = nodes.new("ShaderNodeAttribute")
        attr.location = (-200.0, 0.0)
    if aov is None:
        aov = nodes.new("ShaderNodeOutputAOV")
        aov.location = (100.0, 0.0)
    if attr.attribute_type != "GEOMETRY":
        attr.attribute_type = "GEOMETRY"
    if attr.attribute_name != ATTRIBUTE:
        attr.attribute_name = ATTRIBUTE
    if aov.aov_name != PASS_NAME:
        aov.aov_name = PASS_NAME
    color = aov.inputs["Color"]
    if not any(link.from_node == attr and link.from_socket.name == "Vector" for link in color.links):
        group.links.new(attr.outputs["Vector"], color)
    return group


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------

def _group_nodes(material, group):
    tree = material.node_tree
    if tree is None:
        return []
    return [n for n in tree.nodes if n.bl_idname == "ShaderNodeGroup" and n.node_tree == group]


def ensure_material(material, group):
    """One Pref Pass group node in the material, next to its output."""
    if material is None or material.node_tree is None or not _editable(material):
        return False
    if getattr(material, "is_grease_pencil", False) or _group_nodes(material, group):
        return False
    tree = material.node_tree
    node = tree.nodes.new("ShaderNodeGroup")
    node.node_tree = group
    node.name = node.label = GROUP_NAME
    output = next((n for n in tree.nodes if n.bl_idname == "ShaderNodeOutputMaterial" and n.is_active_output), None)
    if output is not None:
        node.location = (output.location.x, output.location.y - 160.0)
    return True


def clear_material(material, group):
    for node in _group_nodes(material, group):
        material.node_tree.nodes.remove(node)


# ---------------------------------------------------------------------------
# Objects
# ---------------------------------------------------------------------------

def ensure_object(obj):
    """Rest Position on for a mesh object (remembered, so turning the pass off
    only undoes what the add-on did)."""
    if obj is None or obj.type != "MESH" or not _editable(obj) or obj.add_rest_position_attribute:
        return False
    obj.add_rest_position_attribute = True
    obj[REST_TAG] = True
    return True


def clear_object(obj):
    if obj.get(REST_TAG):
        if _editable(obj):
            obj.add_rest_position_attribute = False
        del obj[REST_TAG]


def object_materials(obj):
    return [slot.material for slot in obj.material_slots if slot.material is not None]


# ---------------------------------------------------------------------------
# View layers
# ---------------------------------------------------------------------------

def ensure_view_layer(view_layer):
    aov = view_layer.aovs.get(PASS_NAME)
    if aov is None:
        aov = view_layer.aovs.add()
        aov.name = PASS_NAME
    if aov.type != "COLOR":
        aov.type = "COLOR"


def clear_view_layer(view_layer):
    aov = view_layer.aovs.get(PASS_NAME)
    if aov is not None:
        view_layer.aovs.remove(aov)
        _refresh_render_layer_nodes()


def _compositor_trees():
    for group in bpy.data.node_groups:          # Blender 5: compositor node groups
        if group.bl_idname == "CompositorNodeTree":
            yield group
    for scene in bpy.data.scenes:               # Blender 4: the scene's own tree
        tree = getattr(scene, "node_tree", None)
        if tree is not None:
            yield tree


def _refresh_render_layer_nodes():
    """Removing an AOV from Python leaves its output on the compositor's Render
    Layers nodes until they update: make them drop it now."""
    for tree in _compositor_trees():
        for node in tree.nodes:
            if node.bl_idname == "CompositorNodeRLayers":
                node.update()


# ---------------------------------------------------------------------------
# Whole file
# ---------------------------------------------------------------------------

def sync():
    """Bring the file in line with the checkboxes. Idempotent: writes only what
    is missing, so it is safe to call from handlers."""
    if not wanted():
        clear_all()
        return
    group = ensure_group()
    _done.clear()
    for material in bpy.data.materials:
        ensure_material(material, group)
        _done.add(material.session_uid)
    for obj in bpy.data.objects:
        ensure_object(obj)
    for scene in bpy.data.scenes:
        for view_layer in scene.view_layers:
            if view_layer.pref_pass:
                ensure_view_layer(view_layer)


def clear_all():
    """Undo the whole setup (no view layer wants the pass any more)."""
    _done.clear()
    group = find_group()
    if group is not None:
        for material in bpy.data.materials:
            if _editable(material):
                clear_material(material, group)
        bpy.data.node_groups.remove(group)
    for obj in bpy.data.objects:
        clear_object(obj)


def _ensure_new_material(material, group):
    if material.session_uid in _done:
        return group
    group = group or ensure_group()
    ensure_material(material, group)
    _done.add(material.session_uid)
    return group


def sync_updates(depsgraph):
    """Cheap pass over what just changed: only materials not seen yet are
    looked at, so playback (objects updating every frame) costs a set lookup
    per material slot."""
    if not (depsgraph.id_type_updated("MATERIAL") or depsgraph.id_type_updated("OBJECT")):
        return
    group = None
    for update in depsgraph.updates:
        idblock = getattr(update.id, "original", update.id)
        if isinstance(idblock, bpy.types.Material):
            group = _ensure_new_material(idblock, group)
        elif isinstance(idblock, bpy.types.Object) and idblock.type == "MESH":
            ensure_object(idblock)
            for material in object_materials(idblock):
                group = _ensure_new_material(material, group)
