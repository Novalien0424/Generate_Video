"""H3 staged execution for 32 GB unified-memory Macs.

On MPS "offloading" a model to CPU keeps it in the same RAM, so one prompt that loads the Qwen text encoder
(15 GB), the video VAE (5 GB), the DiT (11.6 GB) and the Fun ControlNet (8.4 GB) swaps hard. Split each shot:

  stage 1  encode : text encoder + VAE   -> conditioning, AV latent, depth-control latent  (torch.save)
  stage 2  sample : DiT + ControlNet     -> denoised AV latent                             (torch.save)
  stage 3  decode : VAE                  -> frames

with POST /free {"unload_models": true, "free_memory": true} between prompts (server runs --cache-none).
"""
import os

import torch

import comfy.model_management
import comfy.utils
import folder_paths
from comfy_extras import nodes_minimax_h3 as h3

STAGE_DIR = os.path.join(folder_paths.get_output_directory(), "h3_stages")


def _path(name):
    os.makedirs(STAGE_DIR, exist_ok=True)
    return os.path.join(STAGE_DIR, name)


class H3SaveStage:
    """Save CONDITIONING and/or LATENT to output/h3_stages/<name>.pt"""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"name": ("STRING", {"default": "shot"})},
                "optional": {"conditioning": ("CONDITIONING",), "latent": ("LATENT",)}}
    RETURN_TYPES = ()
    FUNCTION = "run"
    OUTPUT_NODE = True
    CATEGORY = "h3/stages"

    def run(self, name, conditioning=None, latent=None):
        def cpu(x):
            if torch.is_tensor(x):
                return x.detach().to("cpu")
            if isinstance(x, dict):
                return {k: cpu(v) for k, v in x.items()}
            if isinstance(x, (list, tuple)):
                return type(x)(cpu(v) for v in x)
            return x
        torch.save({"conditioning": cpu(conditioning), "latent": cpu(latent)}, _path(name + ".pt"))
        return {}


class H3LoadStage:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"name": ("STRING", {"default": "shot"})}}
    RETURN_TYPES = ("CONDITIONING", "LATENT")
    FUNCTION = "run"
    CATEGORY = "h3/stages"

    def run(self, name):
        d = torch.load(_path(name + ".pt"), weights_only=False)
        return (d["conditioning"], d["latent"])


class H3EncodeControl:
    """VAE-encode a control video exactly as MiniMaxH3FunControlPatch.prepare_control_latent does, ahead of time."""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"vae": ("VAE",), "control_video": ("IMAGE",), "latent": ("LATENT",),
                             "name": ("STRING", {"default": "shot"})}}
    RETURN_TYPES = ()
    FUNCTION = "run"
    OUTPUT_NODE = True
    CATEGORY = "h3/stages"

    def run(self, vae, control_video, latent, name):
        samples = latent["samples"]
        video = samples.tensors[0] if hasattr(samples, "tensors") else samples
        target_shape = tuple(video.shape)
        patch = h3.MiniMaxH3FunControlPatch(None, vae, control_video[..., :3].movedim(-1, 1), None, None, 1.0, 1.0, 0.0)
        patch.prepare_control_latent(target_shape)
        torch.save({"control_latent": patch.control_latent.cpu(), "shape": target_shape}, _path(name + "_control.pt"))
        return {}


class H3FunControlApplyLatent:
    """MiniMaxH3FunControlNetApply with a precomputed control latent (no VAE needed while sampling)."""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"model": ("MODEL",), "model_patch": ("MODEL_PATCH",), "name": ("STRING", {"default": "shot"}),
                             "strength": ("FLOAT", {"default": 0.8, "min": 0.0, "max": 10.0, "step": 0.01}),
                             "start_percent": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 1.0, "step": 0.001}),
                             "end_percent": ("FLOAT", {"default": 0.6, "min": 0.0, "max": 1.0, "step": 0.001})}}
    RETURN_TYPES = ("MODEL",)
    FUNCTION = "run"
    CATEGORY = "h3/stages"

    def run(self, model, model_patch, name, strength, start_percent, end_percent):
        d = torch.load(_path(name + "_control.pt"), weights_only=False)
        m = model.clone()
        ms = model.get_model_object("model_sampling")
        patch = h3.MiniMaxH3FunControlPatch(model_patch, None, None, None, None, strength,
                                            float(ms.percent_to_sigma(start_percent)),
                                            float(ms.percent_to_sigma(end_percent)))
        patch.control_latent = d["control_latent"]
        patch.control_latent_shape = tuple(d["shape"])
        # keep the precomputed latent across the per-run cleanup() the sampler calls
        keep = (patch.control_latent, patch.control_latent_shape)

        def cleanup(_p=patch, _k=keep):
            _p.control_latent, _p.control_latent_shape = _k
            _p.control_stream = None
            _p.pristine_stream = None
            _p.active = False
        patch.cleanup = cleanup
        patch.register(m)
        return (m,)


NODE_CLASS_MAPPINGS = {"H3SaveStage": H3SaveStage, "H3LoadStage": H3LoadStage,
                       "H3EncodeControl": H3EncodeControl, "H3FunControlApplyLatent": H3FunControlApplyLatent}
