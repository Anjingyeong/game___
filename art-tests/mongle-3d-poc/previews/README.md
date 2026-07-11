# Previews

Blender was **not installed** on the POC host, so automated turntable MP4s were skipped.

To generate later (after installing Blender):

```powershell
py -3 art-tests/mongle-3d-poc/scripts/run_blender_turntables.py
```

Expected outputs:

- `hunyuan-mini-turntable.mp4`
- `hunyuan-mv-turntable.mp4`
- `triposr-turntable.mp4` (if TripoSR mesh exists)
- `comparison.png` (optional)

Source meshes under `output/**` are never overwritten by the turntable script.
