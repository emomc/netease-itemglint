# ItemGlint - NetEase Bedrock port

This project ports the visual intent of
[seliaYYDS/ItemGlint](https://github.com/seliaYYDS/ItemGlint) to a NetEase
Minecraft Bedrock add-on.

## Effect

- Registers a NetEase custom post-process pass after client resources load.
- Enables the pass only in first person while the main hand or off hand holds
  an item.
- Uses scene depth plus a localized color-edge fallback to draw an animated
  cyan/pink outline around the first-person held-item area.
- Does not change item data, enchantments, or gameplay behavior.

## Bedrock limitation

The Forge mod captures only the held item into a separate framebuffer. NetEase
Bedrock exposes a post-process API and scene depth, but it does not expose a
held-item-only framebuffer. This port therefore identifies the near
first-person geometry from depth and uses a restrained screen-region fallback
when a device does not write held-item depth. Very near blocks or the player's
arm can occasionally share part of the outline.

## Tuning

The effect parameters are registered in
`behavior_pack_hNGkWGN0/itemGlintScripts/clientSystem.py`. Shader edge sampling
is implemented in `resource_pack_aGo7yTMS/shaders/glsl/itemglint.fragment`, and
the pass material is registered through
`resource_pack_aGo7yTMS/materials/postprocess.material`.

## Source and license

Original project: `seliaYYDS/ItemGlint`, copyright (c) 2026 CeliaClaire,
licensed under the MIT License. See `THIRD_PARTY_NOTICES.md`.
