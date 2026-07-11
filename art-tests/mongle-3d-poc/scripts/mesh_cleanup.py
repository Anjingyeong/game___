#!/usr/bin/env python3
"""Real mesh integrity QC + largest-component cleanup for Mongle 3D POC.

Used by Hunyuan mini/mv runners and for post-hoc clean of shipped GLBs.
Rejects (or auto-strips) multi-component floaters / floor junk before success.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import trimesh


def _as_trimesh(mesh) -> trimesh.Trimesh:
    if isinstance(mesh, trimesh.Scene):
        geoms = [g for g in mesh.geometry.values() if isinstance(g, trimesh.Trimesh)]
        if not geoms:
            raise ValueError("scene has no mesh geometry")
        return trimesh.util.concatenate(geoms)
    if not isinstance(mesh, trimesh.Trimesh):
        raise TypeError(f"unsupported mesh type: {type(mesh)}")
    return mesh


def analyze_components(mesh: trimesh.Trimesh) -> dict[str, Any]:
    """Split mesh and compute floater / watertight integrity stats."""
    mesh = _as_trimesh(mesh)
    # only_watertight=False so tiny junk is counted
    parts = mesh.split(only_watertight=False)
    if not parts:
        # single-body mesh that doesn't split
        parts = [mesh]

    ranked = sorted(
        parts,
        key=lambda c: (len(c.faces), len(c.vertices)),
        reverse=True,
    )
    main = ranked[0]
    total_faces = int(sum(len(c.faces) for c in ranked))
    total_verts = int(sum(len(c.vertices) for c in ranked))
    main_faces = int(len(main.faces))
    main_verts = int(len(main.vertices))
    floater_faces = total_faces - main_faces
    floater_verts = total_verts - main_verts
    floater_pct = 100.0 * floater_faces / max(1, total_faces)

    # components that are not the main body
    floater_parts = ranked[1:]
    # tiny single-face / degenerate junk
    junk_like = sum(1 for c in floater_parts if len(c.faces) <= 4)

    try:
        main_watertight = bool(main.is_watertight)
    except Exception:
        main_watertight = False
    try:
        raw_watertight = bool(mesh.is_watertight)
    except Exception:
        raw_watertight = False

    return {
        "components": int(len(ranked)),
        "total_faces": total_faces,
        "total_vertices": total_verts,
        "main_faces": main_faces,
        "main_vertices": main_verts,
        "floater_faces": int(floater_faces),
        "floater_vertices": int(floater_verts),
        "floater_face_pct": round(floater_pct, 3),
        "floater_components": int(len(floater_parts)),
        "junk_like_components_faces_le_4": int(junk_like),
        "raw_watertight": raw_watertight,
        "main_watertight": main_watertight,
        "main_extents": main.extents.tolist() if hasattr(main, "extents") else None,
    }


def keep_largest_component(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    """Return only the largest connected component by face count."""
    mesh = _as_trimesh(mesh)
    parts = mesh.split(only_watertight=False)
    if not parts:
        return mesh
    main = max(parts, key=lambda c: (len(c.faces), len(c.vertices)))
    # drop zero-area faces if any (trimesh API varies by version)
    try:
        mask = main.nondegenerate_faces()
        main.update_faces(mask)
    except Exception:
        pass
    try:
        main.remove_unreferenced_vertices()
    except Exception:
        pass
    return main


def shape_qc(
    mesh: trimesh.Trimesh,
    *,
    max_floater_face_pct: float = 5.0,
    min_main_faces: int = 500,
    require_main_watertight: bool = False,
    cleaned: bool = False,
) -> dict[str, Any]:
    """Integrity QC.

    If cleaned=True, mesh is expected to be single-component (post-strip).
    Raw multi-component meshes with high floater % fail unless cleaned first.
    """
    stats = analyze_components(mesh)
    notes: list[str] = []
    ok = True

    if stats["main_faces"] < min_main_faces:
        ok = False
        notes.append(f"main body too small: faces={stats['main_faces']}")

    if cleaned:
        if stats["components"] > 1:
            ok = False
            notes.append(f"cleaned mesh still has {stats['components']} components")
        if stats["floater_face_pct"] > 0.5:
            ok = False
            notes.append(f"cleaned mesh floater_face_pct={stats['floater_face_pct']}")
    else:
        if stats["floater_face_pct"] > max_floater_face_pct:
            ok = False
            notes.append(
                f"raw floater_face_pct={stats['floater_face_pct']} > {max_floater_face_pct} "
                f"({stats['floater_components']} floater components) — requires largest-component strip"
            )
        if stats["components"] > 10:
            notes.append(f"high component count: {stats['components']}")

    if require_main_watertight and not stats["main_watertight"]:
        ok = False
        notes.append("main body not watertight")

    if stats["main_extents"] is not None:
        ext = np.asarray(stats["main_extents"], dtype=float)
        if float(np.min(ext)) <= 1e-8:
            ok = False
            notes.append("degenerate main extents")

    return {
        "pass": ok,
        "cleaned": cleaned,
        "stats": stats,
        "notes": notes,
        "thresholds": {
            "max_floater_face_pct": max_floater_face_pct,
            "min_main_faces": min_main_faces,
            "require_main_watertight": require_main_watertight,
        },
    }


def clean_and_export(
    mesh_or_path,
    out_glb: Path,
    out_obj: Path | None = None,
    *,
    raw_glb: Path | None = None,
) -> dict[str, Any]:
    """Analyze raw mesh, keep largest component, export cleaned primary deliverables.

    Returns QC dict with raw_qc + cleaned_qc + paths.
    """
    if isinstance(mesh_or_path, (str, Path)):
        mesh = trimesh.load(str(mesh_or_path), force="mesh")
    else:
        mesh = mesh_or_path
    mesh = _as_trimesh(mesh)

    raw_qc = shape_qc(mesh, cleaned=False)
    cleaned = keep_largest_component(mesh)
    cleaned_qc = shape_qc(cleaned, cleaned=True)

    out_glb = Path(out_glb)
    out_glb.parent.mkdir(parents=True, exist_ok=True)
    if raw_glb is not None:
        raw_glb = Path(raw_glb)
        # only write raw sidecar if distinct path
        if raw_glb.resolve() != out_glb.resolve():
            mesh.export(str(raw_glb))

    cleaned.export(str(out_glb))
    if out_obj is not None:
        cleaned.export(str(out_obj))

    # success for pipeline: cleaned must pass single-component QC
    overall_pass = bool(cleaned_qc["pass"])

    return {
        "pass": overall_pass,
        "raw_qc": raw_qc,
        "cleaned_qc": cleaned_qc,
        "outputs": {
            "glb": str(out_glb),
            "obj": str(out_obj) if out_obj else None,
            "raw_glb": str(raw_glb) if raw_glb else None,
        },
        "mesh": {
            "vertices": int(len(cleaned.vertices)),
            "faces": int(len(cleaned.faces)),
            "raw_vertices": raw_qc["stats"]["total_vertices"],
            "raw_faces": raw_qc["stats"]["total_faces"],
            "raw_components": raw_qc["stats"]["components"],
            "raw_floater_face_pct": raw_qc["stats"]["floater_face_pct"],
            "main_watertight": cleaned_qc["stats"]["main_watertight"],
            "raw_watertight": raw_qc["stats"]["raw_watertight"],
        },
        "notes": [
            f"raw components={raw_qc['stats']['components']} "
            f"floater_face_pct={raw_qc['stats']['floater_face_pct']}",
            f"cleaned components={cleaned_qc['stats']['components']} "
            f"faces={cleaned_qc['stats']['main_faces']} "
            f"watertight={cleaned_qc['stats']['main_watertight']}",
            *raw_qc["notes"],
            *cleaned_qc["notes"],
        ],
    }


def main_cli() -> int:
    import argparse

    ap = argparse.ArgumentParser(description="Clean Mongle POC meshes (largest component)")
    ap.add_argument("input_glb")
    ap.add_argument("--out-glb", required=True)
    ap.add_argument("--out-obj")
    ap.add_argument("--raw-glb", help="optional path to preserve uncleaned export")
    ap.add_argument("--json-out")
    args = ap.parse_args()
    result = clean_and_export(
        args.input_glb,
        Path(args.out_glb),
        Path(args.out_obj) if args.out_obj else None,
        raw_glb=Path(args.raw_glb) if args.raw_glb else None,
    )
    text = json.dumps(result, indent=2)
    print(text)
    if args.json_out:
        Path(args.json_out).write_text(text, encoding="utf-8")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main_cli())
