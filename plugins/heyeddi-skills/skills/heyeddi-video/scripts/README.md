# Skill scripts

`video.py` runs from any directory.

- `setup`: local voice, headless Chrome, telemetry off.
- `hf <project> -- <hyperframes args>`: one local CLI command, queued behind other heavy jobs.
- `setup --captions` once, then `words <file>.wav`: word timings as JSON, computed locally.
- `setup --voice qwen` or `--voice pocket` once, then `say <engine> <jobs.json>`: see `../reference/voices.md`.
- `render <project> -o <file>.mp4`: check, render, normalise loudness, verify.
- `brief init | check | confirm`: the video brief; render and explainer build refuse without a confirmed one; see `../reference/brief-and-capture.md`.
- `capture <url> --steps <file> --out <dir>`: records a running web app with a pointer and click ripples, and stops on emails or tokens on screen.
- `capture android --steps <file> --out <dir> [--boot]`: the same for an Android emulator or device (adb, uiautomator).
- `appdemo <project> --clip <dir> -o <file>.mp4`: zoom to each click, in a phone or browser frame drawn in code.
- `explainer setup | styles | new | build`: the pinned explainer-video engine with a local voice; see `../reference/explainer.md`.
- `artist.py init <project>`: `art/BRIEF.md`, `art/rough`, `art/ink` and a copy of `ink.js`. `artist.py lint <svg|html> --stage rough|ink [--check]` counts marks and says whether it still reads as a draft. `artist.py compare <rough> <ink> [--check]` checks the ink was redrawn. See `../reference/artist.md`.
- `review.py rubric --kind <k>` and `review.py round <png> --kind <k> --finding "major: ..." --check`: the review and improve loop for every image, design and key frame, three rounds at most, tied to a hash of the render. `artist.py review <folder>` is the drawn-art entry to the same loop.
- `blueprint.py new | fields | check | lock | diff | prompt | spec`: the written picture before the picture. One JSON file states subject, light, camera, style, palette, words and shots; `lock` freezes it with its seed; `diff --check` allows one group of changes at a time; `spec` feeds `images.py make --spec`; `prompt` is for a model the person chose. See `../reference/blueprint.md`.
- `ink.js`: tapered strokes, organic outlines, hatching, colour ramps and filters for the inking pass; runs in the page or in Node.
- `verify <file>.mp4`: streams, loudness, and a frame sheet.

`HEYEDDI_VIDEO_HOME` moves the tool cache (default `~/.cache/heyeddi-video`).
