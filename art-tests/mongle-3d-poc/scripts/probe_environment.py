#!/usr/bin/env python3
"""Probe host environment for Mongle 3D POC. Writes reports/environment.md"""
from __future__ import annotations

import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "environment.md"


def run(cmd: list[str]) -> str:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return (p.stdout or "") + (p.stderr or "")
    except Exception as e:
        return f"ERR: {e}"


def main() -> None:
    lines = [
        "# Environment probe — Mongle 3D POC",
        "",
        f"**Captured:** {datetime.now(timezone.utc).isoformat()}",
        f"**Host:** {platform.node()}",
        "",
        "## OS / Python",
        f"- OS: {platform.system()} {platform.release()} ({platform.version()})",
        f"- Machine: {platform.machine()}",
        f"- Python: {sys.version.replace(chr(10), ' ')}",
        f"- Executable: `{sys.executable}`",
        "",
        "## Disk",
    ]
    usage = shutil.disk_usage(str(ROOT.anchor))
    lines.append(f"- Free: {usage.free / 1e9:.1f} GB / Total: {usage.total / 1e9:.1f} GB")

    lines += ["", "## NVIDIA / GPU"]
    smi = run(["nvidia-smi"])
    lines.append("```")
    lines.append(smi.strip() or "(nvidia-smi unavailable)")
    lines.append("```")

    lines += ["", "## CUDA toolkit (nvcc)"]
    nvcc = run(["nvcc", "--version"])
    lines.append("```")
    lines.append(nvcc.strip() or "(nvcc not on PATH)")
    lines.append("```")

    lines += ["", "## PyTorch"]
    try:
        import torch

        lines.append(f"- torch: {torch.__version__}")
        lines.append(f"- cuda_available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            lines.append(f"- device: {torch.cuda.get_device_name(0)}")
            lines.append(f"- device_count: {torch.cuda.device_count()}")
            props = torch.cuda.get_device_properties(0)
            total = props.total_memory / (1024**3)
            free, tot = torch.cuda.mem_get_info()
            lines.append(f"- total_vram_GiB: {total:.2f}")
            lines.append(f"- free_vram_GiB: {free / (1024**3):.2f}")
            lines.append(f"- capability: {props.major}.{props.minor}")
        else:
            lines.append("- CUDA not available to this torch build")
    except ImportError:
        lines.append("- torch: **not installed**")

    lines += ["", "## Blender"]
    blender = shutil.which("blender")
    if blender:
        lines.append(f"- path: `{blender}`")
        lines.append("```")
        lines.append(run([blender, "--version"]).strip())
        lines.append("```")
    else:
        # common Windows installs
        candidates = list(Path(r"C:\Program Files\Blender Foundation").glob("Blender */blender.exe")) if Path(
            r"C:\Program Files\Blender Foundation"
        ).exists() else []
        if candidates:
            lines.append(f"- found: `{candidates[0]}`")
            lines.append("```")
            lines.append(run([str(candidates[0]), "--version"]).strip())
            lines.append("```")
        else:
            lines.append("- Blender: **not found** on PATH or Program Files")

    lines += [
        "",
        "## Notes",
        "- Prefer Hunyuan3D-2mini + low_vram / flashvdm on ~8 GiB GPUs.",
        "- Do not force unsupported CPU mesh generation that can hang the host.",
        "",
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(OUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
