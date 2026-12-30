#!/usr/bin/env python3
"""Download one named model profile into a RunPod Network Volume."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
from huggingface_hub import hf_hub_download

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST = REPO_ROOT / "config" / "models.json"

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", required=True, help="Profile key from config/models.json")
    parser.add_argument("--root", default="/workspace", help="Network Volume mount root (Pod: /workspace; Serverless: /runpod-volume)")
    parser.add_argument("--force", action="store_true", help="Re-download files even if present")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    profiles = manifest["profiles"]
    if args.profile not in profiles:
        parser.error(f"Unknown profile {args.profile!r}. Choose from: {', '.join(profiles)}")

    root = Path(args.root).expanduser().resolve()
    model_root = root / manifest.get("volume_model_root", "models")
    token = os.environ.get("HF_TOKEN")

    print(f"Provisioning profile: {args.profile}")
    print(f"Target model root: {model_root}")
    for item in profiles[args.profile]["files"]:
        repo_id = item["repo_id"]
        filename = item["filename"]
        target_dir = model_root / item["target"]
        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / Path(filename).name

        if target_path.exists() and target_path.stat().st_size > 0 and not args.force:
            print(f"SKIP existing: {target_path}")
            continue

        print(f"Downloading {repo_id}/{filename}")
        downloaded = hf_hub_download(
            repo_id=repo_id,
            filename=filename,
            token=token,
            local_dir=str(target_dir),
            force_download=args.force,
        )
        downloaded_path = Path(downloaded)
        # hf_hub_download preserves repository subdirectories in local_dir;
        # move the requested file into ComfyUI's canonical model folder.
        if downloaded_path.resolve() != target_path.resolve():
            target_path.parent.mkdir(parents=True, exist_ok=True)
            if target_path.exists():
                target_path.unlink()
            downloaded_path.replace(target_path)
        print(f"READY: {target_path} ({target_path.stat().st_size:,} bytes)")

    print("Profile provisioning complete.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
