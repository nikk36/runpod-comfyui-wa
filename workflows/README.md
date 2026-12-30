# RunPod ComfyUI — WAN 2.2 workflows

Only store validated workflows for this repository's model family here.

1. Start from the upstream template/documentation linked in the repository README.
2. Open it in the same ComfyUI build as the worker image.
3. Confirm every custom node is installed and every model filename matches `config/models.json`.
4. Run a small test generation.
5. Export with **Workflow → Export (API)**.
6. Save the API-format JSON in this directory with a descriptive name.

Do not add UI-format workflow JSON as if it were directly executable by the RunPod Serverless worker.

## Civitai downloads

Civitai assets are downloaded to the Network Volume using `scripts/download_civitai.py`; do not embed API tokens or downloader nodes with literal credentials in workflow JSON. Keep the API token in the `CIVITAI_API_TOKEN` environment secret.

## Starter requests (GPU validation pending)

Run from the repository root with RUNPOD_API_KEY and RUNPOD_ENDPOINT_ID set locally. Both examples use 17 frames at 640×384 and four LightX2V steps. The output is animated WebP. Confirm playback before increasing length. Use a dedicated volume for WAN.

    python scripts/request.py t2v > request.json
    curl -H "Authorization: Bearer $RUNPOD_API_KEY" -H "Content-Type: application/json" --data-binary @request.json "https://api.runpod.ai/v2/$RUNPOD_ENDPOINT_ID/run"

For image conditioning use python scripts/request.py i2v start.png instead. Poll /status/JOB_ID with the same authorization. Edit node 4 for the prompt. The API graphs live client-side. Verify MP4 handling separately before changing the output node.
