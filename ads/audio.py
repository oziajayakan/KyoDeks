"""Menyusun voiceover + musik latar untuk iklan Kyodeks."""
import os, wave
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
REN = os.path.join(BASE, "render")
SR = 48000
DUR = 30.0
N = int(SR * DUR)
rng = np.random.default_rng(7)

VOICE_STARTS = {
    "01_hook": 0.20,
    "02_product": 4.55,
    "03_feature": 13.10,
    "04_smart": 19.45,
    "05_cta": 25.80,
}
TRANSITIONS = [4.5, 13.0, 19.4, 25.7]


def read_wav_mono(path):
    with wave.open(path, "rb") as w:
        assert w.getframerate() == SR and w.getnchannels() == 1 and w.getsampwidth() == 2
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return data


def add(buf, start_s, sig, gain=1.0, pan=0.0):
    """Tambah sinyal mono ke buffer stereo (N,2). pan -1..1."""
    s = int(start_s * SR)
    e = min(N, s + len(sig))
    if e <= s or s >= N:
        return
    seg = sig[: e - s] * gain
    l = np.sqrt((1 - pan) / 2)
    r = np.sqrt((1 + pan) / 2)
    buf[s:e, 0] += seg * l
    buf[s:e, 1] += seg * r


def env_ad(t, attack, decay=None):
    if decay is None:
        return np.minimum(1.0, t / max(attack, 1e-4))
    return np.minimum(1.0, t / max(attack, 1e-4)) * np.exp(-np.maximum(0, t - attack) * decay)


def make_kick(strong=1.0):
    t = np.arange(int(0.42 * SR)) / SR
    f = 44 + 95 * np.exp(-t * 36)
    phase = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(phase) * np.exp(-t * 10.5)
    click = rng.standard_normal(len(t)) * np.exp(-t * 320) * 0.18
    return (body + click) * strong


def make_snare():
    t = np.arange(int(0.28 * SR)) / SR
    noise = rng.standard_normal(len(t))
    # high-pass sederhana
    noise = np.concatenate([[0], np.diff(noise)])
    noise = noise * np.exp(-t * 24)
    body = np.sin(2 * np.pi * 185 * t) * np.exp(-t * 34) * 0.45
    clap = np.zeros_like(t)
    for d in (0.0, 0.012, 0.024):
        i = int(d * SR)
        clap[i:] += (rng.standard_normal(len(t) - i) * np.exp(-np.arange(len(t) - i) / SR * 65) * 0.4)
    return noise * 0.55 + body + clap * 0.35


def make_hat(open_=False):
    t = np.arange(int((0.12 if open_ else 0.05) * SR)) / SR
    noise = rng.standard_normal(len(t))
    noise = np.diff(noise, prepend=0)
    noise = np.diff(noise, prepend=0)
    return noise * np.exp(-t * (38 if open_ else 110)) * 0.5


def make_crash():
    t = np.arange(int(2.0 * SR)) / SR
    noise = rng.standard_normal(len(t))
    noise = np.diff(noise, prepend=0)
    return noise * np.exp(-t * 2.2) * np.minimum(1, t / 0.004) * 0.5


def make_riser(dur=1.2):
    t = np.arange(int(dur * SR)) / SR
    noise = rng.standard_normal(len(t))
    # band-pass via moving average difference
    k = 6
    sm = np.convolve(noise, np.ones(k) / k, mode="same")
    hp = noise - sm
    env = (t / dur) ** 2.2
    sweep_f = 220 * (2 ** (t / dur * 2.6))
    phase = 2 * np.pi * np.cumsum(sweep_f) / SR
    tone = np.sin(phase) * 0.25
    return (hp * 0.8 + tone) * env * 0.45


def make_impact():
    t = np.arange(int(1.6 * SR)) / SR
    f = 38 + 70 * np.exp(-t * 14)
    phase = 2 * np.pi * np.cumsum(f) / SR
    boom = np.sin(phase) * np.exp(-t * 3.4) * 0.9
    noise = rng.standard_normal(len(t))
    noise = np.diff(noise, prepend=0) * np.exp(-t * 5) * 0.16
    return boom + noise


