"""Scrie buclele motorului turat din aceeași înregistrare a unui 190 D ca ralantiul: python tools/turatii.py înregistrare.mp3

Sursa: „diesel mercedes 190 D.wav”, ninebilly, Freesound 173011, licența CC0: https://freesound.org/people/ninebilly/sounds/173011/
S-a folosit varianta de ascultare (previews/173/173011_773642-hq.mp3); decupajul de pe Pixabay are alte secunde.

Între secundele 6 și 38 motorul este turat de mai multe ori, de la circa 32 până la 105 aprinderi pe secundă. Aici se urmărește
ritmul aprinderilor, apoi bucăți întregi de circa jumătate de secundă, din locuri diferite, sunt aduse la același ritm și legate
unde se potrivesc. Rămân neregularitățile motorului adevărat; nicio aprindere nu este repetată la fel de la una la alta.

La cinci cilindri, 105 aprinderi pe secundă înseamnă 2.500 rot/min. Ultimele două bucle, 3.349 și 4.608 rot/min, sunt cele mai
rapide turări redate și mai repede, cu timbrul readus la cel înregistrat. Motorul are patru cilindri, nu cinci.
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

RATE, FINE = 24000, 48000
STEPS = [576, 432, 320, 250, 172, 125]                    # eșantioane între două aprinderi; la fel în tools/web/ui/revs.js
SECONDS, PIECE, JOIN = 6, .5, .06                         # lungimea buclei, cea mai mare a unei bucăți și a legăturii, în secunde
SPANS = [(6.9, 14.6), (15.3, 26.5), (34.9, 38.6)]         # unde este turat motorul
OUT = Path(__file__).parent / 'web/ui/turatii.wav'


def track(x):
    """Aprinderile pe secundă, urmărite pe armonice, fără salturi."""
    d = x[:len(x) // 48 * 48].reshape(-1, 48).mean(1)     # 1 kHz
    size, hop, n = 300, 10, 8192
    s = np.array([np.abs(np.fft.rfft(d[a:a + size] * np.hanning(size), n)) for a in range(0, len(d) - size, hop)])
    s = np.log(s + s.mean() * .05)
    f, c = np.arange(s.shape[1]) * 1000 / n, np.arange(28, 112, .25)
    score = [np.mean([np.interp(c * h, f, r) for h in (1, 2, 3, 4)], 0) - .7 * np.mean([np.interp(c * (h + .5), f, r) for h in (0, 1, 2)], 0) for r in s]
    best, back, reach = score[0], [], 5
    for r in score[1:]:
        moves = np.full((2 * reach + 1, len(c)), -1e9)
        for k in range(-reach, reach + 1):
            a, b = max(0, k), len(c) + min(0, k)
            moves[k + reach, a:b] = best[a - k:b - k] - .03 * abs(k)
        pick = moves.argmax(0)
        back.append(pick - reach)
        best = moves.max(0) + r
    path = [int(best.argmax())]
    for b in back[::-1]:
        path.append(path[-1] - b[path[-1]])
    g = np.exp(-.5 * (np.arange(-15, 16) / 5) ** 2)
    f0 = np.convolve(np.pad(c[path[::-1]], 15, 'edge'), g / g.sum(), 'valid')
    return (np.arange(len(f0)) * hop + size / 2) / 1000, f0


def low(x, top, rate):
    f = np.fft.rfftfreq(len(x), 1 / rate)
    return np.fft.irfft(np.fft.rfft(x) * np.clip((top - f) / (top * .15) + 1, 0, 1), len(x))


def envelope(x):
    """Nivelul pe benzi de o octavă, în dB, la fiecare șesime de octavă."""
    p, f = np.abs(np.fft.rfft(x)) ** 2 / len(x) ** 2, np.fft.rfftfreq(len(x), 1 / RATE)
    c = 60 * 2 ** (np.arange(0, 46) / 6)
    return c, 10 * np.log10([p[(f > a / 2 ** .5) & (f < a * 2 ** .5)].sum() + 1e-12 for a in c])


def loop(x, t, f0, step, rng):
    fire = RATE / step
    source = min(fire, 96)                                # peste atât nu există înregistrare
    phase = np.concatenate([[0], np.cumsum((f0[1:] + f0[:-1]) / 2 * np.diff(t))])
    soft = low(x, min(11000, 11000 * source / fire), FINE)
    whole = lambda s: max(4, 4 * round(s * fire / 4))     # numai cicluri întregi ale motorului înregistrat
    join, piece = whole(JOIN) * step, whole(PIECE) * step
    # lungimi diferite, ca legăturile să nu bată un ritm al lor
    sizes, total = [], whole(SECONDS) * step
    while sum(sizes) < total:
        size = whole(PIECE * rng.uniform(.55, 1)) * step
        left = total - sum(sizes) - size
        sizes.append(size if left >= 2 * join else min(piece, size + left) if left > 0 else size + left)
    assert min(sizes) >= join and sum(sizes) == total, sizes
    grid = np.arange(len(soft)) / FINE

    def cut(start):
        want = np.interp(start, t, phase) + np.arange(piece + 2 * join) / step
        return np.interp(np.interp(want, phase, t), grid, soft)

    starts = []
    for a, b in SPANS:
        for s in np.arange(a, b, .001):
            end = np.interp(np.interp(s, t, phase) + (piece + 2 * join) / step, phase, t)
            v = f0[(t >= s) & (t <= end)]
            if end < b and len(v) and v.min() > source / 1.2 and v.max() < source * 1.2:
                starts.append(s)
    assert len(starts) > 50, (fire, len(starts))
    pool = np.array([cut(s) for s in starts])
    pool -= pool.mean(1, keepdims=True)
    pool *= .1 / pool.std(1, keepdims=True)
    bass = np.array([low(p[:join * 2], 900, RATE)[:join] for p in pool])
    bass /= np.linalg.norm(bass, axis=1, keepdims=True)
    out, used, match = np.zeros(total + 2 * join), [], []
    up = np.sin(np.linspace(0, np.pi / 2, join)) ** 2     # bucățile legate seamănă, deci se adună amplitudinile
    for n, size in enumerate(sizes):
        at = sum(sizes[:n])
        if n:
            tail = low(out[max(0, at - join):at + join], 900, RATE)[-join:]
            fit = bass @ (tail / np.linalg.norm(tail))
            for back, s in enumerate(used[::-1][:5]):     # nu același loc de două ori la rând
                fit -= np.clip(1 - np.abs(np.array(starts) - s) / .3, 0, 1) * .6 / (back + 1)
            k = int(rng.choice(np.argsort(fit)[-4:]))
            match.append(float(bass[k] @ (tail / np.linalg.norm(tail))))
        else:
            k = int(rng.integers(len(starts)))
        used.append(starts[k])
        grain = pool[k][:size + (2 if n == len(sizes) - 1 else 1) * join].copy()
        if n:
            grain[:join] *= up
            out[at:at + join] *= 1 - up
        out[at:at + len(grain)] += grain
    moved = []
    for _ in range(3):                                    # înainte de a închide bucla; al doilea `join` este rezerva pentru corecție
        out, late = steady(out, step)
        moved.append(late)
    head = out[total:total + join]
    result = out[:total].copy()
    result[:join] = result[:join] * up + head * (1 - up)
    return result, np.mean(match), len({round(s, 1) for s in used}), max(moved)


def steady(y, step):
    """Ține aprinderile pe pas: urmărirea ritmului are mici erori, iar două bucle vecine decalate s-ar anula pe rând și sunetul ar tremura."""
    n, f = np.arange(len(y)), np.fft.fftfreq(len(y), 1 / RATE)
    turns = [np.fft.ifft(np.fft.fft(y * np.exp(-2j * np.pi * h * n / step)) * np.exp(-.5 * (f / 4) ** 2)) for h in (1, 2)]
    h = int(np.argmax([np.abs(a).mean() for a in turns])) + 1   # armonica mai puternică
    late = np.unwrap(np.angle(turns[h - 1]))
    late = (late - late[0]) / (2 * np.pi * h) * step
    return np.interp(n - late, n, y), np.abs(late).max() / step


def wave4(y, step, own=4):
    """Forma medie a patru aprinderi la rând sub 300 Hz, în 512 puncte; cu `own` = 1, aceeași aprindere de patru ori."""
    y = low(y, 300, RATE)
    rows = y[:len(y) // (own * step) * own * step].reshape(-1, own * step).mean(0)
    rows = np.tile(rows, 4 // own)
    return np.interp(np.arange(512) / 512 * len(rows), np.arange(len(rows)), rows)


def align(y, step, before):
    """Rotește bucla ca aprinderile să cadă odată cu ale celei dinainte; altfel, la trecere, s-ar anula una pe alta."""
    m = wave4(y, step)
    k = int(np.fft.irfft(np.fft.rfft(before) * np.conj(np.fft.rfft(m))).argmax())
    return np.roll(y, round(k / 512 * 4 * step))


def main(source):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', source, '-ac', '1', '-ar', str(FINE), '-f', 'f32le', '-'], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, '<f4').astype(float)
    t, f0 = track(x)
    # nivelul lent, pe 0,1 s, este egalizat: fiecare bucată vine dintr-o coborâre, deci ar porni tare și s-ar stinge
    power = np.concatenate([[0], np.cumsum(x ** 2)])
    ends = np.clip(np.arange(len(x))[:, None] + [-FINE // 20, FINE // 20], 0, len(x))
    x = x / np.sqrt((power[ends[:, 1]] - power[ends[:, 0]]) / (ends[:, 1] - ends[:, 0]) + 1e-6)
    rng, loops = np.random.default_rng(602), []
    for step in STEPS:
        y, fit, places, late = loop(x, t, f0, step, rng)
        if RATE / step > 100:                             # timbrul celei mai rapide turări înregistrate
            c, now = envelope(y)
            gain = np.clip(envelope(loops[3])[1] - now, -18, 18)
            f = np.fft.rfftfreq(len(y), 1 / RATE)
            y = np.fft.irfft(np.fft.rfft(y) * 10 ** (np.interp(np.log(f + 1e-9), np.log(c), gain) / 20), len(y))
        loops.append(y / y.std())
        print(f'{RATE * 24 / step:.0f} rot/min: {len(y) / RATE:.2f} s, {places} locuri, potrivirea legăturilor {fit:.2f}, abaterea corectată {late:.1f} aprinderi')
    with wave.open(str(OUT.with_name('ralanti.wav'))) as f:
        before = wave4(np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768, 768, 1)
    for l, step in enumerate(STEPS):
        loops[l] = align(loops[l], step, before)
        before = wave4(loops[l], step)
    data = []
    for l, y in enumerate(loops):                         # motorul turat se aude mai tare; vârfurile sunt rotunjite la .7
        data.append(.7 * np.tanh(y * (.16 + .1 * l / 5) / .7))
    with wave.open(str(OUT), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
        f.writeframes((np.concatenate(data) * 32767).round().astype('<i2').tobytes())
    print(f'{OUT.name}: {OUT.stat().st_size // 1024} KB, aprinderi în fiecare buclă: {[len(y) // s for y, s in zip(data, STEPS)]}')


if __name__ == '__main__':
    main(sys.argv[1])
