# Model-specific RunPod ComfyUI worker.
# Set RUNPOD_COMFYUI_TAG to a currently supported, tested worker-comfyui base tag.
ARG RUNPOD_COMFYUI_TAG=5.1.0-base
FROM runpod/worker-comfyui:${RUNPOD_COMFYUI_TAG}

LABEL org.opencontainers.image.title="RunPod ComfyUI — WAN 2.2"
LABEL org.opencontainers.image.description="WAN 2.2 14B text-to-video and image-to-video with separate high/low-noise experts and task-specific Lightning LoRAs."

# Keep model weights on the RunPod Network Volume, not in this image.
# Keep the RunPod entrypoint and volume mapping, replace the bundled ComfyUI.
WORKDIR /
RUN git clone --depth 1 --branch v0.50.0 https://github.com/Comfy-Org/ComfyUI.git /tmp/comfy-release \
 && test "$(git -C /tmp/comfy-release rev-parse HEAD)" = 908b255d84823bcd8449ce149bdd1ef3706a6490 \
 && cp /comfyui/extra_model_paths.yaml /tmp/comfy-release/ \
 && rm -rf /tmp/comfy-release/.git /comfyui \
 && mv /tmp/comfy-release /comfyui
RUN /opt/venv/bin/python -m pip install --no-cache-dir -r /comfyui/requirements.txt huggingface_hub requests \
 && cd /comfyui \
 && python -c "import comfyui_version as v, torch, runpod; print('ComfyUI', v.__version__); assert v.__version__ == '0.50.0' and torch.version.cuda" \
 && python main.py --help > /dev/null
LABEL org.opencontainers.image.version="0.50.0"

COPY config/ /opt/runpod-comfyui/config/
COPY scripts/ /opt/runpod-comfyui/scripts/
RUN chmod +x /opt/runpod-comfyui/scripts/*.py

ENV COMFYUI_MODEL_PATH=/runpod-volume/models
