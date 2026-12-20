# Pref Pass
### A position pass that sticks to the surface

[![Blender 4.2+](https://img.shields.io/badge/Blender-4.2%2B-E87D0D?logo=blender&logoColor=white)](https://www.blender.org/download/)
[![Release](https://img.shields.io/github/v/release/danilodelucio/Blender_Pref_Pass?label=release&color=blue)](https://github.com/danilodelucio/Blender_Pref_Pass/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/danilodelucio/Blender_Pref_Pass/total?color=brightgreen)](https://github.com/danilodelucio/Blender_Pref_Pass/releases)
[![Cycles | EEVEE](https://img.shields.io/badge/Cycles%20%7C%20EEVEE-supported-5A5A5A)](#-blender-compatibility)
[![License: GPL-3.0](https://img.shields.io/github/license/danilodelucio/Blender_Pref_Pass?color=lightgrey)](LICENSE)
[![Stars](https://img.shields.io/github/stars/danilodelucio/Blender_Pref_Pass?color=yellow)](https://github.com/danilodelucio/Blender_Pref_Pass/stargazers)

<img width="1921" height="823" alt="Blender Pref Pass - Cover v1" src="https://github.com/user-attachments/assets/c555723c-cc8a-4adb-a1cc-8078dcd72d27" />

<br>✅ One checkbox in the **View Layer → Passes → Data** panel, right next to Z, Mist and Position;
<br>✅ Sticks to the surface through **animation and deformation** (rigs, shape keys, modifiers);
<br>✅ Sets up **every material** for you, and the ones you add later (automatically, if you want);
<br>✅ Works with **Cycles** and **EEVEE**;
<br>✅ Renders on the farm **even without the add-on** installed;
<br>✅ Free and open source, for personal **and commercial** work.

# 🎯 What is a Pref pass?
**Pref** (position reference) is the position of each point of a model **at rest**: in the object's own space, before any animation or deformation. In comp it works like a 3D coordinate glued to the surface, so a mask made from it (a _P Matte_ / _Position Mask_ in Nuke, for example) **stays on the same spot of the model** while it moves, bends or deforms.

<img width="1172" height="998" alt="pref_cam02_layerContactSheet_v003" src="https://github.com/user-attachments/assets/6d0ec183-8c80-4160-a3ac-0135785cc72b" />

Blender's own **Position** pass is in **world** space: when the object moves, the values under a point change and the mask slides off. Pref doesn't.

| Pass | Space | Follows animation | Follows deformation |
|---|---|---|---|
| Position | World | ❌ | ❌ |
| Pref | Object, at rest | ✅ | ✅ |

<img width="1172" height="1998" alt="pref_cam01_layerContactSheet_v001" src="https://github.com/user-attachments/assets/a211e837-1b48-4fb0-b891-26487417ab2d" />

# 🎥 How it works
Tick **Pref** in _View Layer → Passes → Data_ and render. That's it!

<img width="454" height="531" alt="image" src="https://github.com/user-attachments/assets/b60993b6-522f-483e-a11a-c9e5c239e821" />

Behind the scenes, the checkbox:
- adds a **Pref** AOV to the view layer;
- turns on **Rest Position** (_Object Data → Shape Keys_) on every mesh, which stores each point's position before deformation;
- adds a small **Pref Pass** node group to every material, sending that position to the AOV.

Added objects or materials after ticking it? Untick and tick **Pref** again to set them up too. Prefer it automatic? Turn on **Auto Update** in the add-on's preferences (_Edit → Preferences → Add-ons → Pref Pass_). Command line renders pick them up on their own.

Untick the checkbox and everything it added goes away (Rest Position stays on where you had turned it on yourself).

# 💡 Good to know
- **Objects without a material** have nothing to write the pass, so they render black in Pref: give them a material.
- **Meshes only:** curves, text, hair/particles and other non-mesh objects render black in Pref.
- **Linked materials and objects** (from another `.blend` file) can't be edited, so set them up in their own file.
- The **Pref** AOV also appears in the _Shader AOV_ list: that's how Blender shows add-on passes. Leave it there, or untick **Pref** to remove it.
- Like any position pass, _edges are anti-aliased_: values blend where the object meets the background.

# 🖥️ Render farms & command line
Everything the checkbox sets up is saved in the `.blend` file (the AOV, the node group in each material and Rest Position on each mesh), so **the farm renders the Pref pass even without Pref Pass installed**.

# 🧡 Blender Compatibility
- **Pref Pass** was developed in **Blender 5.3** and works with **Blender 4.2 or newer**.

# 📥 Download & Install
There are two ways to install **Pref Pass**. Pick the one you like best:

<details>
<summary><b>🧩 Blender Extensions (inside Blender)</b></summary>
<br>

<img width="1096" height="360" alt="Screenshot_20261220_190108" src="https://github.com/user-attachments/assets/69d15133-d728-4b7c-90b9-eeb536a89bf4" />

**Pref Pass** is on the official [Blender Extensions](https://extensions.blender.org/add-ons/pref-pass/) platform, so you can install it right inside Blender:

- Go to _Edit → Preferences → Get Extensions_;
- If it's your first time there, click **Allow Online Access**;
- Search for **Pref Pass** and click **Install**.

> _This is the recommended way: Blender will let you know when a new version is out, and you can update it from the same place._

</details>

<details>
<summary><b>📦 Download Zip</b></summary>
<br>

- ⬇️ [**Download Pref Pass**](https://github.com/danilodelucio/Blender_Pref_Pass/releases/download/v0.1.2/Blender_Pref_Pass-0.1.2.zip);
- In Blender, go to _Edit → Preferences → Add-ons_;
- Click the **⌄** menu at the top right and choose **Install from Disk...**;
- Select the `.zip` you downloaded (no need to unzip it).

> _Installed this way, Blender won't update it for you. Come back here for new versions, or switch to **Blender Extensions** to get updates automatically._

</details>

Now go to _View Layer → Passes → Data_ and tick **Pref**.

Enjoy!

# ☢️ How to use in Nuke

You will need a node that can read position data and turn it into a matte. In this example I'm using **P_Matte**, a free gizmo available on [Nukepedia](https://www.nukepedia.com/tools/gizmos/keyer/p_matte/).

<details>
  <summary><b>P_Matte</b></summary>
<br>

<img width="100%" alt="Screencast_20261220_201506" src="https://github.com/user-attachments/assets/97377861-cb45-4f1c-9c8e-1164f2762b60" />

1. Connect your render to the `P_Matte` node.
2. Set **position data** to `Pref`.
3. View the **alpha** channel in the Viewer.
4. Enable the **center** color picker and `Ctrl`-click on the image to sample the point where you want the matte.

</details>

# 📜 License

**Pref Pass** is free and open source, released under the [GNU GPL v3](LICENSE) (the same license as Blender itself), and you can use it for personal **and commercial** projects, at no cost.

# ☕ Support me!

![Supporters Page](https://danilodelucio.com/wp-content/uploads/2025/12/supporter-badges.jpg)

## Enjoying this tool?
Support me with a coffee on my [Supporters](https://www.danilodelucio.com/supporters) page — get a badge and join the wall of supporters! 😎

You can also ⭐ _star this repository_ ⭐ — it helps a lot with visibility and motivates me to keep developing tools for VFX.

Sharing this project or sending me a positive message would help me in the same way.

# Cheers! 🥂
