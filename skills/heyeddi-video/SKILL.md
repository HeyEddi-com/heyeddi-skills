---
name: heyeddi-video
description: "Makes finished videos locally with HyperFrames: cartoons, scripted 2D and 3D character stories with reusable voices, product launches, explainers, data stories, vertical social clips with captions, kinetic type, and 132 explainer-channel styles (Vox, Kurzgesagt, 3Blue1Brown looks) drawn in code. Use when asked to make, animate, or render a video, promo, reel, story, or cartoon. Rides on the official HyperFrames skills for craft, wraps the doorlessai explainer-video engine for channel styles, and adds local-only rendering, truth rules, and a verified finished file. Not for UI motion inside an app (motion-physics) or for posting to social networks."
version: 1.5.0
product-version: 3.40.0
author: HeyEddi-com
---

# HeyEddi video

The finished MP4 on this machine is the output. Posting is not part of this skill.

**On brand:** when the project has `.heyeddi/brand/`, title cards, captions and end frames follow it (palette, type, logo rules). If the heyeddi-brand skill is installed, run its `brand.py gaps` first and `brand.py check` on the HTML composition before the render. Spoken and on-screen words come from a script: if the heyeddi-copy skill is installed it writes the scene list (scene, spoken line, on-screen text, seconds) at about 150 spoken words a minute.

## Before the first video

1. Official craft skills (once per machine). If `hyperframes` is not in the skill list:
   `DISABLE_TELEMETRY=1 npx skills add heygen-com/hyperframes -g -a claude-code cursor -y --skill hyperframes hyperframes-cli hyperframes-registry media-use remotion-to-hyperframes figma slideshow`
2. Local tools (once per machine): `python3 scripts/video.py setup`. It installs the Kokoro voice and headless Chrome under `~/.cache/heyeddi-video` and turns telemetry off. Needs Node 22+, FFmpeg, and `uv`.
3. Load `/hyperframes` and the reference it names for this kind of video. Then read `reference/video-types.md` and `reference/voices.md`; for a character, also `reference/artist.md` and `reference/cartoon.md`; for a scripted story, reusable characters, 3D or downloaded assets, `reference/story.md`.

Paths below that start with `scripts/` are relative to this skill's folder: use the absolute path when your shell is elsewhere. The `CLAUDE.md` that `init` writes says to call `npx hyperframes` directly: use `video.py` instead.

## Explainer styles

For the look of a known explainer channel (maps, 3D cutaways, kinetic data posters), use the pinned doorlessai engine instead of HyperFrames: `python3 scripts/video.py explainer setup | styles <words> | new <style> <project> | build <project> -o <file>.mp4`. Read `reference/explainer.md` first. `build` refuses a demo's facts as shipped, any network load, a voice longer than the film, and a file that fails `verify`. The voice is Kokoro on this machine; upstream's hosted voice and promotion text are not used.

## Blueprint: one sentence in, a complete picture out

The person says what they want in one sentence. You do the rest: before any still, title card, key frame or film is built, write a blueprint (`scripts/blueprint.py`), one JSON file that states subject, setting, composition, light, camera, style, mood, palette, words and, for a film, every shot. Design choices are yours; facts come from the person. Explore small, `lock` the version that works, render the final from the locked file, and change one group of fields at a time (`diff --check`). The look fields are written once and hold for every shot, which is what keeps a film consistent. Read `reference/blueprint.md`.

## Brief first, then capture

No video without a confirmed brief. Before story, assets or build, fill `BRIEF.md` from the user's words, `.heyeddi/` docs or a backlog ticket, suggest the kind of video, get the user's yes, then `python3 scripts/video.py brief confirm <project>`. `render` and `explainer build` refuse without it. A real app appears in a video through `python3 scripts/video.py capture <url> --steps steps.json --out <dir>`: it records the page with a pointer, click ripples and a privacy scan. `capture android` does the same on an emulator or device, and `appdemo` turns either capture into a demo that zooms to each click inside a phone or browser frame. Read `reference/brief-and-capture.md`.

