"""Capture an app on an Android emulator or device: a screen recording, stills and a click log.

    video.py capture android --steps steps.json --out <dir> [--serial S] [--boot] [--allow TEXT]

Taps are found by the text, id or description on screen (uiautomator), or given as x and y.
Android draws the touch marks itself (the "show touches" setting, restored afterwards).
`--boot` starts the `heyeddi-video` emulator (created on first use) when no device is attached,
and stops it when the capture ends. Nothing leaves the machine.

Steps: {"do": "launch|tap|type|swipe|key|wait|shot", ...}
  launch {"package": "com.example.app"}      tap {"text"|"id"|"desc": "..."} or {"x":1,"y":2}
  type {"text": "..."}   swipe {"from": [x,y], "to": [x,y]}   key {"name": "BACK|HOME|ENTER"}
Writes <out>/capture.mp4, <out>/events.json (same shape as the web capture) and <out>/<name>.png.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import capture as web

AVD = "heyeddi-video"
IMAGE = "system-images;android-35;google_apis;x86_64"
START_LAG = 0.35  # seconds between starting screenrecord and its first frame (measured by eye, +-0.3 s)
RECORD_LIMIT = 170  # screenrecord stops itself at 180 s
KEYS = {"BACK": "KEYCODE_BACK", "HOME": "KEYCODE_HOME", "ENTER": "KEYCODE_ENTER"}
ACTIONS = {
    "launch": ("package",),
    "tap": (),
    "type": ("text",),
    "swipe": ("from", "to"),
    "key": ("name",),
    "wait": ("ms",),
    "shot": ("name",),
}
BOUNDS = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")
PACKAGE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)+$")


class AndroidError(Exception):
    pass


def sdk_roots(environ=os.environ, home: Path | None = None) -> list[Path]:
    home = home or Path.home()
    named = [environ.get(name) for name in ("ANDROID_HOME", "ANDROID_SDK_ROOT")]
    return [Path(p) for p in named if p] + [home / "Android" / "Sdk", home / "Library" / "Android" / "sdk"]


def find_tool(name: str, relative: str, roots: list[Path]) -> str | None:
    for root in roots:
        candidate = root / relative
        if candidate.exists():
            return str(candidate)
    return shutil.which(name)


def validate_steps(steps) -> list[str]:
    if not isinstance(steps, list) or not steps:
        return ["steps must be a non-empty JSON list"]
    found, names = [], set()
    for number, step in enumerate(steps, 1):
        action = step.get("do") if isinstance(step, dict) else None
        if action not in ACTIONS:
            found.append(f"step {number}: `do` must be one of {', '.join(ACTIONS)}")
            continue
        missing = [key for key in ACTIONS[action] if key not in step]
        if missing:
            found.append(f"step {number} ({action}): missing {', '.join(missing)}")
        if action == "tap":
            by_x = "x" in step and "y" in step
            if not by_x and not any(key in step for key in ("text", "id", "desc")):
                found.append(f"step {number} (tap): give text, id, desc, or x and y")
        if action == "launch" and "package" in step and not PACKAGE.match(str(step["package"])):
            found.append(f"step {number} (launch): `{step['package']}` is not a package name like com.example.app")
        if action == "key" and "name" in step and step["name"] not in KEYS:
            found.append(f"step {number} (key): name must be one of {', '.join(KEYS)}")
        if action == "shot" and "name" in step:
            if not web.NAME.fullmatch(str(step["name"])):
                found.append(f"step {number}: shot name `{step['name']}` may only use letters, digits, . _ -")
            elif step["name"] in names:
                found.append(f"step {number}: shot name `{step['name']}` is used twice")
            names.add(step["name"])
    return found


def screen_nodes(xml_text: str) -> list[dict]:
    """Every element of a uiautomator dump with its text, id, description and centre."""
    nodes = []
    if not xml_text.strip():
        # uiautomator writes nothing while the app animates. Raise, so the caller retries, rather than
        # report an empty screen that would pass the privacy scan.
        raise ET.ParseError("empty screen dump")
    for element in ET.fromstring(xml_text).iter("node"):
        found = BOUNDS.fullmatch(element.get("bounds", ""))
        if not found:
            continue
        left, top, right, bottom = map(int, found.groups())
        nodes.append(
            {
                "text": element.get("text", ""),
                "id": element.get("resource-id", ""),
                "desc": element.get("content-desc", ""),
                "x": (left + right) // 2,
                "y": (top + bottom) // 2,
                "area": max(right - left, 0) * max(bottom - top, 0),
            }
        )
    return nodes


def find_node(nodes: list[dict], step: dict) -> dict:
    """The smallest on-screen element whose text, id or description equals the step's value."""
    for key in ("text", "id", "desc"):
        if key in step:
            hits = [n for n in nodes if n[key] == step[key] and n["area"] > 0]
            if hits:
                return min(hits, key=lambda n: n["area"])
            near = sorted({n[key] for n in nodes if n[key] and step[key].lower() in n[key].lower()})[:5]
            shown = [n[key] for n in nodes if n[key]][:8]
            hint = f"; close matches: {', '.join(near)}" if near else f"; on screen: {', '.join(shown) or 'no text'}"
            raise AndroidError(f"nothing on screen has {key} `{step[key]}`{hint}")
    raise AndroidError("tap needs text, id, desc, or x and y")


