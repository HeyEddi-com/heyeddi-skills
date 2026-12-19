# Brief and capture

No video is built until the brief is written down and the user has confirmed it. Real app screens come from `video.py capture`, not from hand-drawn imitations.

## The brief

`BRIEF.md` in the project holds nine lines, one `key: value` each. `video.py render` and `video.py explainer build` refuse without it.

| Key | What goes there |
| --- | --- |
| `purpose` | What the video is for: launch, social post, sales demo, tutorial, release notes |
| `audience` | Who watches, and what they already know |
| `where` | The platform or the room |
| `aspect` | `16:9`, `9:16`, `1:1`, one or several |
| `seconds` | Length, 5 to 180 |
| `message` | The one thing the viewer remembers |
| `material` | App URL, repo, brand files, data, or `none` |
| `kind` | `app-demo`, `launch`, `explainer`, `channel-explainer`, `data-story`, `vertical-clip`, `cartoon`, `kinetic-type` |
| `brief_source` | `user`, a file path, or an https link to the ticket or doc it came from |

Where the facts come from, in order: the user's words in this chat, `.heyeddi/` (`product.md`, `design.md`), the repo, a backlog ticket. Collect what exists first.

1. `video.py brief init <project> [--from <ticket-or-doc>]` writes the stub. Lines in the source file that start with a brief key (`purpose: ...`) fill the stub.
2. Fill the rest. Suggest 2 or 3 kinds from `video-types.md` and put your recommendation in `kind`.
3. `video.py brief check <project>` lists every line that is empty, still `TODO`, or not a real value (an unknown aspect, a length outside the range, a source file that does not exist).
4. Show `BRIEF.md` to the user. Only after a yes: `video.py brief confirm <project>`. It saves the hash of the confirmed text in `brief.json`.
5. Editing `BRIEF.md` afterwards breaks the hash. Show it again and confirm again.

Fill every line the docs and the ticket can fill. The rest follows the need test in `@heyeddi-communication`: one message, 3 questions at most, each with a recommended answer. Work on the parts that do not depend on the answers meanwhile.

## Capture

`video.py capture <url> --steps steps.json --out <dir> [--viewport desktop|phone] [--allow TEXT]`

- Any page a browser opens works: a local web app, a Flutter web build (`flutter run -d web-server --web-port 8080`), a deployed test site.
- `desktop` is 1920x1080. `phone` is 390x844 with touch, stills at 3x.
- Steps are a JSON list. Step 1 is `goto`. The others:
  - `{"do":"click","selector":"#add"}`
  - `{"do":"type","selector":"#t","text":"..."}`
  - `{"do":"wait","ms":800}`
  - `{"do":"scroll","y":600}`
  - `{"do":"shot","name":"done"}`
- The page shows a pointer that glides to each target, and a ripple on every click, so the clip is ready to use.
- Output: `capture.webm`, `events.json` (every click and type with time and position, for zooms and cuts), and one PNG per `shot`.
- The clip is filmed at the viewport size (390x844 on a phone). Use the stills where sharpness matters, or zoom into the clip.

### Privacy

After every step the capture reads the visible text and input values. It stops with exit 1 and lists any email address, token, AWS key, secret key or long hex string. Use a test account and test data. `--allow` passes a string that is safe to show, such as the test email. Password fields are not read.

### Not built yet

- **Android emulator.** Not installed on this machine (`adb` and `emulator` were not found). When one exists, the same steps would run through `adb`.
- **iOS simulator.** Needs macOS.
- **Device frames** around the clip.
