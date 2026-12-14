# Start the whole demo on this laptop, without Docker.
#
#   .\scripts\start_demo.ps1            keep existing data
#   .\scripts\start_demo.ps1 -Reset     fresh demo: history loaded, three PDFs left to upload live
#
# Press Ctrl+C to stop. To share it with phones, run `ngrok http 3000` in a second terminal.

param([switch]$Reset)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$python = Join-Path $root 'api\.venv\Scripts\python.exe'

foreach ($port in 3000, 8000) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
        Write-Host "Port $port is already in use. Close the other Vestiq window first." -ForegroundColor Red
        exit 1
    }
}

Push-Location (Join-Path $root 'web')
try {
    if (-not (Test-Path 'node_modules')) { npm install }
    Write-Host 'Building the web app...'
    npm run build
    if ($LASTEXITCODE -ne 0) { throw 'The web build failed.' }

    $apiArgs = @('-m', 'app.local')
    if ($Reset) { $apiArgs += '--reset' }
    $api = Start-Process $python -ArgumentList $apiArgs -WorkingDirectory (Join-Path $root 'api') -NoNewWindow -PassThru
    try {
        npm start
    }
    finally {
        # /T also stops the Python process that the virtual environment launcher started
        taskkill /PID $api.Id /T /F | Out-Null
    }
}
finally {
    Pop-Location
}
