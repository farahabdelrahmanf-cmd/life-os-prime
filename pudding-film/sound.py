"""Soundtrack for CAKE OF HAPPINESS, synthesised from scratch. python sound.py out.wav"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 44100; FPS = 24
DUR = [4, 6, 5, 4.6, 4.2, 2.8, 6.8, 7.6, 4]
ST = np.concatenate([[0], np.cumsum([round(d * FPS) / FPS for d in DUR])]); TOT = ST[-1]
N = int((TOT + .01) * SR); dry = np.zeros((N, 2)); wet = np.zeros((N, 2)); rng = np.random.default_rng(3)
def T(d): return np.arange(int(d * SR)) / SR
def add(x, t, g=1., pan=0., rev=.25):
    i = int(t * SR)
    if i < 0 or i >= N: return
    x = x[:N - i] * g; st = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.2
    dry[i:i + len(x)] += st; wet[i:i + len(x)] += st * rev
def filt(x, f, kind="low", o=2): return sosfilt(butter(o, np.array(f) / (SR / 2), kind, output="sos"), x)
def env(n, a, r):
    e = np.ones(n); A, R = min(n, int(a * SR) + 1), min(n, int(r * SR) + 1); e[:A] = np.linspace(0, 1, A); e[-R:] *= np.linspace(1, 0, R) ** 1.5; return e
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def phase(f): return 2 * np.pi * np.cumsum(f) / SR
# instruments
def pluck(m, d=.5):
    t = T(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (7 + 5 * k)) / k ** 1.3 for k in range(1, 7)) * env(len(t), .002, .05)
def bell(m, d=1.6):
    t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t + 1.6 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t * 9)) * np.exp(-t * 3)) * env(len(t), .002, .1)
def brass(m, d, br=6):
    t = T(d); f = hz(m) * (1 + .004 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 3)); p = phase(f); a = np.minimum(1, t / .05)
    return sum(np.sin(k * p) / k * np.exp(-(k - 1) / (br * (.35 + .65 * a))) for k in range(1, 14)) * env(len(t), .02, min(.09, d / 3))
def tuba(m, d): return brass(m, d, 2.2)
def pad(ms, d, a=.8):
    t = T(d); x = 0
    for m in ms:
        for dt in (-.06, .05): x = x + sum(np.sin(2 * np.pi * hz(m + dt) * k * t + k) / k ** 1.7 for k in range(1, 6))
    return x * env(len(t), a, a) / len(ms) / 2
def kick(): t = T(.3); return np.sin(phase(50 + 120 * np.exp(-t * 35))) * np.exp(-t * 11)
def snare(): t = T(.2); return (filt(rng.standard_normal(len(t)), 1500, "high") * .5 + np.sin(2 * np.pi * 190 * t) * .5) * np.exp(-t * 20)
def hat(): t = T(.06); return filt(rng.standard_normal(len(t)), 7000, "high") * np.exp(-t * 70)
def snap(): t = T(.12); return filt(rng.standard_normal(len(t)), [1500, 3500], "band") * np.exp(-t * 45) * 2
def whoosh(d, lo=300, hi=2500, peak=.5):
    t = T(d); x = rng.standard_normal(len(t)); u = t / d; e = np.where(u < peak, (u / peak) ** 2, np.maximum(0, (1 - u) / (1 - peak)) ** 1.5)
    return (filt(x, [lo, hi], "band") * (.4 + .6 * e) + filt(x, [lo / 2, lo * 1.5], "band")) * e
def boom(d=1.6): t = T(d); return (np.sin(phase(38 + 70 * np.exp(-t * 9))) + .4 * filt(rng.standard_normal(len(t)), 250)) * np.exp(-t * 3)
def boing(d=.6, f=170): t = T(d); return np.sin(phase(f * (1 + .9 * t / d) * (1 + .28 * np.sin(2 * np.pi * 17 * t) * np.exp(-t * 4)))) * np.exp(-t * 4.5) * env(len(t), .005, .1)
def clang(d=1.5, f=620): t = T(d); return sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * (3 + i * 1.6)) / (1 + i * .4) for i, r in enumerate((1, 2.76, 5.4, 8.93, 3.9))) * env(len(t), .001, .1) * .5
def snore():
    t = T(1.5); u = t / 1.5; x = filt(rng.standard_normal(len(t)), [150, 900], "band") * (.5 + .5 * np.sign(np.sin(2 * np.pi * 27 * t))) * np.sin(np.pi * np.clip(u * 2, 0, 1)) ** 2
    w = np.clip(u * 2 - 1, 0, 1); return x + .25 * np.sin(phase(900 - 350 * w)) * np.sin(np.pi * w) ** 2
def voice(d, f0, f1, vib=7):
    """cartoon yelp: buzzy source through vowel formants"""
    t = T(d); f = (f0 + (f1 - f0) * t / d) * (1 + .05 * np.sin(2 * np.pi * vib * t)); p = phase(f); s = sum(np.sin(k * p) / k for k in range(1, 20))
    return sum(filt(s, [c * .88, c * 1.12], "band") * g for c, g in ((850, 1), (1250, .8), (2800, .35))) * env(len(t), .02, .12)
def seq(fn, notes, t0, beat, g, pan=0, rev=.25, ln=1.):
    t = t0
    for m, b in notes:
        if m is not None:
            for q in (m if isinstance(m, tuple) else (m,)): add(fn(q, b * beat * ln), t, g, pan, rev)
        t += b * beat
# 1. photo spins in, grand reveal
s = ST[0]
add(whoosh(1.5, 250, 2200, .75), s + .0, .8); add(boom(), s + 1.25, .7)
for i, m in enumerate((60, 64, 67, 72)): add(brass(m, 1.9), s + 1.25, .13, (-.4, .4, -.2, .2)[i], .5)
for i, m in enumerate((72, 76, 79, 84, 88, 91)): add(bell(m), s + 1.3 + i * .07, .10, .3, .6)
add(whoosh(1.0, 400, 3500, .7), s + 3.25, .7)
# 2. lullaby in space (waltz), snoring
s = ST[1]; b = .42; add(pad((48, 55, 60, 64, 71), 8.9, 1.2), s, .30, 0, .5)
lull = [(76, 2), (74, 1), (72, 2), (67, 1), (69, 1), (72, 1), (74, 1), (76, 3), (79, 2), (76, 1), (74, 2), (72, 1), (71, 1), (72, 1), (74, 1)]
seq(lambda m, d: bell(m, 1.5), lull, s + .2, b, .22, .15, .6)
for k in range(7): add(pluck((48, 45, 41, 43)[k % 4], .8), s + .2 + 3 * k * b, .3)
for k in range(1, 5): add(snore(), s + 1.1 + k * 1.62 - 1.0, .32, .1, .15)
add(whoosh(2.2, 200, 1200, .6), s + 2.2, .5, -.4)
# 3. wake up!
w = ST[2] + 2.9; t = T(.22); add(np.sin(phase(1400 - 1100 * np.abs(np.sin(t * 28)))) * .4 + filt(rng.standard_normal(len(t)), [800, 4000], "band") * .5, w - .12, .6)
add(voice(1.1, 420, 760, 11), w + .03, .42); add(boing(.7), w, .5); add(boing(.4, 240), w + .42, .5); add(filt(rng.standard_normal(SR // 3), 900) * np.exp(-T(1)[:SR // 3] * 12), w + .41, .8)
for k in range(4): add(brass(63 + k % 2, .13), w + 1.0 + k * .2, .2); add(pluck(51 + k % 2, .2), w + 1.0 + k * .2, .4)
# 4. the spoons
s = ST[3]; b = .23
for k in range(18):
    m = (38, 38, 41, 38, 44, 43, 38, 37)[k % 8]; add(tuba(m, .2), s + k * b, .34, 0, .3); add(brass(m + 12, .16), s + k * b, .06 + .006 * k, 0, .3)
    if k % 2 == 0: add(kick(), s + k * b, .6)
    if k > 7 and k % 2: add(snare(), s + k * b, .22)
for i in range(5): add(clang(.9, 900 + 130 * i), s + 1.5 + .12 * i, .10, -.6 + .3 * i, .5)
for i, m in enumerate((50, 56, 62, 65)): add(brass(m, 1.5), s + 1.5, .10, 0, .5)
for i, p in enumerate((0, -.7, .7, -.9, .9)): add(whoosh(.8, 400, 4000, .55), s + 3.3 + .2 * i, .7, p)
# 5. shades on
s = ST[4]
for k in range(5): add(pluck(50 + k % 2, .15), s + .1 + k * .17, .4)
t = T(.5); add(np.sin(phase(1500 - 1900 * t)) * env(len(t), .05, .03), s + 1.18, .14); add(boom(1.2), s + 1.7, .9); add(clang(1, 1500), s + 1.7, .22, .2, .6)
b = .285; bass = [(40, 1), (43, 1), (45, 1), (46, .5), (47, .5), (40, 1), (38, 1), (40, 2)]
seq(lambda m, d: pluck(m, .5), bass, s + 1.98, b, .75)
for k in range(4): add(snap(), s + 1.98 + (2 * k + 1) * b, .5, .2, .4)
for m in (64, 67, 71, 74): add(brass(m, .28), s + 2.25, .11, 0, .4)
# 6. lift-off
s = ST[5]; t = T(.85); add(np.sin(phase(90 + 500 * (t / .85) ** 2)) * env(len(t), .3, .02), s + .03, .2)
for k in range(8): add(snare(), s + .1 + k * .1, .08 + .03 * k)
t = T(2.1); add(filt(rng.standard_normal(len(t)), 420) * np.minimum(1, t / .05) * np.exp(-t * 1.1) * 2.2, s + .82, .8); add(boom(1.8), s + .88, 1.0)
add(whoosh(1.9, 300, 3800, .3), s + .9, .7); add(voice(1.3, 380, 900, 6), s + 1.0, .28)
# 7. chase: galloping minor
s = ST[6]; b = .4028 / 2; ch = [(45, 0), (45, 0), (41, 1), (43, 1)]
for k in range(27):
    t0 = s + k * b; r, mj = ch[(k // 8) % 4]
    for j, v in ((0, 1), (.5, .5), (.75, .5)): add(pluck(r - 5 if j else r, .22), t0 + j * b, .5 * v)
    add(kick(), t0, .6) if k % 2 == 0 else add(snare(), t0, .38)
    add(hat(), t0, .15, .3); add(hat(), t0 + b / 2, .12, .3)
    if k % 4 == 0: [add(brass(r + q, .18), t0, .08, -.3) for q in (12, 16 if mj else 15, 19)]
mel = [(69, 1), (69, .5), (71, .5), (72, 1), (71, 1), (69, 1), (76, 2), (74, 1), (72, 1), (72, .5), (74, .5), (76, 1), (74, 1), (72, 1), (71, 2), (67, 1), (69, 1), (72, 1), (76, 1), (81, 2), (79, 1), (77, 1), (76, 1)]
seq(lambda m, d: brass(m, d), mel, s, b, .24, .1, .35, .9)
for t0, p in ((.9, -.7), (1.9, .8), (2.6, -.5), (3.2, .6), (4.3, -.6)): add(whoosh(.9, 300, 3200), s + t0, .55, p)
add(clang(1.7, 540), s + 5.5, .75, 0, .6); add(clang(1.2, 810), s + 5.53, .5, .4, .6); add(boom(1.3), s + 5.5, .8); add(boing(.7, 130), s + 5.58, .45)
for p, f in ((-.8, 900), (.8, 750)): t = T(1); add(np.sin(phase(f * (1 - .6 * t) * (1 + .03 * np.sin(50 * t)))) * env(len(t), .1, .4), s + 5.75, .09, p, .5)
# 8. finale: bouncy oom-pah in C
s = ST[7]; L = 2.35; b = .4028; add(whoosh(2.3, 250, 3000, .8), s, .5)
for i, (ms, p) in enumerate((((60, 64, 67), .5), ((65, 69, 72), -.5))):  # the two title words
    t0 = s + .5 + .5 * i; add(kick(), t0, .6); add(boing(.4, 200 + 60 * i), t0, .25, p)
    for m in ms: add(pluck(m, .7), t0, .4, p, .4); add(brass(m, .4), t0, .09, p, .4)
for m in (67, 71, 74): add(brass(m, .8), s + 1.45, .10, 0, .4)
z = s + L; add(boom(1.5), z, .9); add(boing(.5), z + .02, .4)
for q in range(40): add(filt(rng.standard_normal(900), 1500, "high") * np.exp(-np.arange(900) / 150), z + rng.random() ** 2 * 1.6, .25, rng.uniform(-.9, .9), .3)
t = T(4.6); crowd = filt(rng.standard_normal(len(t)), [500, 2400], "band") * (1 + .3 * np.sin(2 * np.pi * 6 * t)); add(crowd * env(len(t), .2, 2.6), z, .16, 0, .5)
for q in range(14): add(voice(.45 + .3 * rng.random(), rng.uniform(380, 620), rng.uniform(600, 950), 6), z + .05 + rng.random() * 1.1 + (q > 8) * 2.4, .075, rng.uniform(-.9, .9), .5)
for k in range(13):
    r = (48, 43, 45, 41, 43, 48)[min(5, k // 2)] + (0 if k % 2 == 0 else (-5 if k < 12 else 0)); ms = ((60, 64, 67), (59, 62, 67), (60, 64, 69), (60, 65, 69), (59, 65, 67), (60, 64, 67))[min(5, k // 2)]
    add(tuba(r, .2), z + k * b, .42); add(kick(), z + k * b, .6); [add(pluck(m, .2), z + (k + .5) * b, .24, -.2) for m in ms]; add(snare(), z + (k + .5) * b, .22); add(hat(), z + (k + .25) * b, .1, .4)
fin = [(79, .5), (76, .5), (79, .5), (84, .5), (83, .5), (79, .5), (74, 1), (76, .5), (72, .5), (76, .5), (81, .5), (81, .5), (79, .5), (77, 1), (74, .5), (77, .5), (81, .5), (83, .5), (84, 2)]
seq(lambda m, d: brass(m, d), fin, z, b, .22, .1, .35, .92); seq(lambda m, d: bell(m + 12, .7), fin, z, b, .06, .4, .5)
# 9. empty bowl: sad trombone, scrape, burp
s = ST[8]
for i, (m, d) in enumerate(((58, .32), (57, .32), (56, .32), (55, 1.1))):
    t = T(d); x = brass(m, d, 4) * (1 + (.35 * np.sin(2 * np.pi * 6 * t) if i == 3 else 0)); add(x, s + .45 + i * .36, .36, 0, .3)
for k in range(4): add(clang(.25, 2100 + 200 * (k % 2)), s + .2 + k * 1.2566 / 2, .07, .3)
t = T(.62); f = 95 - 35 * t + 14 * filt(rng.standard_normal(len(t)), 30) * 8; p = phase(f); src = sum(np.sin(k * p) / k ** .6 for k in range(1, 22)) * (.7 + .3 * np.sign(np.sin(2 * np.pi * 31 * t)))
add(sum(filt(src, [c * .8, c * 1.2], "band") for c in (420, 780, 1500)) * env(len(t), .03, .15), s + 2.55, .55, 0, .2)
add(bell(84, .9), s + 3.35, .28, .2, .5); add(bell(88, .7), s + 3.45, .2, .2, .5)
# mix
ir_t = T(1.8); ir = np.stack([filt(rng.standard_normal(len(ir_t)), 5000) * np.exp(-ir_t * 3.8) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0))
mix = dry + .9 * np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in range(2)], 1)
mix = np.tanh(mix / np.percentile(np.abs(mix), 99.7) * .95) * .89; n = int(.25 * SR); mix[-n:] *= np.linspace(1, 0, n)[:, None]
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16)); print(f"{TOT:.2f}s", "rms per shot:", [round(float(np.sqrt((mix[int(a * SR):int(b_ * SR)] ** 2).mean())), 3) for a, b_ in zip(ST, ST[1:])])
