# Pref Pass - development notes

## Files
| File | What |
|---|---|
| `__init__.py` | `ViewLayer.pref_pass` (the checkbox), add-on preferences (`auto_update`), app handlers |
| `core.py` | the setup: Pref AOV per view layer, shared "Pref Pass" node group, one group node per material, Rest Position on meshes; `sync()` / `clear_all()` / `sync_updates()` |
| `ui.py` | draws the checkbox at the end of `CYCLES_RENDER_PT_passes_data` and `VIEWLAYER_PT_eevee_layer_passes_data` (panel `append` in `register()`; no timers: review asked not to re-register after register()) |
| `build.sh` | validate + build with `blender --command extension build` (`dist/Blender_Pref_Pass-<version>.zip`) + install into the real Blender (flatpak); `--zip` = build only |
| `tests/run.sh`, `tests/check.py` (local only, git-ignored) | build, install into a throwaway profile (`~/dl-pipeline/local/pref-test`, isolated with `BLENDER_USER_RESOURCES`), headless checks with real Cycles / EEVEE renders read back with OpenImageIO, then a render of the saved file in a second profile **without** the add-on |

## How it works
- The pass is a Shader AOV (`Pref`, Color). The shared node group (tagged with the ID property `pref_pass_group`,
  so a rename doesn't lose it) holds Attribute (Geometry, `rest_position`) -> AOV Output (`Pref`). AOV Output
  nodes work inside node groups (Cycles and EEVEE).
- `rest_position` comes from `Object.add_rest_position_attribute` (Blender 3.5+): object-space positions before
  shape keys and modifiers. Objects the add-on turned it on for carry `pref_pass_rest`, so turning the pass off
  only reverts those.
- `core.sync()` is idempotent. Called when a checkbox changes and at `render_init` only in
  background mode (main thread; F12 inside Blender runs `render_init` off the main thread, so there new data
  comes from ticking the checkbox again or Auto Update).
- No `load_post` handler (extensions.blender.org review: walking every material/object at load slows heavy
  scenes). The setup is saved in the .blend, so a file needs nothing at load.
- New materials/objects added after the checkbox went on: tick the checkbox again (runs `core.sync()`; no
  extra button, so the row stays like a native pass). The `depsgraph_update_post` handler is opt-in (add-on preference **Auto Update**, off by
  default; 2nd extensions.blender.org review: depsgraph handlers are fragile and clash with other add-ons that
  upgrade node trees) and returns at once when it's off. When on, it returns unless materials or objects were
  updated, then only looks at the updated IDs. Materials already set up are remembered by `session_uid`
  (`core._done`), so playback costs a set lookup per material slot. A re-entry guard stops it from reacting to its own writes.
- Removing the AOV from Python leaves its output socket on the compositor's Render Layers nodes until they
  update, so `clear_view_layer()` calls `update()` on them (Blender 5 node groups and Blender 4 `scene.node_tree`).
- Turning one view layer off removes only its AOV; the node group, the group nodes and Rest Position go when no
  view layer of any scene wants the pass.
- Blender 5 multilayer EXRs are multi-part: each pass is its own part (`ViewLayer.Pref`), so readers have to
  walk the subimages (tests/check.py `part()`).

## Publishing
Same steps as B-PASS / Active Camera Settings: bump `version`, `bash tests/run.sh` (all PASS),
`bash build.sh --zip`, public repo, GitHub release with the zip, README download link; extensions.blender.org
by hand (or the blender-extensions repository).
