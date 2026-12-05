import numpy as np
from scipy.io import wavfile
import os

sample_rate = 44100
total_duration = 10.0  # 10 seconds (240 frames at 24 fps)
total_samples = int(sample_rate * total_duration)
time = np.linspace(0, total_duration, total_samples, endpoint=False)

left = np.zeros(total_samples, dtype=np.float32)
right = np.zeros(total_samples, dtype=np.float32)

def add_tone(start_t, dur, f_start, f_end, amp, pan=0.0):
    idx_start = int(start_t * sample_rate)
    n = int(dur * sample_rate)
    if idx_start >= total_samples or n <= 0: return
    n = min(n, total_samples - idx_start)
    t = np.linspace(0, dur, n, endpoint=False)
    freqs = np.linspace(f_start, f_end, n)
    phase = 2 * np.pi * np.cumsum(freqs) / sample_rate
    env = np.sin(np.pi * np.linspace(0, 1, n))
    wave = np.sin(phase) * env * amp
    l_gain = np.sqrt(0.5 * (1.0 - pan))
    r_gain = np.sqrt(0.5 * (1.0 + pan))
    left[idx_start:idx_start+n] += (wave * l_gain).astype(np.float32)
    right[idx_start:idx_start+n] += (wave * r_gain).astype(np.float32)

def add_noise_burst(start_t, dur, amp, filter_center=1000.0, filter_q=2.0, pan=0.0):
    idx_start = int(start_t * sample_rate)
    n = int(dur * sample_rate)
    if idx_start >= total_samples or n <= 0: return
    n = min(n, total_samples - idx_start)
    noise = np.random.normal(0, 1, n)
    # Simple band-shaping or envelope
    t = np.linspace(0, 1, n)
    env = np.exp(-4.0 * t)
    wave = noise * env * amp
    l_gain = np.sqrt(0.5 * (1.0 - pan))
    r_gain = np.sqrt(0.5 * (1.0 + pan))
    left[idx_start:idx_start+n] += (wave * l_gain).astype(np.float32)
    right[idx_start:idx_start+n] += (wave * r_gain).astype(np.float32)

# 1. Ambient wind & eerie anticipation (0.0 to 1.5s)
ambient_noise = np.random.normal(0, 0.04, total_samples)
b_env = 0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * time)
left += (ambient_noise * 0.05 * b_env).astype(np.float32)
right += (np.roll(ambient_noise, 100) * 0.05 * b_env).astype(np.float32)

# Heartbeats at t=0.35s and t=0.85s
for hb_t in [0.35, 0.85]:
    idx = int(hb_t * sample_rate)
    n = int(0.22 * sample_rate)
    t = np.linspace(0, 0.22, n)
    hb_wave = np.sin(2 * np.pi * 50 * t) * np.exp(-15 * t) * 0.35
    left[idx:idx+n] += hb_wave.astype(np.float32)
    right[idx:idx+n] += hb_wave.astype(np.float32)

# 2. Hand Bite Snap & Flash (t = 1.04s)
bite_t = 1.04
bite_idx = int(bite_t * sample_rate)
bite_n = int(0.18 * sample_rate)
t_b = np.linspace(0, 0.18, bite_n)
bite_snap = (np.sin(2 * np.pi * 420 * t_b) + 0.5 * np.sin(2 * np.pi * 840 * t_b)) * np.exp(-35 * t_b) * 0.6
bite_noise = np.random.normal(0, 1, bite_n) * np.exp(-50 * t_b) * 0.5
left[bite_idx:bite_idx+bite_n] += (bite_snap + bite_noise).astype(np.float32)
right[bite_idx:bite_idx+bite_n] += (bite_snap + bite_noise).astype(np.float32)

# Rising electric shimmer (Paths connection) t = 1.05 to 1.42
add_tone(1.05, 0.37, 400, 3200, amp=0.35, pan=-0.2)
add_tone(1.10, 0.32, 600, 4800, amp=0.25, pan=0.3)

# 3. TITAN LIGHTNING DETONATION! (t = 1.42s)
strike_t = 1.42
strike_idx = int(strike_t * sample_rate)
# Massive sub-bass boom (35Hz to 20Hz decay)
boom_n = int(3.0 * sample_rate)
t_boom = np.linspace(0, 3.0, boom_n)
boom_wave = np.sin(2 * np.pi * (38.0 - 5.0 * t_boom) * t_boom) * np.exp(-1.5 * t_boom) * 0.95
# Thunder noise explosive crack
thunder_noise = np.random.normal(0, 1, boom_n) * np.exp(-2.2 * t_boom) * 0.85
# Saturated distortion
th_full = np.clip(boom_wave + thunder_noise, -1.0, 1.0)
left[strike_idx:strike_idx+boom_n] += (th_full * 0.9).astype(np.float32)
right[strike_idx:strike_idx+boom_n] += (np.roll(th_full, 80) * 0.88).astype(np.float32)

