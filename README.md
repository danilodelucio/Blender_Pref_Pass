# Pref Pass
### A position pass that sticks to the surface

<!-- Cover image -->

<br>✅ One checkbox in the **View Layer → Passes → Data** panel, right next to Z, Mist and Position;
<br>✅ Sticks to the surface through **animation and deformation** (rigs, shape keys, modifiers);
<br>✅ Sets up **every material** for you, including the ones you add later;
<br>✅ Works with **Cycles** and **EEVEE**;
<br>✅ Renders on the farm **even without the add-on** installed;
<br>✅ Free and open source, for personal **and commercial** work.

<!-- GIF: a P Matte mask sticking to an animated character -->

# 🎯 What is a Pref pass?
**Pref** (position reference) is the position of each point of a model **at rest**: in the object's own space, before any animation or deformation. In comp it works like a 3D coordinate glued to the surface, so a mask made from it (a _P Matte_ / _Position Mask_ in Nuke, for example) **stays on the same spot of the model** while it moves, bends or deforms.

Blender's own **Position** pass is in **world** space: when the object moves, the values under a point change and the mask slides off. Pref doesn't.

| Pass | Space | Follows animation | Follows deformation |
|---|---|---|---|
| Position (Blender) | World | ❌ | ❌ |
| **Pref** | Object, at rest | ✅ | ✅ |

<img width="1172" height="1998" alt="pref_cam01_layerContactSheet_v001" src="https://github.com/user-attachments/assets/a211e837-1b48-4fb0-b891-26487417ab2d" />

# 🎥 How it works
Tick **Pref** in _View Layer → Passes → Data_ and render. That's it!

<img width="454" height="531" alt="image" src="https://github.com/user-attachments/assets/b60993b6-522f-483e-a11a-c9e5c239e821" />

The pass shows up as a **Pref** output on the _Render Layers_ node and as a `Pref` layer in multilayer EXRs, ready to use in your compositor.

Behind the scenes, the checkbox:
- adds a **Pref** AOV to the view layer;
- turns on **Rest Position** (_Object Data → Shape Keys_) on every mesh, which stores each point's position before deformation;
- adds a small **Pref Pass** node group to every material, sending that position to the AOV.

New objects and materials are picked up as you add them. Untick the checkbox and everything it added goes away (Rest Position stays on where you had turned it on yourself).

# 💡 Good to know
- **Objects without a material** have nothing to write the pass, so they render black in Pref: give them a material.
- **Meshes only:** curves, text, hair/particles and other non-mesh objects render black in Pref.
- **Linked materials and objects** (from another `.blend` file) can't be edited, so set them up in their own file.
- The **Pref** AOV also appears in the _Shader AOV_ list: that's how Blender shows add-on passes. Leave it there; unticking **Pref** removes it.
- Like any position pass, edges are anti-aliased: values blend where the object meets the background.

# 🖥️ Render farms & command line
Everything the checkbox sets up is saved in the `.blend` file (the AOV, the node group in each material and Rest Position on each mesh), so **the farm renders the Pref pass even without Pref Pass installed**.

# 🧡 Blender Compatibility
- **Pref Pass** was developed in **Blender 5.3** and works with **Blender 4.2 or newer**.

# 📥 Download & Install
<!-- Install instructions once it's released -->

# 📜 License

**Pref Pass** is free and open source, released under the [GNU GPL v3](LICENSE) (the same license as Blender itself), and you can use it for personal **and commercial** projects, at no cost.

# ☕ Support me!

![Supporters Page](https://danilodelucio.com/wp-content/uploads/2025/12/supporter-badges.jpg)

## Enjoying this tool?
Support me with a coffee on my [Supporters](https://www.danilodelucio.com/supporters) page — get a badge and join the wall of supporters! 😎

You can also ⭐ _star this repository_ ⭐ — it helps a lot with visibility and motivates me to keep developing tools for VFX.

Sharing this project or sending me a positive message would help me in the same way.

# Cheers! 🥂
