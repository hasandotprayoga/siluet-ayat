# Contoh peredam efek suara (nada sweep/datar) di audio IG: STFT numpy, redam jalur nada.
# Waktu dan frekuensi di bawah khusus untuk satu audio contoh; sesuaikan dengan spektrogram audiomu.
# pakai: python3 tools/desweep.py masuk.wav keluar.wav
import sys, wave, numpy as np
src, dst = sys.argv[1], sys.argv[2]
w = wave.open(src); sr = w.getframerate(); ch = w.getnchannels()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, ch).T.astype(np.float64) / 32768
N, HOP = 4096, 512; win = np.hanning(N)
def stft(s):
    s = np.pad(s, (N, N)); n = 1 + (len(s) - N) // HOP
    return np.stack([np.fft.rfft(win * s[i*HOP:i*HOP+N]) for i in range(n)])
def istft(S, L):
    out = np.zeros(N + HOP * (len(S) - 1)); ws = np.zeros_like(out)
    for i, F in enumerate(S): out[i*HOP:i*HOP+N] += win * np.fft.irfft(F, N); ws[i*HOP:i*HOP+N] += win**2
    out /= np.maximum(ws, 1e-8); return out[N:N+L]
S = [stft(c) for c in x]
fr = np.arange(len(S[0])) * HOP / sr - N / sr          # frame centre time
bf = sr / N                                            # Hz per bin
mag = np.abs(S[0]) + np.abs(S[1] if ch > 1 else S[0]); L = np.log(mag + 1e-9)
# ridge map: bin vs local neighbourhood
pad = np.pad(L, ((0, 0), (8, 8)), mode='edge')
nb = np.mean([pad[:, 8 + d: 8 + d + L.shape[1]] for d in (-8, -7, -6, 6, 7, 8)], axis=0)
R = L - nb
def find(t0, t1, f0, f1):
    fi = np.where((fr >= t0) & (fr <= t1))[0]; lo, hi = int(f0 / bf), int(f1 / bf)
    pts = []
    for i in fi:
        r = R[i, lo:hi]; top = np.argsort(r)[-4:]
        for b in top: pts.append((fr[i], (lo + b) * bf, r[b]))
    pts = np.array(pts); best = None; rng = np.random.default_rng(1)
    for _ in range(6000):
        a, b = pts[rng.choice(len(pts), 2, replace=False)]
        if abs(b[0] - a[0]) < .2: continue
        k = (b[1] - a[1]) / (b[0] - a[0])
        if not (300 < k < 3000): continue                   # rising sweep, Hz/s
        res = np.abs(pts[:, 1] - (a[1] + k * (pts[:, 0] - a[0])))
        inl = pts[res < 15]; sc = len(np.unique(inl[:, 0]))
        if best is None or sc > best[0]: best = (sc, a[0], a[1], k, inl)
    sc, ta, fa, k, inl = best
    # refit + extent: consecutive frames that contain an inlier
    A = np.vstack([inl[:, 0], np.ones(len(inl))]).T; k, c = np.linalg.lstsq(A, inl[:, 1], rcond=None)[0]
    ts = np.sort(np.unique(inl[:, 0])); return ts.min(), ts.max(), k, c, sc
out = [s.copy() for s in S]; SW = []
for (t0, t1) in [(6.3, 8.6), (23.8, 26.0)]:
    a, b, k, c, sc = find(t0, t1, 380, 1700)
    print(f'sweep {a:.2f}-{b:.2f}s  {k*a+c:.0f}->{k*b+c:.0f} Hz  frames={sc}')
    SW.append((a, b, k, c))
    for i in np.where((fr >= a - .2) & (fr <= b + .3))[0]:
        fc = k * min(fr[i], b) + c; cb = int(round(fc / bf))
        for s in out:
            m = np.abs(s[i]); ref = .3 * np.minimum(m[cb - 11:cb - 8].mean(), m[cb + 9:cb + 12].mean())
            for bb in range(cb - 8, cb + 9):
                if m[bb] > ref: s[i, bb] *= ref / m[bb]
# flat tone ~1300 Hz (+2600) right after the boom, where it stands apart from the voice
for i in np.where((fr >= 26.74) & (fr <= 27.3))[0]:
    tw = np.clip(min(fr[i] - 26.74, 27.3 - fr[i]) / .06, 0, 1)
    for f0 in (1300, 2600):
        cb = int(round(f0 / bf)); cb += int(np.argmax(mag[i, cb - 3:cb + 4])) - 3
        for s in out:
            m = np.abs(s[i]); ref = np.minimum(m[cb - 8:cb - 5].mean(), m[cb + 6:cb + 9].mean())
            ref *= .3
            for bb in range(cb - 6, cb + 7):
                if m[bb] > ref: s[i, bb] *= (ref / m[bb]) ** tw
# bass boom ~26.2 s: high-pass the low bins over that stretch, smooth in time and freq
B0, B1 = 26.0, 27.6
for i in np.where((fr >= B0 - .1) & (fr <= B1 + .1))[0]:
    tw = np.clip(min(fr[i] - (B0 - .1), (B1 + .1) - fr[i]) / .1, 0, 1)
    f = np.arange(S[0].shape[1]) * bf; g = np.clip((f - 95) / 45, 0, 1) ** 2
    for s in out: s[i] *= 1 - tw * (1 - g)
y = np.stack([istft(s, x.shape[1]) for s in out])
y = np.clip(y, -1, 1); o = wave.open(dst, 'wb'); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr)
o.writeframes((y.T * 32767).astype(np.int16).tobytes()); o.close()

# report: level along each sweep line, before vs after (dB)
for (a, b, k, c) in SW:
    fi = np.where((fr >= a) & (fr <= b))[0]
    def lvl(SS): return 20*np.log10(np.mean([np.abs(SS[0][i, int(round((k*fr[i]+c)/bf))]) for i in fi]) + 1e-12)
    print(f'{a:.2f}-{b:.2f}s: {lvl(S):.1f} dB -> {lvl(out):.1f} dB')
