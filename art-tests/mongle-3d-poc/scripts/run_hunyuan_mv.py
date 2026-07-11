#!/usr/bin/env python3
"""Hunyuan3D-2mv multiview shape (+ optional texture) for Mongle."""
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
OUT = POC / "output" / "hunyuan-mv"
LOG = POC / "reports" / "hunyuan-mv.log"
HF_CACHE = POC / "hf-cache"

sys.path.insert(0, str(HY))
os.environ.setdefault("HF_HOME", str(HF_CACHE))
os.environ.setdefault("HUGGINGFACE_HUB_CACHE", str(HF_CACHE / "hub"))


def log(msg: str) -> None:
    line = f"[{datetime.now().isoformat(timespec='seconds')}] {msg}"
    print(line, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def mesh_stats(mesh) -> dict:
    try:
        return {"vertices": int(len(mesh.vertices)), "faces": int(len(mesh.faces))}
    except Exception as e:
        return {"error": str(e)}


def shape_qc(mesh) -> dict:
    """Lightweight mesh QC gates before texture."""
    notes = []
    ok = True
    try:
        v, f = len(mesh.vertices), len(mesh.faces)
        if v < 500 or f < 500:
            ok = False
            notes.append(f"too few verts/faces v={v} f={f}")
        if f > 2_000_000:
            notes.append("very dense mesh")
        # bounding box aspect
        import numpy as np

        bb = mesh.bounds
        extents = bb[1] - bb[0]
        if float(extents.min()) <= 1e-6:
            ok = False
            notes.append("degenerate bounds")
        notes.append(f"extents={extents.tolist()}")
    except Exception as e:
        ok = False
        notes.append(f"qc error: {e}")
    return {"pass": ok, "notes": notes}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "textures").mkdir(exist_ok=True)
    gen = {
        "model": "tencent/Hunyuan3D-2mv",
        "subfolder": "hunyuan3d-dit-v2-mv-turbo",
        "mode": "multiview-shape",
        "inputs": {
            "front": str(POC / "input" / "front.png"),
            "left": str(POC / "input" / "left.png"),
            "back": str(POC / "input" / "back.png"),
            "right": str(POC / "input" / "right.png"),
        },
        "left_is_mirrored": True,
        "seed": 12345,
        "steps": 10,
        "guidance": None,
        "started": datetime.now(timezone.utc).isoformat(),
        "success": False,
        "texture_attempted": False,
        "texture_success": False,
    }
    log("start multiview")
    try:
        import torch
        from PIL import Image

        from hy3dgen.rembg import BackgroundRemover
        from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline

        rembg = BackgroundRemover()
        images = {}
        for key, path in gen["inputs"].items():
            if key == "right":
                continue  # pipeline example uses front/left/back
            im = Image.open(path).convert("RGBA")
            im = rembg(im)
            im.save(OUT / f"{key}_rembg.png")
            images[key] = im

        t0 = time.time()
        log("loading mv pipeline...")
        # Prefer turbo subfolder for 8GB; fall back to mv
        sub = "hunyuan3d-dit-v2-mv-turbo"
        try:
            pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
                "tencent/Hunyuan3D-2mv",
                subfolder=sub,
                variant="fp16",
            )
        except Exception as e:
            log(f"turbo load fail {e}; trying hunyuan3d-dit-v2-mv")
            sub = "hunyuan3d-dit-v2-mv"
            pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
                "tencent/Hunyuan3D-2mv",
                subfolder=sub,
                variant="fp16",
            )
        gen["subfolder"] = sub
        if hasattr(pipeline, "enable_flashvdm"):
            try:
                pipeline.enable_flashvdm()
            except Exception as e:
                log(f"flashvdm: {e}")

        log("inference...")
        mesh = pipeline(
            image=images,
            num_inference_steps=gen["steps"],
            octree_resolution=320,
            num_chunks=12000,
            generator=torch.manual_seed(gen["seed"]),
            output_type="trimesh",
        )[0]
        gen["runtime_sec"] = round(time.time() - t0, 2)
        if torch.cuda.is_available():
            gen["peak_vram_GiB"] = round(torch.cuda.max_memory_allocated() / (1024**3), 3)
        gen["mesh"] = mesh_stats(mesh)
        glb = OUT / "mongle_multiview.glb"
        obj = OUT / "mongle_multiview.obj"
        mesh.export(str(glb))
        mesh.export(str(obj))
        gen["outputs"] = {"glb": str(glb), "obj": str(obj)}
        qc = shape_qc(mesh)
        gen["shape_qc"] = qc
        gen["success"] = True
        log(f"shape OK {gen['mesh']} qc={qc}")

        if qc.get("pass"):
            gen["texture_attempted"] = True
            try:
                from hy3dgen.texgen import Hunyuan3DPaintPipeline

                log("texture pass...")
                t1 = time.time()
                tex = Hunyuan3DPaintPipeline.from_pretrained("tencent/Hunyuan3D-2")
                textured = tex(mesh, image=images["front"])
                tpath = OUT / "mongle_textured.glb"
                textured.export(str(tpath))
                gen["texture_runtime_sec"] = round(time.time() - t1, 2)
                gen["texture_success"] = True
                gen["texture_output"] = str(tpath)
                log(f"texture OK {tpath}")
            except Exception as te:
                gen["texture_success"] = False
                gen["texture_error"] = str(te)
                log(f"texture FAIL: {te}")
        else:
            log("skip texture: shape QC failed")
    except Exception as e:
        gen["success"] = False
        gen["error"] = str(e)
        gen["traceback"] = traceback.format_exc()
        log(f"FAIL: {e}")
        log(gen["traceback"])
    gen["finished"] = datetime.now(timezone.utc).isoformat()
    (OUT / "generation.json").write_text(json.dumps(gen, indent=2), encoding="utf-8")
    return 0 if gen.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
