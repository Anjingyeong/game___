#!/usr/bin/env python3
"""TripoSR baseline from front.png (comparison only)."""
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
OUT = POC / "output" / "triposr"
LOG = POC / "reports" / "triposr.log"
HF = POC / "hf-cache"
os.environ.setdefault("HF_HOME", str(HF))


def log(msg: str) -> None:
    line = f"[{datetime.now().isoformat(timespec='seconds')}] {msg}"
    print(line, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "textures").mkdir(exist_ok=True)
    gen = {
        "model": "stabilityai/TripoSR",
        "input": str(POC / "input" / "front.png"),
        "seed": 0,
        "started": datetime.now(timezone.utc).isoformat(),
        "success": False,
    }
    log("start TripoSR")
    try:
        import numpy as np
        import torch
        from PIL import Image

        # Prefer installed tsr package
        try:
            from tsr.system import TSR
        except ImportError:
            # clone path
            tri = REPO / "tools" / "TripoSR"
            if tri.exists():
                sys.path.insert(0, str(tri))
            from tsr.system import TSR

        device = "cuda" if torch.cuda.is_available() else "cpu"
        if device == "cpu":
            log("WARNING: TripoSR on CPU is very slow; continuing only if forced")
            # OBJECTIVE: do not hang unsupported CPU thrash — abort if no CUDA
            gen["error"] = "CUDA unavailable; refusing forced CPU TripoSR"
            (OUT / "generation.json").write_text(json.dumps(gen, indent=2), encoding="utf-8")
            log(gen["error"])
            return 2

        t0 = time.time()
        log("loading TSR...")
        model = TSR.from_pretrained(
            "stabilityai/TripoSR",
            config_name="config.yaml",
            weight_name="model.ckpt",
        )
        model.renderer.set_chunk_size(8192)
        model.to(device)

        image = Image.open(gen["input"]).convert("RGB")
        # simple white-bg keep
        log("infer...")
        with torch.no_grad():
            scene_codes = model([image], device=device)
            meshes = model.extract_mesh(scene_codes, resolution=256)
        mesh = meshes[0]
        gen["runtime_sec"] = round(time.time() - t0, 2)
        if torch.cuda.is_available():
            gen["peak_vram_GiB"] = round(torch.cuda.max_memory_allocated() / (1024**3), 3)
        try:
            gen["mesh"] = {"vertices": int(len(mesh.vertices)), "faces": int(len(mesh.faces))}
        except Exception:
            gen["mesh"] = {}
        glb = OUT / "mongle.glb"
        obj = OUT / "mongle.obj"
        mesh.export(str(glb))
        mesh.export(str(obj))
        gen["outputs"] = {"glb": str(glb), "obj": str(obj)}
        gen["success"] = True
        log(f"OK {gen}")
    except Exception as e:
        gen["success"] = False
        gen["error"] = str(e)
        gen["traceback"] = traceback.format_exc()
        log(f"FAIL: {e}\n{gen['traceback']}")
    gen["finished"] = datetime.now(timezone.utc).isoformat()
    (OUT / "generation.json").write_text(json.dumps(gen, indent=2), encoding="utf-8")
    return 0 if gen.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