def build_music():
    music = np.zeros((N, 2), dtype=np.float32)
    # ---- pad akord ----
    prog = [
        ("Am", [220.0, 261.63, 329.63], 55.0),
        ("F", [174.61, 220.0, 261.63], 43.65),
        ("C", [261.63, 329.63, 392.0], 65.41),
        ("G", [196.0, 246.94, 293.66], 49.0),
    ]
    for bar in range(15):
        chord = prog[bar % 4]
        start = bar * 2.0
        length = 2.45 if bar < 14 else 2.0
        t = np.arange(int(length * SR)) / SR
        env = np.minimum(1, t / 0.28) * np.where(t > length - 0.55, np.clip((length - t) / 0.55, 0, 1), 1.0)
        pad = np.zeros_like(t)
        for j, f in enumerate(chord[1]):
            det = 1.0 + (j - 1) * 0.0025
            pad += np.sin(2 * np.pi * f * det * t) * 0.55
            pad += np.sin(2 * np.pi * f * det * 1.003 * t + 0.7) * 0.45
            pad += np.sin(2 * np.pi * f * 2 * t) * 0.13
            pad += np.sin(2 * np.pi * f * 3 * t) * 0.05
        pad = pad / 3.0 * env
        # stereo lebar
        add(music, start, pad, 0.20, pan=-0.25)
        add(music, start, np.roll(pad, 290), 0.20, pan=0.25)

    # ---- bass ----
    bass_env = np.ones(N, dtype=np.float32)
    offsets = [0, 0, 12, 0, 0, 7, 12, 0]
    for b8 in range(int(28.0 / 0.25)):
        start = b8 * 0.25
        if start < 4.5:
            continue
        bar = int(start // 2.0)
        root = prog[bar % 4][2] * (2 ** (offsets[b8 % 8] / 12.0))
        length = 0.24
        t = np.arange(int(length * SR)) / SR
        env = np.minimum(1, t / 0.006) * np.exp(-t * 7.5) * (1 - np.clip((t - 0.19) / 0.05, 0, 1))
        wave_ = np.sin(2 * np.pi * root * t) + 0.45 * np.sin(2 * np.pi * root * 2 * t) + 0.16 * np.sin(2 * np.pi * root * 3 * t)
        add(music, start, wave_ * env, 0.30)

    # ---- pluck arpeggio dengan echo ----
    arp = np.zeros((N, 2), dtype=np.float32)
    pattern = [0, 2, 1, 3, 2, 1, 0, 2, 1, 3, 2, 1, 0, 2, 3, 1]
    for idx in range(int(DUR / 0.125)):
        start = idx * 0.125
        if start >= 29.25:
            break
        bar = int(start // 2.0)
        chord = prog[bar % 4][1]
        notes = [chord[0], chord[1], chord[2], chord[0] * 2, chord[1] * 2]
        f = notes[pattern[idx % 16]]
        if 0 <= start < 1.0:
            f *= 0.5
        t = np.arange(int(0.36 * SR)) / SR
        env = np.minimum(1, t / 0.004) * np.exp(-t * 11)
        wave_ = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 3 * t) + 0.12 * np.sin(2 * np.pi * f * 5 * t))
        sig = wave_ * env
        # volume intro/outro
        g = 0.085 if start >= 4.5 else 0.06
        if start >= 28.0:
            g *= 0.85 * max(0.0, 1 - (start - 28.0) / 1.4)
        pan = 0.35 * (1 if idx % 2 == 0 else -1)
        add(arp, start, sig, g, pan=pan)
    # echo ping-pong
    for delay, gain, swap in [(0.25, 0.36, True), (0.5, 0.18, False), (0.75, 0.08, True)]:
        d = int(delay * SR)
        src = arp[:-d].copy()
        if swap:
            src = src[:, ::-1]
        arp[d:] += src * gain
    music += arp

    # ---- drum ----
    kick_times = []
    # intro soft kick
    for k in range(4):
        st = 2.0 + k * 0.5
        add(music, st, make_kick(0.9), 0.26)
        kick_times.append(st)
    # main 4.5 .. 28.0
    beat_idx = 0
    t = 4.5
    while t < 28.0 - 1e-6:
        bar = int(t // 2.0)
        in_bar = (t % 2.0)
        strong = 1.0 if in_bar == 0.0 else 0.88
        add(music, t, make_kick(strong), 0.55)
        kick_times.append(t)
        beat_idx += 1
        t += 0.5
    # snare / clap each 2nd & 4th beat (starting 4.5 is beat 1 of bar? positions 0.5 and 1.5 in bar)
    t = 4.5
    sn_idx = 0
    while t < 28.0 - 1e-6:
        in_bar = t % 2.0
        if abs(in_bar - 0.5) < 1e-3 or abs(in_bar - 1.5) < 1e-3:
            add(music, t, make_snare(), 0.26, pan=0.05 if sn_idx % 2 == 0 else -0.05)
            sn_idx += 1
        t += 0.5
    # hats 16th from 4.5 to 28.0
    for i in range(int((28.0 - 4.5) / 0.125)):
        st = 4.5 + i * 0.125
        off = i % 4
        if off == 2:
            add(music, st, make_hat(True), 0.055, pan=0.25)
        else:
            add(music, st, make_hat(False), 0.035 if off != 0 else 0.024, pan=-0.2 if off == 1 else 0.2)
    # risers & impacts
    for tr in TRANSITIONS:
        add(music, tr - 1.15, make_riser(1.15), 0.36)
        add(music, tr, make_crash(), 0.22, pan=0.1)
        add(music, tr, make_impact(), 0.42)
    # impact final di 28.0
    add(music, 28.0, make_crash(), 0.20)
    add(music, 28.0, make_impact(), 0.35)
    # little sparkle akhir
    t = np.arange(int(1.6 * SR)) / SR
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        st = 28.0 + i * 0.16
        tt = t[: int(1.2 * SR)]
        sig = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3.4) * np.minimum(1, tt / 0.005) * 0.07
        add(music, st, sig, 1.0, pan=-0.3 + i * 0.2)
    # sidechain pump sederhana dari kick
    duck = np.ones(N, dtype=np.float32)
    dt = np.arange(int(0.30 * SR)) / SR
    shape = 1 - 0.38 * np.exp(-dt * 14)
    for kt in kick_times:
        s = int(kt * SR)
        e = min(N, s + len(shape))
        if s < N:
            duck[s:e] = np.minimum(duck[s:e], shape[: e - s])
    music *= duck[:, None]
    return music


