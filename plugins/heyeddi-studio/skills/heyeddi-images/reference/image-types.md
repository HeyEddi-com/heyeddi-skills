# Image types

| Kind | Good for | Size | Cost |
|------|----------|------|------|
| poster | headline over a soft light field | 1600x900 | named kind |
| card | link preview, social card | 1200x630 | named kind |
| stat | one number, a label, a source line | 1600x900 | named kind |
| quote | pull quote with attribution | 1600x900 | named kind |
| backdrop | wallpaper, hero, slide background | 1920x1080 | named kind |
| chart | bar or line from real numbers | 1600x900 | named kind |
| diagram | boxes and arrows from your nodes, col and row | 1600x900 | named kind |
| shader | generative art on the GPU: aurora, plasma, marble | 1920x1080 | named kind |
| scene3d | glossy lit 3D object with soft shadow | 1600x900 | named kind |
| icon | app icon, transparent PNG | 1024x1024 | named kind |
| custom | one-off HTML/SVG/canvas | any | plan first |

## Fidelity ladder for custom work

1. HTML/CSS/SVG: gradients, shadows, real type, SVG filters. Sharp text and edges.
2. Canvas and WebGL: noise, lighting, procedural texture.
3. Path tracing: slow without a GPU (see the `hyperframes` skill, `path-tracing.md`). Not tested here. The `scene3d` kind is rung 2: raster WebGL with an environment map, key light, rim light and a shadow catcher.

## Measured

- A poster renders in about 2 s on this machine.
- A hand-written 26 KB canvas portrait took about 4 s to render and about 21,000 tokens to write, look at, and fix. It still read as a vector illustration, not a painting.
- Code is strong at: type, layout, data, icons, gradients, grain, repeatable sets. Code is weak at: faces, hands, photographic or painterly detail.
