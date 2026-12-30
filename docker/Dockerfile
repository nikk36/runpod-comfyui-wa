# Model-specific RunPod ComfyUI worker.
# Set RUNPOD_COMFYUI_TAG to a currently supported, tested worker-comfyui base tag.
ARG RUNPOD_COMFYUI_TAG=5.11.0-base
FROM runpod/worker-comfyui:${RUNPOD_COMFYUI_TAG}

LABEL org.opencontainers.image.title="RunPod ComfyUI — WAN 2.2"
LABEL org.opencontainers.image.description="WAN 2.2 14B text-to-video and image-to-video with separate high/low-noise experts and task-specific Lightning LoRAs."

# Keep model weights on the RunPod Network Volume, not in this image.
RUN python -m pip install --no-cache-dir huggingface_hub requests

COPY config/ /opt/runpod-comfyui/config/
COPY scripts/ /opt/runpod-comfyui/scripts/
RUN chmod +x /opt/runpod-comfyui/scripts/*.py

ENV COMFYUI_MODEL_PATH=/runpod-volume/models
