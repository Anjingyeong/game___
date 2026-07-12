#!/usr/bin/env python3
"""Hunyuan3D-2mini shape-only generation for Mongle front.png (low VRAM oriented)."""
from __future__ import annotations

import json
import os
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

POC = Path(__file__).resolve().parents[1]
REPO = POC.parents[1]
HY = REPO / "tools" / "Hunyuan3D-2"
OUT = POC / "output" / "hunyuan-mini"
LOG = POC / "reports" / "hunyuan-mini.log"
HF_CACHE = POC / "hf-cache"

sys.path.insert(0, str(HY))
os.environ.setdefault("HF_HOME", str(HF_CACHE))
os.environ.setdefault("HUGGINGFACE_HUB_CACHE", str(HF_CACHE / "hub"))
os.environ.setdefault("TRANSFORMERS_CACHE", str(HF_CACHE / "transformers"))


def log(msg: str) -> None:
    line = f"[{datetime.now().isoformat(timespec='seconds')}] {msg}"
    print(line, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def peak_vram_gb():
    try:
        import torch

        if torch.cuda.is_available():
            return round(torch.cuda.max_memory_allocated() / (1024**3), 3)
    except Exception:
        pass
    return None


def mesh_stats(mesh) -> dict:
    try:
        v = int(len(mesh.vertices))
        f = int(len(mesh.faces))
        return {"vertices": v, "faces": f}
    except Exception as e:
        return {"error": str(e)}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    # Gate: refuse clipped / incomplete multiview (no inventing pixels)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import validate_inputs

    gate = validate_inputs.validate_input_dir(POC / "input")
    if not gate.get("pass"):
        log(f"BLOCKED by input gate: {gate.get('message')}")
        for e in gate.get("errors", [])[:20]:
            log(f"  - {e}")
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "generation.json").write_text(
            json.dumps(
                {
                    "success": False,
                    "blocked": True,
                    "reason": "input_gate",
                    "gate": gate,
                    "finished": datetime.now(timezone.utc).isoformat(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return 2

    gen = {
        "model": "tencent/Hunyuan3D-2mini",
        "subfolder": "hunyuan3d-dit-v2-mini-turbo",
        "mode": "shape-only",
        "low_vram_mode": True,
        "flashvdm": True,
        "input": str(POC / "input" / "front.png"),
        "seed": 12345,
        "steps": 5,
        "octree_resolution": 256,
        "num_chunks": 8000,
        "started": datetime.now(timezone.utc).isoformat(),
        "success": False,
        "input_gate": gate,
    }
    log(f"start mini shape-only input={gen['input']}")
    try:
        import torch
        from PIL import Image

        log(f"torch={torch.__version__} cuda={torch.cuda.is_available()}")
        if torch.cuda.is_available():
            torch.cuda.reset_peak_memory_stats()
            log(f"gpu={torch.cuda.get_device_name(0)}")

        from hy3dgen.rembg import BackgroundRemover
        from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline

        image = Image.open(gen["input"]).convert("RGBA")
        # ensure alpha for rembg if flat RGB-like
        rembg = BackgroundRemover()
        image = rembg(image)
        image.save(OUT / "front_rembg.png")

        t0 = time.time()
        log("loading pipeline (download may take long)...")
        pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
            "tencent/Hunyuan3D-2mini",
            subfolder="hunyuan3d-dit-v2-mini-turbo",
            use_safetensors=False,
            device="cuda" if torch.cuda.is_available() else "cpu",
        )
        if hasattr(pipeline, "enable_flashvdm"):
            try:
                pipeline.enable_flashvdm(topk_mode="merge")
                log("flashvdm enabled")
            except Exception as e:
                log(f"flashvdm skip: {e}")
        if gen["low_vram_mode"] and hasattr(pipeline, "enable_model_cpu_offload"):
            try:
                pipeline.enable_model_cpu_offload()
                log("cpu_offload enabled")
            except Exception as e:
                log(f"cpu_offload skip: {e}")

        log("running inference...")
        mesh = pipeline(
            image=image,
            num_inference_steps=gen["steps"],
            octree_resolution=gen["octree_resolution"],
            num_chunks=gen["num_chunks"],
            generator=torch.manual_seed(gen["seed"]),
            output_type="trimesh",
        )[0]
        elapsed = time.time() - t0
        gen["runtime_sec"] = round(elapsed, 2)
        gen["peak_vram_GiB"] = peak_vram_gb()
        # Real integrity QC + largest-component strip (reject multi-component junk)
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import mesh_cleanup

        glb = OUT / "mongle_shape.glb"
        obj = OUT / "mongle_shape.obj"
        raw_glb = OUT / "mongle_shape_raw.glb"
        clean = mesh_cleanup.clean_and_export(mesh, glb, obj, raw_glb=raw_glb)
        gen["mesh"] = clean["mesh"]
        gen["shape_qc"] = {
            "pass": clean["pass"],
            "raw": clean["raw_qc"],
            "cleaned": clean["cleaned_qc"],
            "notes": clean["notes"],
        }
        gen["outputs"] = clean["outputs"]
        gen["success"] = bool(clean["pass"])
        if not clean["pass"]:
            gen["error"] = "shape QC failed after largest-component cleanup"
            log(f"QC FAIL notes={clean['notes']}")
        else:
            log(
                f"OK runtime={elapsed:.1f}s cleaned_mesh={gen['mesh']} "
                f"raw_floater_pct={gen['mesh'].get('raw_floater_face_pct')} "
                f"vram={gen['peak_vram_GiB']}"
            )
    except Exception as e:
        gen["success"] = False
        gen["error"] = str(e)
        gen["traceback"] = traceback.format_exc()
        log(f"FAIL: {e}")
        log(gen["traceback"])
    gen["finished"] = datetime.now(timezone.utc).isoformat()
    (OUT / "generation.json").write_text(json.dumps(gen, indent=2), encoding="utf-8")
    return 0 if gen["success"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
