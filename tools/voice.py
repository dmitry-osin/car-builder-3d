"""Trim SAPI pauses, fade the joins and match speech volume without clipping."""
from array import array
import json
from math import sqrt
from pathlib import Path
import wave

raw = Path(".godot/speech")
out = Path("Audio/ru")
out.mkdir(parents=True, exist_ok=True)
labels = json.loads((raw / "labels.json").read_text(encoding="utf-8"))
for label in labels:
    name = label + ".wav"
    with wave.open(str(raw / name)) as src:
        rate = src.getframerate()
        if (rate, src.getsampwidth(), src.getnchannels()) != (22050, 2, 1):
            raise ValueError(name)
        samples = array("h", src.readframes(src.getnframes()))
    start = next(i for i, x in enumerate(samples) if abs(x) > 90)
    end = len(samples) - next(i for i, x in enumerate(reversed(samples)) if abs(x) > 90)
    if not rate // 5 < end - start < 6 * rate:
        raise ValueError(name)
    rms = sqrt(sum(x*x for x in samples[start:end]) / (end - start))
    samples = samples[max(0, start - rate // 40):end + rate // 12]
    gain = min(3900 / rms, 28500 / max(map(abs, samples)))
    fade = rate // 200
    with wave.open(str(out / name), "wb") as dst:
        dst.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        dst.writeframes(array("h", (round(x * gain * min(i, len(samples)-1-i, fade) / fade)
                                    for i, x in enumerate(samples))).tobytes())
print(f"Prepared {len(labels)} clips")
