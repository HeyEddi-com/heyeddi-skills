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

Fill every line the docs and the ticket can fill. The rest goes to the user in one message, 3 questions at most, each with a recommended answer. Work on the parts that do not depend on the answers meanwhile.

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

## Android emulator or device

`video.py capture android --steps steps.json --out <dir> [--serial S] [--boot] [--allow TEXT]`

- Finds `adb` through `ANDROID_HOME`, `ANDROID_SDK_ROOT`, `~/Android/Sdk` or `PATH`.
- `--boot` starts a `heyeddi-video` emulator (Pixel 6, Android 35, created on first use, never touching other emulators) when no device is attached. It stops it when the capture ends. Without `--boot` and without a device it stops and says so.
- Steps:
  - `{"do":"launch","package":"com.example.app"}`
  - `{"do":"tap","text":"Sign in"}`, or `"id"`, or `"desc"`, or `{"x":540,"y":1200}`. Text, id and description are read from the screen (uiautomator), and the smallest matching element is tapped.
  - `{"do":"type","text":"hello world"}`, `{"do":"swipe","from":[x,y],"to":[x,y]}`, `{"do":"key","name":"BACK"}`, `{"do":"wait","ms":800}`, `{"do":"shot","name":"home"}`
- Android draws its own touch marks (the "show touches" setting, restored afterwards). The recording is at the device's own size.
- The clip start is estimated: `events.json` times can be off by about 0.3 s.
- The same privacy scan runs on every screen read (before each tap by name, after `launch`, `type` and `shot`, and once at the end). A tap by `x` and `y` does not read the screen.
- Checked on an Android 35 emulator with the Settings app: launch, tap by text, back, stills, recording, and a 9:16 demo.
- A real app is installed with `adb install <apk>` first. `flutter run -d <serial>` works on the same emulator.

## Turn a capture into a demo

`video.py appdemo <project> --clip <capture dir> -o demo.mp4 [--frame phone|browser|none] [--aspect 9:16] [--bg "#0f172a"] [--zoom 1.7] [--voice speech.wav] [--start 4.5 --end 20.5]`

- Needs the confirmed brief. The aspect defaults to the first one in the brief. The clip must be within 30% of the brief's `seconds`: trim or recapture, or change the brief and confirm again.
- `--start` and `--end` cut the clip. The length check uses the cut. Reading the screen takes seconds on an emulator, so an Android clip has dead time to cut.
- The camera eases in on every click, typed field and swipe from `events.json`, holds for a moment, and eases out. Close clicks blend into one move.
- The frame is drawn in code (no artwork, no licence): a phone body for portrait clips, a browser window for landscape ones. The default follows the clip shape.
- Add narration with `--voice`: write it, speak it with `video.py say`, and pass the wav. The mix is normalised. Without `--voice` the demo is silent and says so.
- The result goes through `verify` (video and audio streams, loudness).
- Not built: titles and captions on the demo, and background music.

### Not built yet

- **iOS simulator.** Needs macOS.
- **Real-device frames with a camera cut-out or a brand's exact shape.** The frames are generic.
