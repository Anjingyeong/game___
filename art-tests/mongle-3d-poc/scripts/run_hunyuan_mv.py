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


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "textures").mkdir(exist_ok=True)
    # Gate first: full-body multiview + margin; shape-only only when pass
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import validate_inputs

    gate = validate_inputs.validate_input_dir(POC / "input")
    if not gate.get("pass"):
        log(f"BLOCKED by input gate: {gate.get('message')}")
        for e in gate.get("errors", [])[:20]:
            log(f"  - {e}")
        (OUT / "generation.json").write_text(
            json.dumps(
                {
                    "success": False,
                    "blocked": True,
                    "reason": "input_gate",
                    "gate": gate,
                    "policy": "Hunyuan3D-2mv shape-only only after full-body multiview passes; texture later",
                    "finished": datetime.now(timezone.utc).isoformat(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return 2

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
        "seed": 12345,
        "steps": 10,
        "guidance": None,
        "started": datetime.now(timezone.utc).isoformat(),
        "success": False,
        "texture_attempted": False,
        "texture_success": False,
        "input_gate": gate,
        "shape_only_first": True,
    }
    log("start multiview (shape-only first; gate passed)")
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

        # Real integrity QC: floater components / watertight; strip to largest body
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import mesh_cleanup

        glb = OUT / "mongle_multiview.glb"
        obj = OUT / "mongle_multiview.obj"
        raw_glb = OUT / "mongle_multiview_raw.glb"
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
        log(f"shape clean {gen['mesh']} qc_pass={clean['pass']} notes={clean['notes']}")

        if clean.get("pass"):
            gen["texture_attempted"] = True
            try:
                from hy3dgen.texgen import Hunyuan3DPaintPipeline

                log("texture pass on cleaned mesh...")
                t1 = time.time()
                tex = Hunyuan3DPaintPipeline.from_pretrained("tencent/Hunyuan3D-2")
                cleaned_mesh = mesh_cleanup.keep_largest_component(mesh)
                textured = tex(cleaned_mesh, image=images["front"])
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
            log("skip texture: shape QC failed after cleanup")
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
