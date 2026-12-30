#!/usr/bin/env python3
"""Download a Civitai model version directly into a ComfyUI model folder.

Credentials are read only from CIVITAI_API_TOKEN. Never pass tokens in URLs,
workflow JSON, command-line arguments, or repository files.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests

API = "https://civitai.com/api/v1"
DOWNLOAD = "https://civitai.com/api/download/models"
DEFAULT_ROOT = Path("/workspace")
TYPE_DIRS = {
    "checkpoint": "checkpoints",
    "lora": "loras",
    "textualinversion": "embeddings",
    "vae": "vae",
    "controlnet": "controlnet",
    "upscaler": "upscale_models",
    "hypernetwork": "hypernetworks",
    "poses": "poses",
    "wildcards": "wildcards",
    "other": "other",
}

def resolve_version_id(value: str) -> int:
    """Accept a numeric version ID or a Civitai URL containing modelVersionId."""
    if value.isdigit():
        return int(value)
    parsed = urlparse(value)
    if parsed.hostname not in {"civitai.com", "www.civitai.com"}:
        raise ValueError("URL must be a civitai.com URL, or supply a numeric model-version ID.")
    query = parse_qs(parsed.query)
    ids = query.get("modelVersionId")
    if ids and ids[0].isdigit():
        return int(ids[0])
    # Download links commonly end with /api/download/models/{versionId}.
    match = re.search(r"/api/download/models/(\d+)(?:/|$)", parsed.path)
    if match:
        return int(match.group(1))
    raise ValueError(
        "This URL does not identify a specific model version. Copy a version URL "
        "containing ?modelVersionId=... or pass the numeric version ID."
    )

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download a Civitai model version directly to the RunPod Network Volume."
    )
    parser.add_argument("version", help="Civitai model-version ID or version/download URL")
    parser.add_argument("--root", default=str(DEFAULT_ROOT),
                        help="Network Volume mount root (Pod: /workspace; Serverless: /runpod-volume)")
    parser.add_argument("--type", dest="model_type", choices=sorted(TYPE_DIRS),
                        help="Override the target ComfyUI model folder")
    parser.add_argument("--file-name", help="Override the downloaded filename")
    parser.add_argument("--force", action="store_true", help="Replace an existing file")
    args = parser.parse_args()

    token = os.environ.get("CIVITAI_API_TOKEN", "").strip()
    if not token:
        print("ERROR: Set CIVITAI_API_TOKEN in the provisioning environment or RunPod secret.", file=sys.stderr)
        return 2

    try:
        version_id = resolve_version_id(args.version)
    except ValueError as exc:
        parser.error(str(exc))

    headers = {"Authorization": f"Bearer {token}", "User-Agent": "runpod-comfyui-model-provisioner/1.0"}
    session = requests.Session()
    session.headers.update(headers)

    metadata_url = f"{API}/model-versions/{version_id}"
    print(f"Looking up Civitai model version {version_id}...")
    response = session.get(metadata_url, timeout=(20, 60))
    response.raise_for_status()
    metadata = response.json()

    files = metadata.get("files") or []
    if not files:
        raise RuntimeError("Civitai returned no downloadable files for this model version.")

    selected = next((f for f in files if f.get("primary")), files[0])
    if args.file_name:
        matches = [f for f in files if f.get("name") == args.file_name]
        if not matches:
            names = ", ".join(f.get("name", "<unnamed>") for f in files)
            raise RuntimeError(f"File {args.file_name!r} not found. Available files: {names}")
        selected = matches[0]

    filename = args.file_name or selected.get("name") or f"civitai-{version_id}.bin"
    # Civitai's file.type is usually the generic value "Model"; the actual
    # ComfyUI asset category is the parent model's `model.type`.
    raw_model_type = str((metadata.get("model") or {}).get("type") or "other").lower()
    aliases = {"textual inversion": "textualinversion", "textual_inversion": "textualinversion"}
    model_type = args.model_type or aliases.get(raw_model_type, raw_model_type)
    target_folder = TYPE_DIRS.get(model_type, "other")
    root = Path(args.root).expanduser().resolve()
    destination_dir = root / "models" / target_folder
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / Path(filename).name

    if destination.exists() and destination.stat().st_size > 0 and not args.force:
        print(f"SKIP existing file: {destination}")
        return 0

    download_url = selected.get("downloadUrl") or f"{DOWNLOAD}/{version_id}"
    if urlparse(download_url).scheme != "https" or urlparse(download_url).netloc != "civitai.com":
        raise ValueError("Unexpected Civitai download origin")
    partial = destination.with_name(destination.name + ".part")
    print(f"Downloading {filename} -> {destination}")
    with session.get(download_url, stream=True, timeout=(30, 300), allow_redirects=True) as download:
        download.raise_for_status()
        with partial.open("wb") as output:
            for chunk in download.iter_content(chunk_size=8 * 1024 * 1024):
                if chunk:
                    output.write(chunk)

    if not partial.exists() or partial.stat().st_size == 0:
        partial.unlink(missing_ok=True)
        raise RuntimeError("Download completed without producing a non-empty file.")
    partial.replace(destination)
    print(f"READY: {destination} ({destination.stat().st_size:,} bytes)")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except requests.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        print(f"HTTP error ({status}). Check the model version, account access, and Civitai token.", file=sys.stderr)
        raise SystemExit(1)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
