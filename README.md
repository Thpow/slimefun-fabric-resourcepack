# slimefun-fabric-resourcepack

The **unified resource pack** for the [slimefun-fabric](https://github.com/Thpow/slimefun-fabric)
family, Minecraft 26.3 — one zip regardless of which addons a server runs.

Vanilla clients download it automatically when the server references it in
`server.properties` (`resource-pack` + `resource-pack-sha1`). Without it,
everything still works with vanilla textures as fallback.

## What it carries

- **Machine casing block textures** — polymer-style: machines render in-world
  as custom casings (family accent colors, tier pips, vent slits) using unused
  vanilla noteblock states. No client mods.
- **Per-family GUI window textures** — machine menus render as full control
  surfaces (input wells, progress cavity, output bank, segmented energy strip)
  themed per machine family: furnace ember, industrial teal, crafter blueprint,
  energy amber, magic violet, plus the guide's desktop.
- **Item art** — merged upstream Slimefun pack art for machines/items, mapped
  through custom-model-data.
- **HUD glyphs** — the bolt/gear/etc icons in the actionbar status line.
- **Guide book** — the special guide-book item texture.

## Generation

`tools/generate.py` builds all GUI textures, font definitions and machine
casing variants; `tools/inject.py` merges them into the upstream art pack and
writes the final zip. Both run inside the core repo's build pipeline — this
repo carries the released result plus the tooling for reference.
