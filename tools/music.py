"""Render two original seamless instrumental loops. Only the Python standard library is needed."""
import array
import math
import random
import sys
import wave
from functools import lru_cache
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "Audio"
RATE = 22050
TAU = math.tau
OUT.mkdir(exist_ok=True)

# Root, third, fifth, colour tone. Pitch numbers are MIDI notes.
CHORDS = {
    "C": (48, 52, 55, 62), "G": (43, 47, 50, 57),
    "a": (45, 48, 52, 55), "F": (41, 45, 48, 55),
    "d": (50, 53, 57, 60), "e": (52, 55, 59, 62),
}
# Two eighth notes per beat. Dashes leave room for the previous notes to ring.
MENU = [
    ("C","E-G-A-G-"), ("G","D--E-G--"), ("a","C-EDC-A-"), ("F","F--A----"),
    ("C","G-ECG-E-"), ("d","F-A--GF-"), ("G","D-GB-A-G"), ("C","E--D-C--"),
    ("F","A--Gc-A-"), ("e","G-E---D-"), ("d","F--ED-F-"), ("G","G---B-A-"),
    ("a","c-AGE-C-"), ("F","F--AG-F-"), ("G","D-GB--D-"), ("C","C-------"),
]
ROUND = [
    ("C","--EG--A-"), ("a","G--EC---"), ("F","--CF--A-"), ("G","G--D----"),
    ("C","E---G-ED"), ("e","B---G-E-"), ("F","A-G-F--A"), ("G","G-------"),
    ("a","----C-E-"), ("e","--B-G---"), ("F","----A-G-"), ("C","E-C-----"),
    ("d","--DF--A-"), ("a","--EC--A-"), ("F","F-G--A--"), ("G","G---D---"),
    ("C","--GE--C-"), ("G","D---G--B"), ("a","c-A-E---"), ("F","F--AG---"),
    ("d","D-F-A--G"), ("e","E-G-B--G"), ("F","A---G-F-"), ("G","D-------"),
]
PITCH = dict(zip("CDEFGABc", [72,74,76,77,79,81,83,84]))


@lru_cache(None)
def voice(kind, pitch):
    freq = 440 * 2 ** ((pitch - 69) / 12)
    length = dict(bell=1.2, wood=.63, string=.82, bass=.65, tick=.12, kick=.22)[kind]
    noise = random.Random(pitch)
    prev = 0
    data = array.array("f")
    for n in range(int(RATE * length)):
        t = n / RATE
        a = TAU * freq * t
        if kind == "bell":
            y = (math.sin(a) + .28*math.sin(2.005*a)*math.exp(-5*t) +
                 .13*math.sin(3.97*a)*math.exp(-15*t)) * math.exp(-4.3*t)
        elif kind == "wood":
            y = (math.sin(a) + .33*math.sin(3.01*a)*math.exp(-14*t)) * math.exp(-8*t)
        elif kind == "string":
            y = (.62*math.sin(a) + .38*math.sin(a*1.005) +
                 .23*math.sin(2*a) + .08*math.sin(3*a)) * math.exp(-6*t)
        elif kind == "bass":
            y = (math.sin(a) + .31*math.sin(a*2)) * math.exp(-5.4*t)
        elif kind == "kick":
            y = math.sin(TAU*(60*t + 1.65*(1-math.exp(-45*t)))) * math.exp(-21*t)
        else:
            value = noise.uniform(-1,1)
            y = (value-prev)*math.exp(-38*t)
            prev = value
        data.append(y * min(1,t*200,(length-t)*45))
    return data


def write(name, bars, bpm, shift, play):
    beat = RATE * 60 / bpm
    track = array.array("f", [0]) * round(len(bars) * 4 * beat)

    def mix(kind, start, pitch, volume):
        sample = voice(kind, pitch+shift)
        pos = round(start * beat)
        for i, value in enumerate(sample):
            index = (pos+i) % len(track)
            track[index] += value * volume

    rng = random.Random(80)
    for bar, (key, melody) in enumerate(bars):
        chord = CHORDS[key]
        for i, char in enumerate(melody):
            swing = (.035 if play else .09) if i % 2 else 0
            start = bar*4 + i*.5 + swing
            if char != "-":
                mix("wood" if play else "bell", start, PITCH[char]-12, .195+rng.random()*.045)
                mix("bell", start+.75, PITCH[char]-12, .028)
            if i in (0,4):
                mix("bass", start, chord[0 if i==0 else 2]-12, .21)
            if i in ([1,3,6] if play else [2,6]):
                for j, p in enumerate(chord[1:]):
                    mix("string", start+j*.023, p+12, .068)
            if play and i in (0,5):
                mix("kick", start, 30, .11)
            if play or i in (3,7):
                mix("tick", start, 80+i, .031 if i%2 else .014)
            if play and bar%8 in (2,3,6,7) and i in (2,7):
                mix("bell", start, chord[2]+24, .047)

    gain = .66 * 32767 / max(map(abs,track))
    samples = array.array("h", (round(s*gain) for s in track))
    if sys.byteorder == "big":
        samples.byteswap()
    with wave.open(str(OUT/(name+".wav")), "wb") as file:
        file.setparams((1,2,RATE,len(track),"NONE",""))
        file.writeframes(samples.tobytes())
    print(name,len(samples)/RATE,"seconds",len(samples),"samples")


write("menu",MENU,96,0,False)
write("build",ROUND,108,5,True)
