#!/usr/bin/env python3
"""Validate released Slimefun Fabric resource pack zips and generator scripts."""
from __future__ import annotations

import hashlib
import json
import py_compile
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_ZIPS = ("Slimefun-ResourcePack.zip", "Slimefun-Unified-Pack.zip")
TOOL_SCRIPTS = ("tools/generate.py", "tools/inject.py")


def sha1_file(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _is_valid_pack_format(value: object) -> bool:
    if isinstance(value, int) and not isinstance(value, bool):
        return value > 0
    if isinstance(value, list) and len(value) in (1, 2):
        return all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in value)
    return False


def validate_zip(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"{path.name}: missing file"]

    try:
        zf_ctx = zipfile.ZipFile(path, "r")
    except (zipfile.BadZipFile, zipfile.LargeZipFile, OSError) as exc:
        return [f"{path.name}: cannot open zip archive: {exc}"]

    with zf_ctx as zf:
        try:
            bad_member = zf.testzip()
        except (zipfile.BadZipFile, RuntimeError, OSError) as exc:
            errors.append(f"{path.name}: archive integrity check failed: {exc}")
            bad_member = None
        if bad_member is not None:
            errors.append(f"{path.name}: CRC failure on {bad_member}")

        names = set(zf.namelist())
        if "pack.mcmeta" not in names:
            errors.append(f"{path.name}: missing pack.mcmeta")
        else:
            try:
                mcmeta = json.loads(zf.read("pack.mcmeta"))
            except (json.JSONDecodeError, UnicodeDecodeError, zipfile.BadZipFile, RuntimeError, OSError) as exc:
                errors.append(f"{path.name}: invalid or unreadable pack.mcmeta: {exc}")
            else:
                if not isinstance(mcmeta, dict):
                    errors.append(f"{path.name}: pack.mcmeta root must be a JSON object")
                else:
                    pack = mcmeta.get("pack")
                    if not isinstance(pack, dict):
                        errors.append(f"{path.name}: pack.mcmeta missing 'pack' object")
                    else:
                        min_fmt = pack.get("min_format")
                        max_fmt = pack.get("max_format")
                        if not _is_valid_pack_format(min_fmt) or not _is_valid_pack_format(max_fmt):
                            errors.append(
                                f"{path.name}: pack.mcmeta requires valid non-null min_format and max_format"
                            )
                    if "overlays" in mcmeta:
                        errors.append(f"{path.name}: pack.mcmeta contains deprecated overlays section")

        if "assets/minecraft/items/note_block.json" not in names:
            errors.append(f"{path.name}: missing assets/minecraft/items/note_block.json")
        if not any(n.startswith("assets/slimefun/") for n in names):
            errors.append(f"{path.name}: missing assets/slimefun/ namespace assets")

        bad_json = 0
        for name in names:
            if name != "pack.mcmeta" and (name.endswith(".json") or name.endswith(".mcmeta")):
                try:
                    json.loads(zf.read(name))
                except (json.JSONDecodeError, UnicodeDecodeError, zipfile.BadZipFile, RuntimeError, OSError) as exc:
                    bad_json += 1
                    if bad_json <= 5:
                        errors.append(f"{path.name}: invalid or unreadable JSON in {name}: {exc}")
        if bad_json > 5:
            errors.append(f"{path.name}: {bad_json} total invalid/unreadable JSON/mcmeta files")

        digest = sha1_file(path)
        if not errors:
            print(f"OK  {path.name}: {len(names)} entries, sha1={digest}")

    return errors


def main() -> int:
    errors: list[str] = []

    try:
        import PIL  # noqa: F401
    except ImportError as exc:
        errors.append(f"Pillow not installed: {exc}")

    for rel in TOOL_SCRIPTS:
        script = ROOT / rel
        if not script.is_file():
            errors.append(f"{rel}: missing")
            continue
        try:
            py_compile.compile(str(script), doraise=True)
            print(f"OK  {rel}: syntax valid")
        except py_compile.PyCompileError as exc:
            errors.append(f"{rel}: syntax error: {exc}")

    for name in EXPECTED_ZIPS:
        errors.extend(validate_zip(ROOT / name))

    if errors:
        print("\nValidation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("\nAll resource pack checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
