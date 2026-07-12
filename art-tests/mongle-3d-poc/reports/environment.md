# Environment probe — Mongle 3D POC

**Captured:** 2026-07-11T16:25:39.853499+00:00
**Host:** DESKTOP-UTML5QT

## OS / Python
- OS: Windows 11 (10.0.26200)
- Machine: AMD64
- Python: 3.14.2 (tags/v3.14.2:df79316, Dec  5 2025, 17:18:21) [MSC v.1944 64 bit (AMD64)]
- Executable: `C:\Users\user\.grok\worktrees\documents\fun\art-tests\mongle-3d-poc\.venv\Scripts\python.exe`

## Disk
- Free: 55.2 GB / Total: 499.0 GB

## NVIDIA / GPU
```
Sun Jul 12 01:25:39 2026       
+-----------------------------------------------------------------------------------------+
| NVIDIA-SMI 595.79                 Driver Version: 595.79         CUDA Version: 13.2     |
+-----------------------------------------+------------------------+----------------------+
| GPU  Name                  Driver-Model | Bus-Id          Disp.A | Volatile Uncorr. ECC |
| Fan  Temp   Perf          Pwr:Usage/Cap |           Memory-Usage | GPU-Util  Compute M. |
|                                         |                        |               MIG M. |
|=========================================+========================+======================|
|   0  NVIDIA GeForce RTX 5060      WDDM  |   00000000:01:00.0  On |                  N/A |
| 36%   30C    P5             20W /  145W |    1637MiB /   8151MiB |      5%      Default |
|                                         |                        |                  N/A |
+-----------------------------------------+------------------------+----------------------+

+-----------------------------------------------------------------------------------------+
| Processes:                                                                              |
|  GPU   GI   CI              PID   Type   Process name                        GPU Memory |
|        ID   ID                                                               Usage      |
|=========================================================================================|
|    0   N/A  N/A            2884    C+G   ...xyewy\ShellExperienceHost.exe      N/A      |
|    0   N/A  N/A            3480    C+G   ...ntrolPanel\SystemSettings.exe      N/A      |
|    0   N/A  N/A            6232    C+G   C:\Windows\explorer.exe               N/A      |
|    0   N/A  N/A            9240    C+G   ...indows\System32\ShellHost.exe      N/A      |
|    0   N/A  N/A            9464    C+G   ...em32\ApplicationFrameHost.exe      N/A      |
|    0   N/A  N/A            9600    C+G   ...2txyewy\CrossDeviceResume.exe      N/A      |
|    0   N/A  N/A           10560    C+G   ...IA App\CEF\NVIDIA Overlay.exe      N/A      |
|    0   N/A  N/A           10776    C+G   ..._cw5n1h2txyewy\SearchHost.exe      N/A      |
|    0   N/A  N/A           10784    C+G   ...y\StartMenuExperienceHost.exe      N/A      |
|    0   N/A  N/A           11412    C+G   ...IA App\CEF\NVIDIA Overlay.exe      N/A      |
|    0   N/A  N/A           12984    C+G   ....0.4078.48\msedgewebview2.exe      N/A      |
|    0   N/A  N/A           13196    C+G   ...crosoft\OneDrive\OneDrive.exe      N/A      |
|    0   N/A  N/A           14200    C+G   ...avity IDE\Antigravity IDE.exe      N/A      |
|    0   N/A  N/A           15544    C+G   ...5n1h2txyewy\TextInputHost.exe      N/A      |
|    0   N/A  N/A           15796    C+G   ...em_tray\lghub_system_tray.exe      N/A      |
|    0   N/A  N/A           16696    C+G   ...iles\Riot Vanguard\vgtray.exe      N/A      |
|    0   N/A  N/A           16944    C+G   C:\Nexon\NexonPlug\NexonPlug.exe      N/A      |
|    0   N/A  N/A           18472    C+G   ...\cef.win64\steamwebhelper.exe      N/A      |
|    0   N/A  N/A           23900    C+G   ....0.4078.48\msedgewebview2.exe      N/A      |
|    0   N/A  N/A           24376    C+G   ...ekyb3d8bbwe\BingWallpaper.exe      N/A      |
|    0   N/A  N/A           25572    C+G   ...Chrome\Application\chrome.exe      N/A      |
|    0   N/A  N/A           26468    C+G   ...Chrome\Application\chrome.exe      N/A      |
|    0   N/A  N/A           26872    C+G   ...n1h2txyewy\CHXSmartScreen.exe      N/A      |
|    0   N/A  N/A           28664    C+G   ...avity IDE\Antigravity IDE.exe      N/A      |
|    0   N/A  N/A           31260    C+G   ...2p2nqsd0c76g0\app\ChatGPT.exe      N/A      |
|    0   N/A  N/A           31952    C+G   ...yb3d8bbwe\WindowsTerminal.exe      N/A      |
|    0   N/A  N/A           37772    C+G   ...t\Edge\Application\msedge.exe      N/A      |
+-----------------------------------------------------------------------------------------+
```

## CUDA toolkit (nvcc)
```
ERR: [WinError 2] 지정된 파일을 찾을 수 없습니다
```

## PyTorch
- torch: 2.11.0+cu128
- cuda_available: True
- device: NVIDIA GeForce RTX 5060
- device_count: 1
- total_vram_GiB: 7.96
- free_vram_GiB: 6.87
- capability: 12.0

## Blender
- Blender: **not found** on PATH or Program Files

## Notes
- Prefer Hunyuan3D-2mini + low_vram / flashvdm on ~8 GiB GPUs.
- Do not force unsupported CPU mesh generation that can hang the host.