def screen_text(nodes: list[dict]) -> str:
    return "\n".join(part for n in nodes for part in (n["text"], n["desc"]) if part)


def escape_input_text(text: str) -> str:
    """`adb shell input text` splits on spaces and runs through a shell."""
    return re.sub(r"([^A-Za-z0-9@._+=:,/-])", lambda m: "%s" if m.group(1) == " " else "\\" + m.group(1), text)


class Device:
    def __init__(self, adb: str, serial: str | None):
        self.adb, self.serial = adb, serial

    def base(self) -> list[str]:
        return [self.adb, *(["-s", self.serial] if self.serial else [])]

    def run(self, *args: str, timeout: int = 60, binary: bool = False) -> bytes | str:
        done = subprocess.run([*self.base(), *args], capture_output=True, timeout=timeout)
        if done.returncode:
            raise AndroidError(f"adb {' '.join(args)}: {done.stderr.decode(errors='replace').strip()}")
        return done.stdout if binary else done.stdout.decode(errors="replace")

    def shell(self, *args: str) -> str:
        return self.run("shell", *args)

    def nodes(self, tries: int = 5) -> list[dict]:
        """Read the screen. uiautomator refuses while the app is still animating, so try again."""
        last = ""
        for _ in range(tries):
            last = self.shell("uiautomator", "dump", "/sdcard/hv-ui.xml").strip()
            text = self.run("exec-out", "cat", "/sdcard/hv-ui.xml")
            try:
                return screen_nodes(text)
            except ET.ParseError:
                time.sleep(1.5)
        raise AndroidError(f"could not read the screen after {tries} tries: {last[:200] or 'empty dump'}")

    def wait_for_storage(self, seconds: int = 90) -> None:
        """A fresh emulator reports boot finished before /sdcard is mounted."""
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            try:
                if "ok" in self.shell("test", "-d", "/sdcard/Download", "&&", "echo", "ok"):
                    self.shell("touch", "/sdcard/hv-probe")
                    self.shell("rm", "-f", "/sdcard/hv-probe")
                    return
            except AndroidError:
                pass
            time.sleep(2)
        raise AndroidError("the device storage (/sdcard) did not become ready")

    def tap(self, x: int, y: int) -> None:
        self.shell("input", "tap", str(x), str(y))


def devices(adb: str) -> list[str]:
    out = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=30).stdout
    return [line.split("\t")[0] for line in out.splitlines()[1:] if line.endswith("\tdevice")]


def ensure_avd(roots: list[Path], emulator: str) -> None:
    listed = subprocess.run([emulator, "-list-avds"], capture_output=True, text=True, timeout=60).stdout.split()
    if AVD in listed:
        return
    manager = find_tool("avdmanager", "cmdline-tools/latest/bin/avdmanager", roots)
    if not manager:
        raise AndroidError("avdmanager not found: install the Android command-line tools")
    made = subprocess.run(
        [manager, "create", "avd", "-n", AVD, "-k", IMAGE, "-d", "pixel_6"], input="no\n", capture_output=True, text=True, timeout=300
    )
    if made.returncode:
        raise AndroidError(f"could not create the {AVD} emulator ({IMAGE} installed?): {made.stderr.strip()[:300]}")


