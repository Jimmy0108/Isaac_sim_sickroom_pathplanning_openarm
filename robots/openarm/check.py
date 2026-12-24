"""Verify D4.1 sources and optionally the two LFS packages without starting Isaac Sim."""
import csv
import hashlib
import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parent
model = root / "JimmyBot_D41"
for file in model.rglob("*.py"):
    compile(file.read_bytes(), str(file), "exec")
for file in model.rglob("*.json"):
    json.loads(file.read_bytes())
for file in model.rglob("*.urdf"):
    ElementTree.parse(file)
for name in ("OpenArm_Brake.usda", "OpenArm_Ward.usda", "Open_JimmyBot_D41.py",
             "navigation/ward_vehicle_profile.json", "LICENSE.txt"):
    if not (model / name).is_file():
        raise FileNotFoundError(name)
with (model / "CPU_tests.csv").open(encoding="utf-8-sig", newline="") as f:
    trials = list(csv.DictReader(f))
if len(trials) != 11 or any(r["backend"] != "ovphysx CPU" or r["status"] != "COMPLETE" for r in trials):
    raise ValueError("Unexpected D4.1 CPU test records")
print("PASS source syntax and 11 existing CPU records")
if "--full" in sys.argv:
    for line in (root / "SHA256SUMS.txt").read_text().splitlines():
        digest, name = line.split("  ", 1)
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Check Git LFS and file contents: {name}")
    for name, folder in [("JimmyBot_D41.zip", root), ("JimmyBot_D41_T35.zip", model)]:
        with zipfile.ZipFile(root / name) as archive:
            for member in archive.namelist():
                path = (folder / member).resolve()
                if not path.is_relative_to(model) or path.suffix in {".key", ".pem"}:
                    raise ValueError(member)
                if not member.endswith("/") and archive.read(member) != path.read_bytes():
                    raise ValueError(f"Source/package mismatch: {member}")
        print("PASS package", name)
