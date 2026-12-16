"""Generate Russian workshop clips locally with Silero TTS v5.6 (see README)."""
import hashlib
import json
from pathlib import Path
import re
import wave

import numpy as np
import torch

MODEL = Path(".godot/v5_6_ru.pt")
SHA256 = "04cc9b1d08ce38bcaa9d02c488d80d3e6806d17f7eaa7c95982f36a3cbf50b2e"
RATE = 24000
# A plus marks the stressed vowel. Preserve the catalogue's spelling in filenames.
READINGS = {
    "Валец": "В+алец",
    "Окна": "+окна",
    "Отсеки": "Отс+еки",
    # Lengthen the initial hiss before /t/ so it survives the attack.
    "Стрела": "Сстрел+а",
    "Стабилизаторы": "Сстабилиз+аторы",
    "Полозья": "Пол+озья",
    "Скрепер": "Скр+епер",
    "Вилы": "В+илы",
    "Шатуны": "Шатун+ы",
    "Рули глубины": "Рул+и глубин+ы",
    "Мотовило": "Мотов+ило",
    "Жатка": "Ж+атка",
    "Отвал": "Отв+ал",
    "Сиденья": "Сид+енья",
    "Антикрылья": "Антикр+ылья",
    "Опоры барабана": "Оп+оры бараб+ана",
    "Выгрузная труба": "Выгрузн+ая труб+а",
}
# Existing resource keys map to two separately directed takes and a pause in ms.
# Asterisks mark the focus word for the expressive model.
CHEERS = {
    "Молодец!": ("Ур+аа!", 140, "Ты *молод+ец*!"),
    "Отличная работа!": ("Вот это да!", 150, "*Отл+ичная* работа!"),
    "Как здорово получилось!": ("Ух ты!", 115, "Как *зд+орово* получилось!"),
    "Всё готово! Так держать!": ("*Всё* готово!", 165, "Так держ+ать!"),
    "Прекрасно!": ("*Прекр+асно*!", 135, "Ты просто *с+упер*!"),
    "Ура! Вся коллекция собрана!": ("Ур+аа!", 180, "*Вся* коллекция с+обрана!"),
}


def take(model, text):
    # Stable takes across catalog additions and reordering.
    torch.manual_seed(int.from_bytes(hashlib.sha256(text.encode()).digest()[:4], "big"))
    x = model.apply_tts(text=text, speaker="kseniya", sample_rate=RATE, intensity=3).numpy()
    active = np.flatnonzero(abs(x) > .002)
    if not active.size or not np.isfinite(x).all():
        raise ValueError(text)
    start, end = active[0], active[-1] + 1
    rms = np.sqrt(np.mean(x[start:end] ** 2))
    x = x[max(0, start - RATE // 32):end + RATE // 16]
    x = x * min(.119 / rms, .89 / np.max(abs(x)))
    ramp = np.linspace(0, 1, RATE // 250)
    x[:len(ramp)] *= ramp
    x[-len(ramp):] *= ramp[::-1]
    return x


def clip(model, label):
    if label in CHEERS:
        first, gap, last = CHEERS[label]
        return np.concatenate((take(model, first), np.zeros(RATE * gap // 1000), take(model, last)))
    return take(model, READINGS.get(label, label) + ".")


def main():
    # Torch package loading executes Python code. Only load the pinned upstream file.
    with MODEL.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != SHA256:
            raise ValueError("Unexpected Silero model checksum")
    torch.set_num_threads(4)
    model = torch.package.PackageImporter(str(MODEL)).load_pickle("tts_models", "model")
    catalog = json.loads(Path("Art/catalog.json").read_text(encoding="utf-8-sig"))
    labels = {p["Name"] for v in catalog for p in [v, *v["Parts"]]}
    clips = {}
    for label in sorted(labels | CHEERS.keys()):
        if not re.fullmatch(r"[а-яёА-ЯЁ !-]+", label):
            raise ValueError(label)
        samples = clip(model, label)
        if not RATE // 5 < len(samples) < RATE * 5:
            raise ValueError(label)
        clips[label] = (samples * 32767).round().astype("<i2").tobytes()

    out = Path("Audio/ru")
    out.mkdir(parents=True, exist_ok=True)
    for label, pcm in clips.items():
        with wave.open(str(out / (label + ".wav")), "wb") as dst:
            dst.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            dst.writeframes(pcm)
    print(f"Prepared {len(labels)} labels and {len(CHEERS)} cheers")


if __name__ == "__main__":
    main()
