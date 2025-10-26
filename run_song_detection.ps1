Set-Location $PSScriptRoot
Write-Host "Installing dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt

Write-Host ""
Write-Host "Starting Song Detection App..." -ForegroundColor Green
Write-Host "Open your browser to http://localhost:5000" -ForegroundColor Yellow
Write-Host ""

python app.py
