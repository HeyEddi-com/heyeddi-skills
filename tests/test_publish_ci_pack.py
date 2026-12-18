"""publish-ci-pack-repo materializes a skills.sh-ready tree."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "publish-ci-pack-repo.sh"


def test_publish_ci_pack_materialize(tmp_path: Path) -> None:
    out = tmp_path / "ci-pack"
    subprocess.run([str(SCRIPT), "--out", str(out)], check=True, cwd=ROOT)
    pack = json.loads((ROOT / "packs" / "heyeddi-ci-skills.json").read_text(encoding="utf-8"))
    for name in pack["skills"]:
        assert (out / "skills" / name / "SKILL.md").is_file(), name
    assert (out / "LICENSE").is_file()
    assert (out / "README.md").is_file()
    # The release sync runs rsync --delete, so the mirror keeps only what this
    # script writes. The Reviewer policy must be part of it.
    assert (out / "eddi-ci.yaml").read_text(encoding="utf-8") == (
        ROOT / "eddi-ci.yaml"
    ).read_text(encoding="utf-8")
    assert (out / "skills.sh.json").is_file()
    reg = json.loads((out / "skills-registry.json").read_text(encoding="utf-8"))
    assert reg["version"] == pack["version"]
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert "HeyEddi-com/heyeddi-ci-skills" in readme
    for name in pack["skills"]:
        assert f"@{name}`" in readme, name
    assert "PLACEHOLDER" not in readme and "fail-closed" not in readme
