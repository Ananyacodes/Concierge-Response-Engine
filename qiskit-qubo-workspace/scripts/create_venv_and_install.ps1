Param(
  [string]$PythonExe = "python"
)

$Root = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $Root

Write-Host "Using Python executable: $PythonExe"

if (Test-Path ".venv") {
    Write-Host ".venv already exists. Using existing virtual environment."
} else {
    Write-Host "Creating virtual environment .venv..."
    & $PythonExe -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Failed to create virtualenv using $PythonExe"
        exit 1
    }
}

Write-Host "Upgrading pip inside the venv..."
& .\.venv\Scripts\python.exe -m pip install --upgrade pip

if (-not (Test-Path ".\requirements_noqiskit.txt")) {
    Write-Host "requirements_noqiskit.txt not found; creating a trimmed requirements file..."
    @"
numpy
scipy
networkx
pytest
pandas
scikit-learn
matplotlib
jupyter
"@ | Out-File -FilePath .\requirements_noqiskit.txt -Encoding utf8
}

Write-Host "Installing minimal requirements into the venv (no Qiskit)..."
& .\.venv\Scripts\python.exe -m pip install -r .\requirements_noqiskit.txt

Write-Host "Virtual environment setup complete. To activate it in PowerShell run:`n. .\.venv\Scripts\Activate.ps1`"
Write-Host "Then run tests with: python -m pytest -q" 
Write-Host "Virtual environment setup complete. To activate it in PowerShell run:"
Write-Host ". .\.venv\Scripts\Activate.ps1"
Write-Host "Then run tests with: python -m pytest -q"