# Multiple crackling electric lightning arcs (t = 1.42 to 3.5)
for arc_i in range(24):
    arc_t = 1.45 + np.random.uniform(0, 1.8)
    arc_dur = np.random.uniform(0.04, 0.16)
    arc_pan = np.random.uniform(-0.9, 0.9)
    arc_f = np.random.uniform(1200, 6000)
    add_tone(arc_t, arc_dur, arc_f, arc_f * np.random.uniform(0.5, 2.0), amp=np.random.uniform(0.2, 0.45), pan=arc_pan)

# 4. Superheated Steam Explosion Hiss (t = 2.0 to 10.0)
steam_start = 2.0
steam_idx = int(steam_start * sample_rate)
steam_n = total_samples - steam_idx
t_steam = np.linspace(0, total_duration - steam_start, steam_n)
# High-pressure hiss shaped noise
raw_steam = np.random.normal(0, 1, steam_n)
# Envelope swells up then stays intense and slowly tapers
steam_env = (1.0 - np.exp(-1.2 * t_steam)) * np.exp(-0.25 * t_steam) * 0.45
steam_mod = 1.0 + 0.3 * np.sin(2 * np.pi * 3.5 * t_steam) # fluttering steam turbulence
steam_audio = raw_steam * steam_env * steam_mod
left[steam_idx:] += (steam_audio * 0.5).astype(np.float32)
right[steam_idx:] += (np.roll(steam_audio, 120) * 0.5).astype(np.float32)

# 5. Colossal Footstep / Earth tremor (t = 5.2s)
foot_idx = int(5.2 * sample_rate)
foot_n = int(1.2 * sample_rate)
t_foot = np.linspace(0, 1.2, foot_n)
foot_thud = np.sin(2 * np.pi * 45 * t_foot) * np.exp(-4.0 * t_foot) * 0.7
left[foot_idx:foot_idx+foot_n] += foot_thud.astype(np.float32)
right[foot_idx:foot_idx+foot_n] += foot_thud.astype(np.float32)

# 6. THE ATTACK TITAN ROAR! (t = 6.4s to 9.2s)
roar_t = 6.4
roar_idx = int(roar_t * sample_rate)
roar_dur = 2.8
roar_n = int(roar_dur * sample_rate)
t_r = np.linspace(0, roar_dur, roar_n)

# Pitch envelope: rises from 110Hz to 210Hz, holds, then drops to 85Hz
f0 = 110.0 + 100.0 * np.sin(np.pi * np.clip(t_r / 2.0, 0, 1))**0.7 - 25.0 * np.clip((t_r - 1.8)/1.0, 0, 1)
phase_f0 = 2 * np.pi * np.cumsum(f0) / sample_rate

# Multi-harmonic vocal chord synthesis (sawtooth / rich harmonics)
vocal = np.zeros(roar_n)
for harmonic in range(1, 14):
    h_gain = 1.0 / (harmonic ** 0.8)
    vocal += h_gain * np.sin(harmonic * phase_f0)

# Growl / flutter amplitude modulation (ferocious monster growl ~32 Hz)
growl_am = 0.6 + 0.4 * np.sin(2 * np.pi * 32.0 * t_r)
# Formant resonance filtering emulation: boost ~800Hz and ~2400Hz
f_res = np.sin(2 * np.pi * 820 * t_r) * 0.4 + np.sin(2 * np.pi * 2300 * t_r) * 0.3
roar_noise = np.random.normal(0, 0.4, roar_n) # vocal tract turbulence / breath
raw_roar = (vocal * growl_am + f_res + roar_noise)

# Roar envelope: steep attack, massive sustained roar, trailing decay
r_attack = np.clip(t_r / 0.15, 0, 1)
r_decay = np.exp(-1.2 * np.maximum(0, t_r - 1.6))
roar_env = r_attack * r_decay * 0.85

final_roar = np.tanh(raw_roar * roar_env * 1.5) # tube-style saturation drive

left[roar_idx:roar_idx+roar_n] += (final_roar * 0.85).astype(np.float32)
right[roar_idx:roar_idx+roar_n] += (np.roll(final_roar, 40) * 0.82).astype(np.float32)

# Master Limiter / Normalization
max_val = max(np.max(np.abs(left)), np.max(np.abs(right)))
if max_val > 0.95:
    left = (left / max_val) * 0.95
    right = (right / max_val) * 0.95

stereo_audio = np.stack([left, right], axis=1)
stereo_int16 = (stereo_audio * 32767).astype(np.int16)

out_wav = "/home/admirer/workspace/blender_eren_titan/aot_transformation_sfx.wav"
wavfile.write(out_wav, sample_rate, stereo_int16)
print(f"Successfully generated sound effects track: {out_wav} ({total_duration}s, 44.1kHz stereo)")
