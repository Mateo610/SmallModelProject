# Optional (T23): check the finished model on a real 8 GB card. Downloads the ready-made llama.cpp build, sets up Python and gets a test model.
# From the repo folder:  powershell -ExecutionPolicy Bypass -File scripts\setup_windows.ps1
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
Set-Location (Join-Path $PSScriptRoot "..")
$tag = ((Get-Content config.env | Where-Object { $_ -match "^LLAMA_TAG=" }) -split "=")[1].Trim()

function Check($what) { if ($LASTEXITCODE -ne 0) { throw "$what failed" } }

nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
Check "nvidia-smi (is the NVIDIA driver installed?)"

if (-not (Get-ChildItem tools\llama -Recurse -Filter llama-server.exe -ErrorAction SilentlyContinue)) {
    New-Item -ItemType Directory -Force tools\llama | Out-Null
    $base = "https://github.com/ggml-org/llama.cpp/releases/download/$tag"
    foreach ($zip in "llama-$tag-bin-win-cuda-12.4-x64.zip", "cudart-llama-bin-win-cuda-12.4-x64.zip") {
        Write-Host "Downloading $zip"
        Invoke-WebRequest "$base/$zip" -OutFile "tools\$zip"
        Expand-Archive "tools\$zip" -DestinationPath tools\llama -Force
        Remove-Item "tools\$zip"
    }
}
if (-not (Test-Path .venv)) { py -3 -m venv .venv; Check "Creating the Python environment" }
.venv\Scripts\python.exe -m pip install -q -r requirements.txt
Check "Installing Python packages"
.venv\Scripts\hf.exe download IFM/K2-Horizon-3.7B-GGUF K2-Horizon-4B-Q4_K_M.gguf --local-dir models\ifm
Check "Downloading the model"

$server = (Get-ChildItem tools\llama -Recurse -Filter llama-server.exe | Select-Object -First 1).FullName
Write-Host "Done. Test it with:"
Write-Host ".venv\Scripts\python.exe eval\bench.py --server `"$server`" --model models\ifm\K2-Horizon-4B-Q4_K_M.gguf --ctx 8192 --machine win3070ti"
