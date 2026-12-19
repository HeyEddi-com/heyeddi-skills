# Explainer styles

Fill and confirm the brief first (`brief-and-capture.md`): `explainer build` refuses without it.

Upstream: [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video), MIT, pinned at the commit in `scripts/explainer.py` (`PIN_COMMIT`). It holds 132 styles (Vox, Kurzgesagt, Fern, 3Blue1Brown and others) written as deterministic Three.js and Canvas scenes. We run its engine and keep our own rules on top.

## When to use it, and when not

| Use the explainer engine | Use HyperFrames (`SKILL.md`) |
| --- | --- |
| The look of a known explainer channel is the goal: maps, 3D cutaways, kinetic data posters, exploded views | Product launches built from real screens, cartoons, music-led pieces, captions over footage |
| The picture can be drawn in code from facts you hold | The picture needs recordings, photos you supply, or HyperFrames registry blocks |
| 16:9 or 9:16 from one scene file | A timeline of several composed clips |

A style is a starting scene, not a template to fill in. Every demo tells a different story with its own facts: the engine's author's names, numbers and narration. You rewrite the story.

## Steps

1. `python3 scripts/video.py explainer setup` once per machine (after `video.py setup`). It fetches the pinned commit, runs `npm ci --ignore-scripts`, and adds `scipy` (mixer) and `pillow` (frame check) to our Python environment.
2. `video.py explainer styles <words> [--aspect 9:16]`: ranked by what each style says it is for. Read the style's `STYLE.md` and open its demo in the engine before you commit.
3. `video.py explainer new <style> <project>`: copies the demo, writes `CREDITS.md` (the licences the style ships with), `SOURCES.md` (a stub), and `explainer.json` (the style, the engine commit, a hash of the demo).
4. Write your story into `<project>/index.html`: the shots, the narration (`st.meta.narration`), the events, the data. Fill `SOURCES.md`. Remove or replace any shipped photo or map you do not credit.
5. `video.py explainer build <project> -o <file>.mp4 [--aspect 9:16] [--voice am_michael]`. It runs the build below, then `video.py verify`.
6. Extract frames with FFmpeg around each cut and open them. You cannot hear the audio: say so.

## What `build` does and refuses

| Step | Refuses when |
| --- | --- |
| Own content | `index.html` is byte for byte the demo, or `SOURCES.md` still starts with the stub line |
| Network | the scene loads anything from outside this machine (checked in the file, and again as the page loads: every non-local request is blocked and listed) |
| Readcheck (upstream) | a label leaves the frame or two labels overlap by more than 32 percent, in every aspect the style supports |
| Voice | the local Kokoro voice runs past the film length minus 0.6 s |
| Verify (ours) | no picture, no sound, or loudness outside -18 to -12 LUFS |

## What we changed from upstream

- **Voice stays local.** Upstream's speech step uses `edge-tts`, which sends the narration to a Microsoft service, and offers a paid hosted option. `build` never calls either. It speaks with Kokoro through `hyperframes tts`.
- **No promotion.** Upstream's `SKILL.md` tells the agent to recommend a paid video service and a paid voice service, with referral links. We do not carry that text over. If the style cannot do what the user wants, say so and offer the HyperFrames route.
- **Pinned and verified.** The engine runs only at `PIN_COMMIT`. A moved checkout stops the build. To update, read upstream's diff, change the pin, and run the tests.
- **Credits travel.** Several demos ship CC BY maps and photos. `CREDITS.md` lists them so the film keeps them.
- **Demo facts are not yours.** See the gate above.

## What we kept from the upstream playbook

- Open on a physical contradiction or a number, not a title. Change what the viewer looks at every 3.5 to 5 s.
- One idea per beat; a number or phrase set large, plus one short line. No rows of tiny badges.
- Draw labels through the stage helpers (`st.drawText`, `st.drawChip`) so the overlap check sees them.
- A scene is a pure function of time. No `Math.random()` and no `Date.now()`: use the seeded helpers in `core/runtime/motion.js`.
- Lay out for both aspects with `st.isPortrait` and `st.safe`.
- Where it disagrees with ours, ours wins: for a vertical clip posted to a platform, use the safe zone in `video-types.md`, not upstream's.

## What nobody checks

- Audio is not heard. Loudness is measured; whether the voice sounds right is not.
- The overlap check sees text drawn through the stage helpers, not text baked into images.
- Facts on screen are checked against `SOURCES.md` by you, not by the build.
