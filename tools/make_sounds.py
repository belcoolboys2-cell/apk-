import math
import os
import random
import struct
import wave

RATE = 22050
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'sounds')


def write_wav(name, samples):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + '.wav')
    frames = b''.join(
        struct.pack('<h', max(-32767, min(32767, int(x * 32767)))) for x in samples)
    with wave.open(path, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(frames)
    print('wrote', path)


def envelope(n, attack, decay):
    return [min(1.0, i / attack) * math.exp(-i / decay) for i in range(n)]


def noise_burst(n, softness, decay):
    rnd = random.Random(42)
    out = []
    prev = 0.0
    env = envelope(n, 3, decay)
    for i in range(n):
        prev = prev * softness + rnd.uniform(-1, 1) * (1 - softness)
        out.append(prev * env[i])
    return out


def gun_shot():
    return noise_burst(int(RATE * 0.28), 0.55, 1400)


def shotgun():
    return noise_burst(int(RATE * 0.4), 0.7, 2600)


def click(freq, n, decay):
    env = envelope(n, 2, decay)
    return [math.sin(2 * math.pi * freq * i / RATE) * env[i] * 0.6 for i in range(n)]


def reload_sound():
    n = int(RATE * 0.12)
    return click(900, n, 220) + click(600, n, 260)


def dry_sound():
    return click(1400, int(RATE * 0.06), 120)


def hit_sound():
    n = int(RATE * 0.15)
    env = envelope(n, 2, 420)
    rnd = random.Random(7)
    return [(0.7 * math.sin(2 * math.pi * 140 * i / RATE) + 0.3 * rnd.uniform(-1, 1)) * env[i] for i in range(n)]


def whistle_sound():
    n = int(RATE * 0.5)
    out = []
    for i in range(n):
        t = i / RATE
        freq = 800 + 500 * math.sin(t * 12)
        env = min(1.0, t / 0.05) * min(1.0, (0.5 - t) / 0.1)
        out.append(math.sin(2 * math.pi * freq * t) * env * 0.5)
    return out


write_wav('shot', gun_shot())
write_wav('shotgun', shotgun())
write_wav('reload', reload_sound())
write_wav('dry', dry_sound())
write_wav('hit', hit_sound())
write_wav('whistle', whistle_sound())
