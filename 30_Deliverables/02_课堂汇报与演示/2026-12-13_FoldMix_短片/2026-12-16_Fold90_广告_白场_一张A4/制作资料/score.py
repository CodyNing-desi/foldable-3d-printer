"""《一张 A4》 · 30 s solo piano, 48 kHz stereo, 24 bit.
python score.py <03_配乐工程与采样.zip> <output-directory>
Python 3.9+, numpy, scipy, ffmpeg with AAC and ebur128.

Original performance map for Fold90. CC0 samples by Versilian Studios,
VSCO 2 CE / Keys / Upright Nr1, pp, RR1. Only UR1_*.wav are read.
https://github.com/sgossner/VSCO-2-CE/tree/master/Keys/Upright%20Nr1
"""
import argparse
import hashlib
import io
import math
from pathlib import Path
import re
import subprocess
import wave
from zipfile import ZipFile

import numpy as np
from scipy import signal

SR = 48_000
TOTAL = 30 * SR
SOURCE_SHA256 = "e89ce54efcdae6252d2195de9dfc72e5f5f9cccb0ce68846d35a5142ac675df2"

# Time in seconds, MIDI key, pedal / damper end (absolute sec), touch.
# The right hand folds E, C#, A into three successive registers.
RIGHT = [
    (0.175, 64, 2.84, 0.73), (1.286, 61, 3.39, 0.60), (2.224, 57, 4.25, 0.55),
    (4.284, 64, 6.64, 0.70), (5.359, 61, 6.75, 0.53), (6.478, 69, 8.51, 0.74),
    (8.741, 76, 10.52, 0.61), (10.438, 73, 12.46, 0.56),
    (12.411, 69, 13.55, 0.45), (13.432, 68, 14.13, 0.34),
    # The gantry pivots. A single descending phrase, broadening at its foot.
    (14.235, 73, 15.59, 0.77), (15.254, 71, 16.48, 0.59),
    (16.191, 69, 18.36, 0.71), (17.122, 64, 19.43, 0.57),
    (18.123, 61, 19.47, 0.47), (19.282, 57, 21.03, 0.46),
    (19.961, 61, 22.51, 0.47), (20.728, 64, 21.56, 0.53),
    (21.260, 66, 22.43, 0.55), (22.390, 64, 24.42, 0.44),
    # A4, E5, F#5. The last note is the third of the sustained D add9.
    (25.000, 69, 28.85, 0.64), (25.610, 76, 28.95, 0.57),
    (26.320, 78, 29.92, 0.69),
]
LEFT = [
    (2.119, 45, 4.44, 0.50), (2.168, 52, 4.38, 0.36),
    (4.178, 42, 6.57, 0.51), (4.251, 57, 6.59, 0.38),
    (6.339, 49, 8.56, 0.47), (6.401, 52, 8.63, 0.32),
    (8.457, 50, 12.55, 0.56), (8.541, 57, 12.49, 0.36),
    (12.290, 52, 14.28, 0.40), (12.364, 59, 14.23, 0.28),
    (14.064, 42, 16.44, 0.61), (14.160, 49, 16.41, 0.41),
    (16.108, 50, 19.53, 0.55), (16.151, 57, 19.41, 0.38),
    (19.179, 45, 22.52, 0.52), (19.230, 52, 22.44, 0.33),
    (22.290, 52, 24.56, 0.40), (22.356, 59, 24.52, 0.26),
    (24.768, 50, 29.95, 0.47), (24.876, 57, 29.90, 0.32),
]

# Small stereo arrival offsets (original 44.1 kHz samples). Align before
# transposition so that the upper keys survive a mono projector downmix.
KEYS = {43: ("G2", 11), 48: ("C3", -13), 55: ("G3", -30), 60: ("C4", -9),
        67: ("G4", 53), 72: ("C5", 45), 79: ("G5", 22)}


def load_keys(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Use the original R4C 03_配乐工程与采样.zip")
    keys = {}
    with ZipFile(path) as archive:
        for key, (name, lag) in KEYS.items():
            with wave.open(io.BytesIO(archive.read(f"UR1_{name}_pp_RR1.wav"))) as f:
                assert f.getparams()[:3] == (2, 2, 44100)
                x = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)
            x = x.astype(np.float64) / 32768
            n = len(x) - abs(lag)
            x = np.column_stack([x[max(0, lag):max(0, lag)+n, 0],
                                 x[max(0, -lag):max(0, -lag)+n, 1]])
            # Equalise the two close microphones before seating notes in stereo.
            x /= x[:22050].std(axis=0)
            onset = np.argmax(np.max(abs(x), axis=1) > 0.1 * np.max(abs(x)))
            keys[key] = x[max(0, onset - 150):]
    return keys


