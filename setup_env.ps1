# ============================================================
# 串流器 Anaconda 环境安装脚本
# 用法: powershell -ExecutionPolicy Bypass -File setup_env.ps1
# ============================================================
$ErrorActionPreference = "Stop"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  串流器 - Anaconda 环境安装" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# 1. 检测 conda 是否可用
$conda = Get-Command conda -ErrorAction SilentlyContinue
if (-not $conda) {
    Write-Host "[错误] 未找到 conda 命令，请先安装 Anaconda/Miniconda" -ForegroundColor Red
    exit 1
}
Write-Host "[✓] 检测到 conda: $($conda.Source)" -ForegroundColor Green

# 2. 检查当前 conda 环境 (不强制创建新环境, 用 base 也可以)
$envName = "lan-sync"
$existing = conda env list 2>$null | Select-String $envName
if ($existing) {
    Write-Host "[i] 环境 '$envName' 已存在，使用现有环境" -ForegroundColor Yellow
} else {
    Write-Host "[*] 创建 conda 环境 '$envName' (Python 3.13)..." -ForegroundColor Cyan
    conda create -n $envName python=3.13 -y
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[错误] 创建环境失败" -ForegroundColor Red
        exit 1
    }
    Write-Host "[✓] 环境创建成功" -ForegroundColor Green
}

# 3. 获取 Python 路径
$pythonPath = & conda run -n $envName where python 2>$null
if (-not $pythonPath) {
    # fallback
    $pythonPath = "$env:USERPROFILE\anaconda3\envs\$envName\python.exe"
}
Write-Host "[*] Python 路径: $pythonPath" -ForegroundColor Cyan

# 4. 安装 pip 依赖
$reqFile = Join-Path $PSScriptRoot "requirements.txt"
if (Test-Path -LiteralPath $reqFile) {
    Write-Host "[*] 从 requirements.txt 安装依赖..." -ForegroundColor Cyan
    conda run -n $envName pip install -r $reqFile
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[错误] pip 安装失败" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "[*] requirements.txt 未找到，直接安装..." -ForegroundColor Yellow
    conda run -n $envName pip install aiohttp watchdog
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[错误] pip 安装失败" -ForegroundColor Red
        exit 1
    }
}

# 5. 验证安装
Write-Host ""
Write-Host "[*] 验证安装..." -ForegroundColor Cyan
conda run -n $envName python -c "import aiohttp; print('  aiohttp', aiohttp.__version__)"
conda run -n $envName python -c "import watchdog; print('  watchdog', watchdog.version.VERSION_STRING)"
conda run -n $envName python -c "import aiohttp, asyncio, json, socket, hashlib, base64, pathlib; print('  [✓] 所有内置模块正常')"

Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
Write-Host "  安装完成!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""
Write-Host "启动串流器:" -ForegroundColor Cyan
Write-Host "  conda activate $envName" -ForegroundColor White
Write-Host "  python sync_server.py" -ForegroundColor White
Write-Host ""
Write-Host "或直接 (免激活):" -ForegroundColor Cyan
Write-Host "  conda run -n $envName python sync_server.py" -ForegroundColor White
Write-Host ""
