"""Scrie bucla de ralanti a atlasului din înregistrarea unui 190 D cu patru cilindri: python tools/sunet.py înregistrare.mp3

Sursa: „diesel mercedes 190 D”, ninebilly, prin freesound_community pe Pixabay, licența Pixabay Content:
https://pixabay.com/sound-effects/city-diesel-mercedes-190-d-33940/
Licența nu permite redistribuirea înregistrării ca atare, deci originalul nu este în depozit; aici ajunge numai bucla prelucrată.

La ralanti (secundele 24,5–33,5) înregistrarea are 32 de aprinderi pe secundă și un tipar care se repetă la patru: motor de 2.0, la
circa 960 rot/min. Din cele patru bătăi, două alternative sunt mult mai tari. Puse câte cinci la rând, ar cădea la distanțe de două și
trei aprinderi, iar motorul ar părea că șchioapătă. De aceea bucla folosește numai bătăile tari, câte una pentru fiecare aprindere a
celor cinci cilindri, aliniate pe începutul loviturii și aduse aproape la același nivel. Nicio bătaie nu se repetă în buclă. La 750
rot/min, ritmul aprinderilor (31,25 pe secundă) este aproape cel din înregistrare, așa că sunetul este încetinit cu câteva procente.
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

RATE, FROM, TO = 24000, 24.5, 33.5
RPM, CYLINDERS, CYCLES = 750, 5, 24
FIRE = RATE * 120 // (RPM * CYLINDERS)   # eșantioane între două aprinderi: 768
FADE = 72                                # 3 ms
LEAD = 120                               # lovitura cade la 5 ms după începutul pasului
OUT = Path(__file__).parent / 'web/ui/ralanti.wav'


def band(x, low, high):
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(x) * ((f > low) & (f < high)), len(x))


def envelope(x):
    """Energia bătăilor, 1,5–9 kHz, netezită la 3 ms."""
    return np.convolve(np.abs(band(x, 1500, 9000)), np.hanning(72) / np.hanning(72).sum(), 'same')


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
    return [a + shift for a in starts], size, np.roll(model, -shift)


def main(source):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', source, '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, '<f4')[int(FROM * RATE):int(TO * RATE)].astype(float)
    env = envelope(x)
    starts, size, model = cycles(env)
    slot, speed = size // 4, size / 4 / FIRE
    # perechea de bătăi alternative cu lovitura cea mai tare
    peak = [model[n * slot:(n + 1) * slot].max() for n in range(4)]
    pair = (0, 2) if peak[0] + peak[2] > peak[1] + peak[3] else (1, 3)
    knocks = []
    for n in pair:
        shape = model[n * slot:(n + 1) * slot]
        lead = int(shape.argmax()) - LEAD  # toate loviturile ajung la același loc în pas
        shape = np.roll(model, -(n * slot + lead))[:slot]
        for a in starts:
            p = a + n * slot + lead
            if p < 3 * FADE or p + slot + 3 * FADE > len(x):
                continue
            p = max(range(p - 96, p + 97, 2), key=lambda k: np.corrcoef(shape, env[k:k + slot])[0, 1])
            body = np.sqrt((x[p:p + slot] ** 2).mean())
            knocks.append((p, np.sqrt(env[p:p + slot].max() * body), np.corrcoef(shape, env[p:p + slot])[0, 1], body))
    count = CYCLES * CYLINDERS
    assert len(knocks) >= count, len(knocks)
    knocks = sorted(knocks, key=lambda k: -k[2])[:count]
    level = np.median([k[1] for k in knocks])
    # ordine amestecată, aleasă dintre 4.000 ca diferențele rămase de volum să nu formeze un ritm al lor
    volume = np.array([[np.sqrt((b[k[0]:k[0] + slot] ** 2).mean()) / k[1] for k in knocks] for b in (band(x, 60, 400), band(x, 400, 1500))])
    volume = volume / volume.mean(1, keepdims=True) - 1
    rng = np.random.default_rng(602)
    order = min((rng.permutation(count) for _ in range(4000)), key=lambda o: np.abs(np.fft.rfft(volume[:, o])).max())
    loop = np.zeros(count * FIRE)
    ramp = np.sin(np.linspace(0, np.pi / 2, 2 * FADE))  # putere constantă: bucățile vecine nu seamănă între ele
    window = np.concatenate([ramp, np.ones(FIRE - 2 * FADE), ramp[::-1]])
    t = np.arange(-FADE, FIRE + FADE)
    for n in range(count):
        p, loud, *_ = knocks[order[n]]
        loop[(n * FIRE + t) % len(loop)] += np.interp(p + t * speed, np.arange(len(x)), x) * window * (level / loud) ** .85
    loop -= loop.mean()
    loop *= .8 / np.abs(loop).max()
    with wave.open(str(OUT), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
        f.writeframes((loop * 32767).round().astype('<i2').tobytes())
    print(f'{OUT.name}: {len(loop) / RATE:.2f} s, {CYCLES} cicluri, sursa la {RATE * 120 / size:.0f} rot/min, viteza x{speed:.3f}, bătăile {pair[0] + 1} și {pair[1] + 1} din patru, {OUT.stat().st_size // 1024} KB')


if __name__ == '__main__':
    main(sys.argv[1])
