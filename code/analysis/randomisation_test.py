"""analysis/randomisation_test.py - domain-randomisation check on the placement data (10 Dec 2026).

Does adding simulated variation to the training taps help the leave-one-placement-out score?
Variation added to the tap_model features of each training placement (K extra copies):
  per-channel time offsets (us) and gains (x), per placement or per tap, and a wave-speed
  scale applied to all lags. Tested on T089, T090, T091, T093.
Result on 10 Dec: no variant beat normalisation + symmetry augmentation (52 %); see T093 entry.

    py -m analysis.randomisation_test        (from C:\\IoT\\code; ~5 min)
"""
import numpy as np

from . import placement_model as pm
from . import tap_model as tm

IDS = ["T089", "T090", "T091", "T093"]
rng = np.random.default_rng(0)


def randomise(X, Y, K, t_sd, g_fac, speed, per_tap):
    Xs, Ys = [X], [Y]
    for _ in range(K):
        Z = X.copy()
        n = len(Z)
        size = (n, 3) if per_tap else (1, 3)
        d = rng.uniform(-t_sd, t_sd, size)                       # per-channel time offset (us)
        g = np.log(g_fac) * rng.uniform(-1, 1, size)             # per-channel log gain
        s = np.exp(rng.uniform(-np.log(speed), np.log(speed), (n if per_tap else 1, 1)))  # wave-speed scale
        for i in (0, 2, 4):
            Z[:, i] = Z[:, i] * s[:, 0] + (d[:, 1] - d[:, 0])
            Z[:, i + 1] = Z[:, i + 1] * s[:, 0] + (d[:, 2] - d[:, 0])
        Z[:, 6] += g[:, 1] - g[:, 0]
        Z[:, 7] += g[:, 2] - g[:, 0]
        Xs.append(Z); Ys.append(Y)
    return np.vstack(Xs), np.concatenate(Ys)


def lopo(norm, aug, rand=None):
    errs = []
    for t in IDS:
        Xa, Ya = [], []
        for s in IDS:
            if s == t:
                continue
            X, Y, _ = pm.D[s]
            X = pm.normalise(X) if norm else X
            if rand:
                X, Y = randomise(X, Y, **rand)
            if aug:
                X, Y = pm.augment(X, Y)
            Xa.append(X); Ya.append(Y)
        mod = tm.make_model().fit(np.vstack(Xa), np.concatenate(Ya))
        X, Y, E = pm.D[t]
        P = mod.predict_proba(pm.normalise(X) if norm else X)
        for g in dict.fromkeys(E):
            s = E == g
            p = P[s].sum(0)
            errs.append(abs(tm.ang_err(tm.smooth_angle(mod.classes_, p / p.sum()), Y[s][0])))
    e = np.array(errs)
    return 100 * np.mean(e <= 30), np.median(e)


CASES = [
    ("baseline raw", 0, 0, None),
    ("baseline norm+aug", 1, 1, None),
    ("raw + per-placement offsets/gains (seating)", 0, 1,
     dict(K=4, t_sd=200, g_fac=2, speed=1.0, per_tap=False)),
    ("norm+aug + per-tap jitter 100 us, gain x1.5", 1, 1,
     dict(K=4, t_sd=100, g_fac=1.5, speed=1.0, per_tap=True)),
    ("norm+aug + wave-speed scale x or / 1.3 per placement", 1, 1,
     dict(K=4, t_sd=0, g_fac=1.0, speed=1.3, per_tap=False)),
    ("norm+aug + all (speed 1.3, jitter 100 us, gain 1.5) per tap", 1, 1,
     dict(K=4, t_sd=100, g_fac=1.5, speed=1.3, per_tap=True)),
]

if __name__ == "__main__":
    pm.D.update({t: pm.load(t) for t in IDS})
    for name, n, a, r in CASES:
        acc, med = lopo(n, a, r)
        print(f"{name:62s} {acc:5.1f}%  median {med:4.0f} deg", flush=True)
