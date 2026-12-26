"""Scrie bucla de ralanti a atlasului din înregistrarea unui 190 D cu patru cilindri: python tools/sunet.py înregistrare.mp3

Sursa: „diesel mercedes 190 D”, ninebilly, prin freesound_community pe Pixabay, licența Pixabay Content:
https://pixabay.com/sound-effects/city-diesel-mercedes-190-d-33940/
Licența nu permite redistribuirea înregistrării ca atare, deci originalul nu este în depozit; aici ajunge numai bucla prelucrată.

La ralanti (secundele 24,5–33,5) înregistrarea are 32 de aprinderi pe secundă și un tipar care se repetă la patru: motor de 2.0, la
circa 960 rot/min. Motorul OM602 are cinci cilindri. Fiecare ciclu al buclei ia cinci aprinderi la rând din înregistrare, iar ciclul
următor pornește iar de la primul cilindru, deci tiparul se repetă la cinci. La 750 rot/min, ritmul aprinderilor este aproape același
(31,25 pe secundă), așa că sunetul este încetinit cu numai câteva procente.
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

RATE, FROM, TO = 24000, 24.5, 33.5
RPM, CYLINDERS, CYCLES = 750, 5, 24
FIRE = RATE * 120 // (RPM * CYLINDERS)   # eșantioane între două aprinderi: 768
FADE = 144                               # 6 ms
OUT = Path(__file__).parent / 'web/ui/ralanti.wav'


def envelope(x):
    """Energia bătăilor, 1,5–9 kHz, netezită la 3 ms."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    high = np.fft.irfft(np.fft.rfft(x) * ((f > 1500) & (f < 9000)), len(x))
    return np.convolve(np.abs(high), np.hanning(72) / np.hanning(72).sum(), 'same')


def cycles(e):
    """Începutul fiecărui ciclu de patru aprinderi, urmărit prin corelație, fiindcă turația variază puțin."""
    centred = e - e.mean()
    lags = range(int(.11 * RATE), int(.14 * RATE))
    size = max(lags, key=lambda k: centred[:-k] @ centred[k:])
    model = e[:size]
    for _ in range(3):
        starts, p = [], 0
        while p + size + 100 < len(e):
            near = range(max(0, p - 72), p + 73, 4)
            p = max(near, key=lambda a: np.corrcoef(model, e[a:a + size])[0, 1])
            starts.append(p)
            p += size
        model = np.mean([e[a:a + size] for a in starts], 0)
    # ciclul începe chiar înaintea unei bătăi: decalajul cu cele mai puternice patru creșteri
    rise = np.roll(model, -96) - model
    fire = size // 4
    shift = max(range(fire), key=lambda a: sum(rise[(a + n * fire) % size] for n in range(4)))
    return [a + shift for a in starts], size


def main(source):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', source, '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, '<f4')[int(FROM * RATE):int(TO * RATE)].astype(float)
    starts, size = cycles(envelope(x))
    take, give = size / 4 * CYLINDERS, FIRE * CYLINDERS
    usable = [a for a in starts if a > FADE * 2 and a + take + FADE * 2 < len(x)]
    # cicluri depărtate între ele, ca urechea să nu prindă aceeași bucată de două ori la rând
    order = [usable[n * 11 % len(usable)] for n in range(CYCLES)]
    assert len(set(order)) == CYCLES
    loop = np.zeros(CYCLES * give)
    ramp = np.sin(np.linspace(0, np.pi / 2, 2 * FADE)) ** 2
    window = np.concatenate([ramp, np.ones(give - 2 * FADE), ramp[::-1]])
    for n, a in enumerate(order):
        t = np.arange(-FADE, give + FADE)
        piece = np.interp(a + t * take / give, np.arange(len(x)), x)
        loop[(n * give + t) % len(loop)] += piece * window
    loop -= loop.mean()
    loop *= .8 / np.abs(loop).max()
    with wave.open(str(OUT), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
        f.writeframes((loop * 32767).round().astype('<i2').tobytes())
    print(f'{OUT.name}: {len(loop) / RATE:.2f} s, {CYCLES} cicluri, sursa la {RATE * 120 / size:.0f} rot/min, viteza x{take / give:.3f}, {OUT.stat().st_size // 1024} KB')


if __name__ == '__main__':
    main(sys.argv[1])
