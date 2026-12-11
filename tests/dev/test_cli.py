import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = ROOT / "samples"


def run(*args):
    return subprocess.run(
        [sys.executable, "-m", "blast_radius", *args],
        capture_output=True, text=True, cwd=ROOT, env={"PYTHONPATH": str(ROOT / "src")},
    )


def test_cli_success_json():
    p = run("--alert", str(SAMPLES / "alert_web01.json"),
            "--topology", str(SAMPLES / "topology.json"), "--format", "json")
    assert p.returncode == 0
    out = json.loads(p.stdout)
    assert out["severity"]["label"] == "high"


def test_cli_success_text():
    p = run("--alert", str(SAMPLES / "alert_web01.json"),
            "--topology", str(SAMPLES / "topology.json"))
    assert p.returncode == 0
    assert "web-01" in p.stdout and "app-01" in p.stdout


def test_cli_invalid_json_exit_2(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    p = run("--alert", str(bad), "--topology", str(SAMPLES / "topology.json"))
    assert p.returncode == 2
    assert "error" in p.stderr and p.stdout == ""


def test_cli_missing_file_exit_2():
    p = run("--alert", "nope.json", "--topology", str(SAMPLES / "topology.json"))
    assert p.returncode == 2
