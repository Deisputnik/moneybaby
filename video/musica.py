"""Música original de Moneybaby, sintetizada con numpy (sin muestras ni licencias de terceros).
Marimba/glockenspiel + bajo pizzicato + shaker. Tonalidad Do mayor, 100 ppm, progresión C-F-G-C.
Melodía generada por código a partir de la progresión: es propia y no copia ninguna canción.
"""
import numpy as np

SR = 44100
BPM = 100
BEAT = 60.0 / BPM
NOTAS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def marimba(f, dur, vol=0.5):
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 18)
    s += 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40)
    a = np.minimum(1, t / 0.003)
    return s * a * vol


def bajo(f, dur, vol=0.5):
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 9)
    return s * np.minimum(1, t / 0.004) * vol


def shaker(dur=0.08, vol=0.12, rng=np.random.default_rng(3)):
    n = int(SR * dur)
    r = rng.standard_normal(n)
    r = np.diff(r, prepend=0)  # paso alto
    return r * np.exp(-np.arange(n) / SR * 60) * vol


def bombo(vol=0.45):
    n = int(SR * 0.22)
    t = np.arange(n) / SR
    f = 110 * np.exp(-t * 18) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * vol


ACORDES = [  # (raíz grave midi, notas del acorde midi agudas)
    (36, [60, 64, 67]),   # C
    (41, [60, 65, 69]),   # F
    (43, [59, 62, 67]),   # G
    (36, [60, 64, 67]),   # C
]
# melodía de 8 pulsos por compás (corcheas) como grados del acorde: sube y baja, saltarina
PATRONES = [
    [0, 1, 2, 1, 2, 1, 0, None],
    [2, 1, 0, 1, 2, 2, 1, None],
    [0, 2, 1, 2, 0, 1, 2, 1],
    [1, 0, 1, 2, 1, 0, 0, None],
]


def pista(duracion, variante=0, melodia=True, suave=False):
    """Devuelve audio mono float32 de `duracion` segundos."""
    n = int((duracion + 1) * SR)
    out = np.zeros(n)

    def poner(x, t0):
        i = int(t0 * SR)
        if i < n:
            out[i:i + len(x)] += x[: n - i]

    compas = 4 * BEAT
    nc = int(duracion / compas) + 1
    for c in range(nc):
        raiz, notas = ACORDES[c % 4]
        t0 = c * compas
        pat = PATRONES[(c + variante) % 4]
        # bajo en pulsos 1 y 3, bombo en 1 y 3, shaker en contratiempos
        for b in ((0,) if suave else (0, 2)):
            poner(bajo(hz(raiz), BEAT * (3.0 if suave else 1.6)), t0 + b * BEAT)
            if not suave:
                poner(bombo(), t0 + b * BEAT)
        for b in range(8):
            if b % 2 == 1 and not suave:
                poner(shaker(), t0 + b * BEAT / 2)
        if melodia:
            for k, g in enumerate(pat):
                if g is None:
                    continue
                m = notas[g] + (12 if (k % 4 == 2) else 0)
                poner(marimba(hz(m), BEAT * (1.6 if suave else 0.9), 0.22), t0 + k * BEAT / 2)
        # acorde suave en pulso 1 (campanitas)
        for m in notas:
            poner(marimba(hz(m + 12), BEAT * 1.8, 0.07), t0)
    out = out[: int(duracion * SR)]
    pico = np.max(np.abs(out)) or 1
    return (out / pico * 0.8).astype(np.float32)
