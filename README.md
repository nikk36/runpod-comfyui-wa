undefined

[Start with the two test workflows](workflows/README.md) after provisioning. GPU validation is pending.

# RunPod ComfyUI — WAN 2.2

WAN 2.2 14B text-to-video and image-to-video with separate high/low-noise experts and task-specific Lightning LoRAs.

## Deployment target

- **GPU planning:** 48 GB VRAM preferred; test the exact FP8 workflow, resolution, and offload settings on the selected GPU.
- **RunPod worker:** official `runpod/worker-comfyui` base image, pinned through `RUNPOD_COMFYUI_TAG`.
- **Persistent storage:** RunPod Network Volume. Model weights are not stored in Git or baked into the image.
- **Container mount:** Serverless Network Volume is expected at `/runpod-volume`; provisioning Pods commonly expose it at `/workspace`.

## Repository boundaries

This repository is intentionally model-specific. Keep only this model family's checkpoints, encoders, VAEs, LoRAs, custom-node requirements, and API-format workflows here. Do not copy workflows or nodes from the other model repositories without validating compatibility.

## Model profiles

- `wan22-t2v`
- `wan22-i2v`

The exact download manifest is `config/models.json`. Downloads are opt-in; nothing is automatically downloaded during worker startup.

## Provision the Network Volume

Install the provisioning dependency:

```bash
python -m pip install -r requirements-provision.txt
```

Then download the model profile(s) to the mounted volume:

```bash
python scripts/download_models.py --profile wan22-t2v --root /workspace
python scripts/download_models.py --profile wan22-i2v --root /workspace
```

For gated or authenticated Hugging Face downloads, set `HF_TOKEN` in the provisioning environment. Never commit tokens. Verify the files:

```bash
python scripts/verify_volume.py --root /workspace
```

## Build and publish


The included GitHub Actions workflow publishes to:

```text
ghcr.io/nikk36/runpod-comfyui-wa:latest
```

Set the repository variable `RUNPOD_COMFYUI_TAG` to a currently supported and tested `runpod/worker-comfyui` base-image tag. The starter value is a placeholder baseline and must be checked against the official releases before deployment.

## RunPod Serverless endpoint

1. Build the image through GitHub Actions.
2. Create a RunPod Serverless endpoint using the GHCR image.
3. Attach the Network Volume populated above.
4. Select a GPU consistent with the planning note above.
5. Set conservative max workers and a timeout suitable for model loading and generation.
6. Submit a ComfyUI **API-format** workflow exported from the matching model's ComfyUI workflow.

The official worker accepts API-format workflow JSON. Use `/run` for asynchronous jobs or `/runsync` for synchronous jobs, then retrieve outputs through the worker response.

## Workflows

Official starting points and documentation:

- https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan2_2_14B_t2v.json
- https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_wan2_2_14B_i2v.json

Import the matching workflow into the same ComfyUI version used by the worker, validate all nodes and model filenames, then export using **Workflow → Export (API)**. Store the resulting API JSON under `workflows/`. Do not treat a UI-format workflow JSON as a Serverless API workflow.

## License and usage

Check the license terms for the exact WAN 2.2 checkpoint and any added LoRA before commercial use.

Review the upstream model and LoRA licenses and access terms before redistributing weights or using generated outputs commercially.

## Security and operations

- Never commit model weights, generated media, API keys, or Hugging Face tokens.
- Pin the worker base-image tag and any custom-node revisions for repeatable builds.
- Keep model downloads on the Network Volume.
- Test cold-start, peak VRAM, generation timeout, and output handling before enabling production traffic.


## Download additional models and LoRAs from Civitai

Each repository includes `scripts/download_civitai.py`. It downloads a selected Civitai **model version** directly into the attached Network Volume's ComfyUI model directory. It supports checkpoints, LoRAs, VAEs, embeddings, ControlNets, upscalers, and other model types.

### Store the token securely

1. Create an API token in your Civitai account settings.
2. In the RunPod Pod/Serverless endpoint configuration, add `CIVITAI_API_TOKEN` as a secret environment variable.
3. For one-off provisioning from a temporary Pod, export the variable in that Pod's shell. Do not paste the real token into GitHub, a workflow JSON, a notebook, or a command-line argument.

Civitai recommends the `Authorization: Bearer` header for API authentication; avoid putting the token in a URL because URLs can appear in logs and caches.

### Download by model-version ID or version URL

```bash
# Install the provisioning dependencies first
python -m pip install -r requirements-provision.txt

# Download the primary file for a Civitai model version
python scripts/download_civitai.py 123456

# A Civitai version page URL works when it contains modelVersionId
python scripts/download_civitai.py "https://civitai.com/models/12345?modelVersionId=123456"

# Override the destination folder when the metadata type is missing or incorrect
python scripts/download_civitai.py 123456 --type lora --root /workspace

# Replace an existing file deliberately
python scripts/download_civitai.py 123456 --force
```

The downloader uses the primary file by default. Use `--file-name "exact-file-name.safetensors"` to select another file in that version. It skips an existing non-empty file unless `--force` is specified.

**Important:** Run this during Network Volume provisioning (for example, from a temporary RunPod Pod with the volume mounted at `/workspace`). The Serverless worker's volume is mounted at `/runpod-volume`; do not rely on downloading large models during every cold start. After provisioning, restart/reload ComfyUI or refresh its model list so the new assets are discovered.
