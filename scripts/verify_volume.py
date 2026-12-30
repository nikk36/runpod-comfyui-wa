#!/usr/bin/env python3
"""Check that every file in a profile manifest exists on the mounted volume."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "config/models.json").read_text(encoding="utf-8"))

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="/workspace")
    parser.add_argument("--profile", help="Optional profile to verify; otherwise verify all profiles")
    args = parser.parse_args()
    base = Path(args.root).expanduser().resolve() / manifest.get("volume_model_root", "models")
    names = [args.profile] if args.profile else list(manifest["profiles"])
    missing = []
    for name in names:
        if name not in manifest["profiles"]:
            parser.error(f"Unknown profile: {name}")
        print(f"\n[{name}]")
        for item in manifest["profiles"][name]["files"]:
            path = base / item["target"] / Path(item["filename"]).name
            if path.is_file() and path.stat().st_size > 0:
                print(f"OK      {path} ({path.stat().st_size:,} bytes)")
            else:
                print(f"MISSING {path}")
                missing.append(str(path))
    if missing:
        print(f"\n{len(missing)} file(s) missing.")
        return 1
    print("\nAll selected profile files are present.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