def mix():
    voice = np.zeros((N, 2), dtype=np.float32)
    for name, start in VOICE_STARTS.items():
        wav = read_wav_mono(os.path.join(REN, "vo", name + ".wav"))
        # normalisasi tiap segmen ke puncak seragam
        wav = wav / max(1e-6, np.max(np.abs(wav))) * 0.82
        s = int(start * SR)
        e = min(N, s + len(wav))
        if e > s:
            voice[s:e, 0] += wav[: e - s]
            voice[s:e, 1] += wav[: e - s]

    # envelope voice untuk ducking musik
    env = np.abs(voice[:, 0])
    win = int(0.06 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    env_s = np.convolve(env, kernel, mode="same")
    env_s = np.minimum(1.0, env_s * 5.5)
    # smooth release 180ms
    rel = np.exp(-1.0 / (0.16 * SR))
    duck = np.empty(N, dtype=np.float32)
    cur = 0.0
    # proses blok agar cepat
    step = 480
    env_blocks = env_s[::step]
    out_blocks = np.empty(len(env_blocks), dtype=np.float32)
    for i, v in enumerate(env_blocks):
        if v > cur:
            cur = v
        else:
            cur = cur * (rel ** step)
        out_blocks[i] = cur
    duck = np.interp(np.arange(N), np.arange(len(out_blocks)) * step, out_blocks).astype(np.float32)
    music = build_music()
    music_gain = 1.0 - 0.42 * duck
    music *= music_gain[:, None]

    mixd = voice + music
    # fade in/out global
    fi = np.minimum(1, np.arange(N) / (0.08 * SR))
    fo = np.clip((N - np.arange(N)) / (0.55 * SR), 0, 1)
    mixd *= (fi * fo)[:, None]
    peak = np.max(np.abs(mixd))
    mixd = mixd / peak * 0.93
    # soft limiter
    mixd = np.tanh(mixd * 1.08) / np.tanh(1.08)
    write_wav(os.path.join(REN, "audio.wav"), mixd)
    # debug: RMS per bagian
    for label, a, b in [("voice", 0, 30), ("music", 0, 30)]:
        pass
    print("audio ok peak", float(np.max(np.abs(mixd))))


def write_wav(path, data):
    pcm = np.clip(data, -1, 1)
    pcm = (pcm * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def write_music_only():
    music = build_music()
    peak = np.max(np.abs(music))
    write_wav(os.path.join(REN, "music.wav"), music / max(peak, 1e-6) * 0.9)


if __name__ == "__main__":
    mix()