def play(keys, midi, seconds, touch):
    key = min(keys, key=lambda k: abs(midi - k))
    n = round(SR * seconds)
    ratio = 44100 / SR * 2 ** ((midi - key) / 12)
    # Polyphase resampling keeps pitch accurate without a large FIR.
    from fractions import Fraction
    q = Fraction(1 / ratio).limit_denominator(1024)
    x = signal.resample_poly(keys[key][:math.ceil(n * ratio) + 48],
                             q.numerator, q.denominator, axis=0)[:n]
    assert len(x) == n
    # Suppress source hum below the sounding string. Softer touches have
    # a rounder hammer attack and a darker spectrum.
    hz = 440 * 2 ** ((midi - 69) / 12)
    x = signal.sosfilt(signal.butter(3, [max(62, hz * 0.64), 2550 + touch * 3500],
                                     "bandpass", fs=SR, output="sos"), x, axis=0)
    t = np.arange(n) / SR
    attack = np.sin(np.minimum(t / (0.011 - 0.009 * touch), 1) * np.pi / 2)**2
    release = min(seconds * 0.41, 0.36 if seconds < 2.4 else 0.88)
    tail = np.sin(np.minimum(t[::-1] / release, 1) * np.pi / 2)**2
    pan = np.clip((midi - 60) / 88, -0.18, 0.18)
    # Leave the natural attack and sustain ratios intact within each note.
    level = x[:int(0.38 * SR)].std()
    return (x * np.sqrt([1 - pan, 1 + pan]) * (attack * tail)[:, None]
            * (touch / level) * (0.89 if midi > 70 else 1.0))


def room(dry):
    """Early reflections and a quiet, dark, diffuse tail, driven only by piano."""
    m = dry.mean(axis=1)
    stereo = dry.copy()
    for ms, left, right in [(12.7, 0.085, 0.022), (18.3, 0.03, 0.10),
                            (29.0, -0.055, 0.013), (36.1, 0.02, -0.047)]:
        n = round(ms * SR / 1000)
        stereo[n:] += m[:-n, None] * np.array([left, right])
    rng = np.random.default_rng(904)
    t = np.arange(2 * SR) / SR
    for channel in range(2):
        ir = rng.normal(size=len(t)) * np.exp(-t * 3.67) * np.minimum(t / 0.06, 1)
        ir = signal.sosfilt(signal.butter(2, [92, 4200], "bandpass", fs=SR,
                                         output="sos"), ir)
        ir[:round(0.026 * SR)] = 0
        wet = signal.oaconvolve(m, ir)[:TOTAL]
        stereo[:, channel] += wet * (0.17 * m.std() / wet.std())
    fade = round(SR * 0.54)
    stereo[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))[:, None] ** 2
    return stereo / np.max(abs(stereo)) * 0.7


def ff(*args, data=None):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *args],
                          input=data, check=True, stderr=subprocess.PIPE).stderr.decode(
                              "utf-8", errors="replace")


def meter(*source, data=None):
    out = ff(*source, "-af", "ebur128=peak=true:framelog=verbose", "-f", "null", "-",
             data=data)
    stats = out.rsplit("Summary:", 1)[1]
    loudness = float(re.search(r"I:\s*([-\d.]+) LUFS", stats)[1])
    peak = float(re.search(r"Peak:\s*([-\d.]+) dBFS", stats)[1])
    return loudness, peak


def master(x, dest):
    dest.mkdir(parents=True, exist_ok=True)
    wav = dest / "master.wav"
    aac = dest / "sound.m4a"
    raw = x.astype("<f4").tobytes()
    source = ["-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-"]
    target = -16.0
    gain = target - meter(*source, data=raw)[0]
    for _ in range(4):
        chain = (f"volume={gain:.4f}dB,aresample=192000,"
                 "alimiter=limit=0.65:attack=4:release=85:level=false:latency=true,"
                 f"aresample=48000,apad,atrim=end_sample={TOTAL}")
        ff(*source, "-af", chain, "-c:a", "pcm_s24le", wav, data=raw)
        ff("-i", wav, "-c:a", "aac", "-aac_coder", "fast", "-aac_ms", "0",
           "-aac_is", "0", "-b:a", "256k", "-ar", "48000", aac)
        loudness, peak = meter("-i", aac)
        print(f"AAC {loudness:.1f} LUFS, {peak:.1f} dBTP / gain {gain:.2f} dB")
        if abs(loudness - target) <= 0.15 and peak <= -2.4:
            return
        gain += target - loudness
    raise RuntimeError("Check final AAC loudness and peak")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sources = load_keys(args.samples)
    mix = np.zeros((TOTAL, 2))
    for start, key, end, velocity in sorted(LEFT + RIGHT):
        note = play(sources, key, end - start, velocity)
        i = round(start * SR)
        mix[i:i + len(note)] += note
    master(room(mix), args.output)
