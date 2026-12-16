"""Two original 4/4 scores. Render offline using only the Python standard library."""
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

# Bass root, fifth and a close-position voicing for each chord.
CHORDS = {
    "C": (36, 43, (55,60,64)), "G": (43, 38, (55,59,62)),
    "Am": (45, 40, (57,60,64)), "F": (41, 36, (57,60,65)),
    "Dm": (38, 45, (57,62,65)), "Em": (40, 47, (55,59,64)),
}
# Eight slots in every bar. Adjacent dashes lengthen the preceding note.
# Lowercase notes are in the next octave.
NOTES = {n: 60+d for n,d in zip("CDEFGABcde", (0,2,4,5,7,9,11,12,14,16))}

# A rising question and a descending answer, played on soft electric piano.
GARAGE = [
    ("C",  "E-G-c---"), ("G",  "B-A-G---"),
    ("Am", "E-A-c-A-"), ("F",  "A-G-F---"),
    ("C",  "E-G-c---"), ("Dm", "d-c-A-F-"),
    ("G",  "G-A-B-D-"), ("C",  "E---C---"),
]
GARDEN = [
    ("F",  "A---c-A-"), ("C",  "G---E---"),
    ("Dm", "F-A-d-c-"), ("G",  "B---G---"),
    ("F",  "A---c-A-"), ("Em", "G-B-e-d-"),
    ("Dm", "c-A-F-A-"), ("G",  "G-------"),
]
# A shorter, more percussive phrase with an answering high register.
WHEELS = [
    ("C",  "G-G-EGc-"), ("C", "G-G-E---"),
    ("F",  "A-A-FAc-"), ("F",  "A-G-F---"),
    ("Am", "E-E-G-A-"), ("Dm", "F-F-A-d-"),
    ("G",  "B-AGD-G-"), ("C",  "E-D-C---"),
]
BRIDGE = [
    ("Am", "c-A-E-A-"), ("Em", "B-G-E-G-"),
    ("F",  "A-G-F-A-"), ("C",  "G-E-C---"),
    ("Am", "c-A-E-A-"), ("Em", "B-G-E-G-"),
    ("Dm", "F-F-A-c-"), ("G",  "B-A-G---"),
]


@lru_cache(None)
def voice(kind, pitch, duration):
    freq = 440 * 2 ** ((pitch-69)/12)
    noise = random.Random(913+pitch)
    prev = smooth = 0.
    data = array.array("f")
    release = {"keys":.27, "pluck":.15, "pad":.3}.get(kind,.06)
    for n in range(round(RATE*(duration+release))):
        t = n/RATE
        a = TAU*freq*t
        if kind == "keys":
            # A rounded tine attack above a slowly decaying fundamental.
            y = (math.sin(a+.53*math.sin(2*a)*math.exp(-9*t))
                 + .2*math.sin(a*2.002)*math.exp(-4*t)
                 + .055*math.sin(a*5.01)*math.exp(-11*t))*math.exp(-1.75*t)
        elif kind == "pluck":
            y = (math.sin(a)+.32*math.sin(2*a)*math.exp(-6*t)
                 + .18*math.sin(3.008*a)*math.exp(-10*t)
                 + .07*math.sin(5*a)*math.exp(-18*t))*math.exp(-3.2*t)
        elif kind == "guitar":
            y = (.64*math.sin(a)+.36*math.sin(a*1.003)
                 + .35*math.sin(a*2)+.18*math.sin(a*3)+.09*math.sin(a*4))*math.exp(-8*t)
        elif kind == "pad":
            y = (.5*math.sin(a*.997)+.5*math.sin(a*1.003))*min(1,t*6)
        elif kind == "bass":
            y = (math.sin(a)+.42*math.sin(2*a)+.16*math.sin(3*a))*math.exp(-2.2*t)
        elif kind == "kick":
            y = math.sin(TAU*(62*t+1.6*(1-math.exp(-45*t))))*math.exp(-16*t)
        else:
            x = noise.uniform(-1,1)
            smooth += .39*(x-smooth)
            if kind == "brush":
                y = (.74*smooth + .26*math.sin(TAU*205*t)*math.exp(-24*t))*math.exp(-21*t)
            else:
                y = (x-prev)*.55*math.exp(-34*t)
            prev = x
        env = min(1,t*260)*max(0,1-max(0,t-duration)/release)**2
        data.append(y*env)
    return data


def write(name, main, middle, bpm, shift):
    play = name == "build"
    beat = RATE*60/bpm
    bars = main+main+middle+main
    size = round(len(bars)*4*beat)
    track = array.array("f",[0])*size

    def mix(kind, start, pitch, length, volume):
        sample = voice(kind, pitch+shift, round(length*60/bpm,4))
        pos = round(start*beat)
        for i, value in enumerate(sample):
            index = (pos+i) % size
            track[index] += value*volume

    for bar, (key, phrase) in enumerate(bars):
        assert len(phrase)==8
        root, fifth, triad = CHORDS[key]
        start = bar*4
        # The same bass/drum pattern under every phrase, including the bridge.
        for beat_index in range(4):
            time = start+beat_index
            if beat_index%2==0:
                mix("kick",time,0,.4,.32 if play else .26)
                mix("bass",time,root if beat_index==0 else fifth,1.27,.26)
            else:
                mix("brush",time,0,.32,.30 if play else .21)
            mix("hat",time,0,.16,.026)
            mix("hat",time+.5,1,.16,.042 if play else .032)
            for i, pitch in enumerate(triad):
                mix("guitar",time+i*.012,pitch,.40,.093 if beat_index%2 else .044)
        for pitch in triad:
            mix("pad",start,pitch,3.8,.031)
        for slot, note in enumerate(phrase):
            if note=="-":
                continue
            count = 1
            while slot+count<8 and phrase[slot+count]=="-":
                count += 1
            pos = start+slot*.5
            duration = count*.43
            volume = .205 if slot%2==0 else .155
            mix("pluck" if play else "keys",pos,NOTES[note],duration,volume)
            if bar//8 in (1,3) and slot%2==0:
                mix("keys",pos,NOTES[note]+12,.35,.045)

    # Circular early reflections keep the loop seam and the downbeat intact.
    for delay, weight in ((.043,.084),(.079,.063),(.121,.048),(.177,.037)):
        offset = round(RATE*delay)
        for i in range(size):
            track[i] += track[i-offset]*weight
    gain = .78*32767/max(map(abs,track))
    samples = array.array("h",(round(s*gain) for s in track))
    if sys.byteorder == "big":
        samples.byteswap()
    with wave.open(str(OUT/(name+".wav")), "wb") as file:
        file.setparams((1,2,RATE,size,"NONE",""))
        file.writeframes(samples.tobytes())
    print(name,bpm,"BPM",len(bars),"bars",round(size/RATE,2),"seconds")


write("menu",GARAGE,GARDEN,96,2)
write("build",WHEELS,BRIDGE,112,5)