## Drawn art: draft, then ink

A character, prop or scene drawn in code starts as circles, rectangles and flat colour. That is a rough. Before it goes into a film, run the artist pass in `reference/artist.md`: thumbnails, a rough you open, a redraw with real forms, inked line work with a changing weight, colour with shade and light, then `scripts/artist.py lint` and `compare`, then the review and improve loop (`scripts/review.py`, three rounds at most). The same loop covers every still, title card and key frame: `review.py rubric --kind frame`. `scripts/ink.js` is the toolkit (tapered strokes, organic outlines, hatching, colour ramps). Ink the key poses and held frames; tween between them.

## Where this skill overrides theirs

- **Local wins.** Skip their usage note, `usage`, `auth status`, sign-in prompts, and Google Fonts. Vendor every font and library.
- **Synthesised music is fine** when the user supplied no track, though their sound guide advises against synthesised music, tones, and chimes. Say it was synthesised.
- **No Studio preview** unless the user wants to edit there. Render when your check and frame review pass.
- **A single `index.html` is fine**, with one continuous scene or several. The lint warnings about file size and sub-compositions are then expected.

## Local only

Their skills mention hosted features. Here:

- Do not send the usage note (`hyperframes events`), `usage`, `feedback`, `publish`, `cloud`, `lambda`, `cloudrun`, or `auth`. `video.py` refuses them.
- No HeyGen voices, avatars, or music, and no image or video generator, unless the user asked for it and was told it costs money or leaves the machine.
- Run every command through the script so telemetry stays off and heavy jobs queue: `python3 scripts/video.py hf <project> -- lint`.
  Browser and encoding commands run one at a time on the machine. `check`, `snapshot`, and `render` can take many minutes: run them in the background as `timeout 3600 python3 scripts/video.py ...` with output going to a log file. When the job ends, read its exit code and the last lines of the log before you say it worked. Exit 124 means the hour ran out: report it, and do not start the same render again. If the machine refuses another background job, run it in the foreground.

## Pipeline

0. **Brief.** `video.py brief init`, fill, check, show the user, confirm. Then the blueprint: `blueprint.py new <project>/blueprint.json --medium video --ask "..."`, fill, `check`, `lock`. Its `seconds` equals the brief's.
1. **Story.** One viewer, one thing to remember. A build request takes your recommended storyline: write it and the two others to `STORYLINES.md` and keep going. For a film over 15 s, also write the `SPEC.md` and `REVIEW.md` their skill asks for.
2. **Sources.** Real app screens come from `video.py capture`. Every claim on screen traces to the person's words, the repo, or their site. Real screens come from captures or files they gave you. Anything you invent is marked as an illustration on screen.
3. **Assets.** Copy fonts, libraries, and media into the project. Search the registry before hand-building a named effect. Added items often load GSAP from a CDN or fonts from Google: rewrite those to vendored files. Record the licence of anything you did not make.
4. **Build.** `python3 scripts/video.py hf <parent-dir> -- init <name> --non-interactive --skip-skills` creates `<parent-dir>/<name>`. In the new `index.html`, replace the CDN script tag with a vendored file, and ignore the `publish` script in its `package.json`. Times follow the voice: generate speech first, measure each file (they carry silent padding), then lay out scenes.
5. **Look.** `hf <project> -- snapshot --at ...` while you build, and open every frame (they land in `<project>/.hyperframes/artifacts/snapshots/<id>/`). A passing check does not show how it looks.
6. **Render.** `python3 scripts/video.py render <project> -o <file>.mp4`. It runs `check` first, so do not run a separate check just before it. Exit 1 means the file has a listed problem: fix it and render again. Open the `.frames.jpg` it writes, then extract more frames with FFmpeg around each transition.
7. **Report.** The file path, length, render time, what was only looked at, and what nobody checked. You cannot hear audio: say so.

## Notes

- Videos and project folders are build output. Keep them out of git unless asked.
- Say which parts code drew and which came from somewhere else.
