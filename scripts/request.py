"""Build a RunPod request locally, including an optional PNG."""
import argparse
import base64
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=["t2v", "i2v"])
parser.add_argument("png", nargs="?", type=Path)
args = parser.parse_args()
if bool(args.png) != (args.mode == "i2v"):
    parser.error("Provide a PNG only for i2v")
path = Path(__file__).resolve().parents[1] / "workflows" / (args.mode + ".api.json")
payload = {"workflow": json.loads(path.read_text())}
if args.png:
    data = args.png.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        parser.error("Expected PNG")
    payload["images"] = [{"name": "start.png", "image": base64.b64encode(data).decode()}]
print(json.dumps({"input": payload}))
