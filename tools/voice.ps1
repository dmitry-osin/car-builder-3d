# Run in PowerShell 7 from the project root. Only the prepared WAV files ship.
param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
$model = '.godot/v5_6_ru.pt'
if (!(Test-Path $model)) {
    New-Item -ItemType Directory -Force .godot | Out-Null
    Invoke-WebRequest 'https://models.silero.ai/models/tts/ru/v5_6_ru.pt' -OutFile $model
}
& $Python tools/voice.py
if ($LASTEXITCODE) { throw 'Voice preparation failed' }
