# Run from the project root with PowerShell 7 and a Russian SAPI voice.
$ErrorActionPreference = 'Stop'
$catalog = Get-Content Art/catalog.json -Raw | ConvertFrom-Json
$cheers = @('Молодец!', 'Отличная работа!', 'Как здорово получилось!',
    'Всё готово! Так держать!', 'Прекрасно!', 'Ура! Вся коллекция собрана!')
$labels = @($catalog.Name + $catalog.Parts.Name + $cheers | Sort-Object -Unique)
$raw = New-Item -ItemType Directory -Force .godot/speech
$speaker = New-Object -ComObject SAPI.SpVoice
$speaker.Voice = $speaker.GetVoices('Language=419').Item(0)
$speaker.Voice.GetDescription()
$speaker.Rate = -1
# Irina's pronunciation hints only. File names always match the printed labels.
$spoken = @{
    'Скрепер' = 'Скреппер'
    'Полозья' = 'полОзья'
    'Всё готово! Так держать!' = 'Всё готово, так держать!'
    'Ура! Вся коллекция собрана!' = 'Ура, вся коллекция собрана!'
}
foreach ($label in $labels) {
    if ($label -notmatch '^[а-яёА-ЯЁ][а-яёА-ЯЁ !-]*$') { throw "Invalid label $label" }
    $stream = New-Object -ComObject SAPI.SpFileStream
    $stream.Format.Type = 22 # 22.05 kHz, mono, signed 16-bit
    $stream.Open((Join-Path $raw "$label.wav"), 3, $false)
    try {
        $speaker.AudioOutputStream = $stream
        $pitch = if ($cheers -contains $label) { 3 } else { 1 }
        $text = $spoken[$label] ?? $label
        $null = $speaker.Speak("<pitch absmiddle='$pitch'>$text</pitch>", 8)
    } finally {
        $stream.Close()
    }
}
$labels | ConvertTo-Json | Set-Content .godot/speech/labels.json -Encoding utf8NoBOM
python tools/voice.py
if ($LASTEXITCODE) { throw 'Voice preparation failed' }