def boot(adb: str, emulator: str, roots: list[Path], wait: int = 300) -> tuple[subprocess.Popen, str]:
    ensure_avd(roots, emulator)
    before = set(devices(adb))
    process = subprocess.Popen(
        [emulator, "-avd", AVD, "-no-window", "-no-audio", "-no-snapshot", "-no-boot-anim", "-gpu", "swiftshader_indirect", "-memory", "2048"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise AndroidError("the emulator exited while starting")
        new = [d for d in devices(adb) if d not in before]
        if new:
            probe = subprocess.run([adb, "-s", new[0], "shell", "getprop", "sys.boot_completed"], capture_output=True, text=True)
            if probe.stdout.strip() == "1":
                return process, new[0]
        time.sleep(3)
    process.terminate()
    raise AndroidError(f"the emulator did not finish starting in {wait} s")


def scan(nodes: list[dict], number: int, action: str, allow: list[str]) -> list[str]:
    return [f"step {number} ({action}): {line}" for line in web.scan_sensitive(screen_text(nodes), allow)]


def run_steps(device: Device, steps: list[dict], out: Path, allow: list[str]) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    events, findings = [], []
    device.wait_for_storage()
    previous = device.shell("settings", "get", "system", "show_touches").strip()
    device.shell("settings", "put", "system", "show_touches", "1")
    device.shell("rm", "-f", "/sdcard/hv.mp4")
    recorder = subprocess.Popen(
        [*device.base(), "shell", "screenrecord", "--time-limit", str(RECORD_LIMIT), "--bit-rate", "8000000", "/sdcard/hv.mp4"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    begin = time.monotonic() - START_LAG
    clock = lambda: round(time.monotonic() - begin, 2)  # noqa: E731
    try:
        for number, step in enumerate(steps, 1):
            action = step["do"]
            if action == "launch":
                device.shell("monkey", "-p", step["package"], "-c", "android.intent.category.LAUNCHER", "1")
                time.sleep(float(step.get("settle", 2.5)))
            elif action == "tap":
                if "x" in step and "y" in step:
                    x, y, label = int(step["x"]), int(step["y"]), "point"
                else:
                    nodes = device.nodes()
                    findings += scan(nodes, number, action, allow)
                    node = find_node(nodes, step)
                    x, y, label = node["x"], node["y"], step.get("text") or step.get("id") or step.get("desc")
                events.append({"t": clock(), "do": "click", "selector": label, "x": x, "y": y})
                device.tap(x, y)
                time.sleep(float(step.get("after", 0.8)))
            elif action == "type":
                events.append({"t": clock(), "do": "type", "selector": "focused", "x": None, "y": None})
                device.shell("input", "text", escape_input_text(str(step["text"])))
                time.sleep(0.5)
            elif action == "swipe":
                (x1, y1), (x2, y2) = step["from"], step["to"]
                events.append({"t": clock(), "do": "swipe", "x": x1, "y": y1})
                device.shell("input", "swipe", str(x1), str(y1), str(x2), str(y2), str(step.get("ms", 400)))
                time.sleep(0.8)
            elif action == "key":
                device.shell("input", "keyevent", KEYS[step["name"]])
                time.sleep(0.8)
            elif action == "wait":
                time.sleep(int(step["ms"]) / 1000)
            elif action == "shot":
                (out / f"{step['name']}.png").write_bytes(device.run("exec-out", "screencap", "-p", binary=True))
                events.append({"t": clock(), "do": "shot", "name": step["name"]})
            if action in ("launch", "type", "shot"):
                findings += scan(device.nodes(), number, action, allow)
        findings += scan(device.nodes(), len(steps), "end", allow)
        seconds = clock()
    finally:
        subprocess.run([*device.base(), "shell", "pkill", "-2", "screenrecord"], capture_output=True)
        try:
            recorder.wait(timeout=30)
        except subprocess.TimeoutExpired:
            recorder.kill()
        device.shell("settings", "put", "system", "show_touches", previous if previous in ("0", "1") else "0")
    time.sleep(1)
    clip = out / "capture.mp4"
    device.run("pull", "/sdcard/hv.mp4", str(clip))
    (out / "events.json").write_text(json.dumps(events, indent=2) + "\n", encoding="utf-8")
    return {"clip": str(clip), "events": len(events), "seconds": seconds, "sensitive": sorted(set(findings))}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="video.py capture android", description=__doc__.splitlines()[0])
    parser.add_argument("--steps", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--serial")
    parser.add_argument("--boot", action="store_true", help=f"start the {AVD} emulator when no device is attached")
    parser.add_argument("--allow", action="append", default=[])
    args = parser.parse_args(argv)
    try:
        steps = json.loads(args.steps.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"cannot read steps: {error}", file=sys.stderr)
        return 2
    bad = validate_steps(steps)
    if bad:
        print("\n".join(bad), file=sys.stderr)
        return 2
    roots = sdk_roots()
    adb = find_tool("adb", "platform-tools/adb", roots)
    if not adb:
        print("adb not found: install the Android SDK platform-tools, or set ANDROID_HOME", file=sys.stderr)
        return 2
    emulator_process = None
    try:
        serial = args.serial
        if not serial:
            attached = devices(adb)
            if attached:
                serial = attached[0]
            elif args.boot:
                emulator = find_tool("emulator", "emulator/emulator", roots)
                if not emulator:
                    raise AndroidError("emulator not found: install the Android SDK emulator package")
                emulator_process, serial = boot(adb, emulator, roots)
            else:
                raise AndroidError(f"no device attached: start one, or add --boot to start the {AVD} emulator")
        result = run_steps(Device(adb, serial), steps, args.out.resolve(), args.allow)
    except (AndroidError, subprocess.TimeoutExpired) as error:
        print(error, file=sys.stderr)
        return 1
    finally:
        if emulator_process:
            subprocess.run([adb, "-s", serial, "emu", "kill"], capture_output=True, timeout=30)
            try:
                emulator_process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                emulator_process.terminate()
    print(json.dumps(result, indent=2))
    if result["sensitive"]:
        print("the capture shows data that should not be public; use test data or pass --allow for a safe string", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
