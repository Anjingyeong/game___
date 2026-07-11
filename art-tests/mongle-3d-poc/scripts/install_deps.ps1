# Install Mongle 3D POC Python deps (venv + torch CUDA + Hunyuan3D hy3dgen)
$ErrorActionPreference = "Stop"
$Root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent  # repo root if scripts under art-tests/mongle-3d-poc/scripts
# Correct: POC root is parent of scripts
$Poc = Split-Path $PSScriptRoot -Parent
$Repo = Split-Path (Split-Path $Poc -Parent) -Parent
if (-not (Test-Path (Join-Path $Repo "tools\Hunyuan3D-2"))) {
  $Repo = (Resolve-Path (Join-Path $Poc "..\..\")).Path
}
$Venv = Join-Path $Poc ".venv"
$Hy = Join-Path $Repo "tools\Hunyuan3D-2"
$HfCache = Join-Path $Poc "hf-cache"

Write-Host "POC=$Poc"
Write-Host "Repo=$Repo"
Write-Host "Hunyuan=$Hy"

if (-not (Test-Path $Venv)) {
  py -3 -m venv $Venv
}
$py = Join-Path $Venv "Scripts\python.exe"
& $py -m pip install -U pip setuptools wheel

# CUDA torch — try cu128 then cu124
$env:PIP_DISABLE_PIP_VERSION_CHECK = "1"
try {
  & $py -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
} catch {
  & $py -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124
}

& $py -m pip install pillow trimesh numpy tqdm omegaconf einops opencv-python-headless rembg onnxruntime transformers accelerate diffusers

# Install Hunyuan package in editable mode (may need extra deps)
if (Test-Path (Join-Path $Hy "setup.py")) {
  Push-Location $Hy
  try {
    & $py -m pip install -e . --no-build-isolation 2>&1
  } catch {
    Write-Host "editable install failed, trying requirements subset"
    & $py -m pip install -r requirements.txt 2>&1
    & $py -m pip install -e . 2>&1
  }
  Pop-Location
}

New-Item -ItemType Directory -Force -Path $HfCache | Out-Null
& $py -c "import torch; print('torch', torch.__version__, 'cuda', torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'no-gpu')"
Write-Host "DONE install"
