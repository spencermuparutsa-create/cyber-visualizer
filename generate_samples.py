#!/usr/bin/env python3
"""
Procedural Audio Sample Generator for CYBER-DITHER Visualizer.
Generates two 16-bit 44.1kHz stereo WAV files using only Python's standard library:
1. audio/cyber_overdrive_140bpm.wav: High-energy cyberpunk electro/synthwave (140 BPM)
2. audio/neon_rain_ambient.wav: Slow, mellow cyberpunk ambient soundscape (68 BPM)
"""

import math
import os
import random
import struct
import wave

SAMPLE_RATE = 44100

def clamp(v, min_v=-1.0, max_v=1.0):
    return max(min_v, min(max_v, v))

def write_wav(filename, left_channel, right_channel, sample_rate=SAMPLE_RATE):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    num_samples = min(len(left_channel), len(right_channel))
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(2)
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        
        # Pack samples in chunks
        chunk_size = 4096
        for i in range(0, num_samples, chunk_size):
            chunk_left = left_channel[i:i + chunk_size]
            chunk_right = right_channel[i:i + chunk_size]
            frames = bytearray()
            for l, r in zip(chunk_left, chunk_right):
                # Apply soft clipping to prevent harsh distortion
                l_val = math.tanh(l)
                r_val = math.tanh(r)
                l_int = int(clamp(l_val) * 32767)
                r_int = int(clamp(r_val) * 32767)
                frames.extend(struct.pack('<hh', l_int, r_int))
            wav_file.writeframes(frames)
    print(f"[OK] Generated: {filename} ({num_samples / sample_rate:.1f}s)")

def generate_cyber_overdrive(output_path="audio/cyber_overdrive_140bpm.wav"):
    """
    Synthesizes a 140 BPM driving cyberpunk track.
    140 BPM = 2.333 beats/sec -> 1 beat = 0.42857 sec = 18,900 samples
    16-bar loop = 64 beats = ~27.42 seconds
    """
    bpm = 140.0
    beat_sec = 60.0 / bpm
    total_beats = 32  # 8 bars = ~13.7 seconds
    total_samples = int(total_beats * beat_sec * SAMPLE_RATE)
    
    left = [0.0] * total_samples
    right = [0.0] * total_samples
    
    # Random seed for reproducible textures
    rng = random.Random(42)

    # 1. Kick Drum (4-on-the-floor: beats 0, 1, 2, 3...)
    for b in range(total_beats):
        kick_start = int(b * beat_sec * SAMPLE_RATE)
        kick_dur = int(0.28 * SAMPLE_RATE)
        for i in range(kick_dur):
            idx = kick_start + i
            if idx >= total_samples:
                break
            t = i / SAMPLE_RATE
            # Pitch drop from 160Hz down to 42Hz exponentially
            pitch = 42.0 + 118.0 * math.exp(-t * 22.0)
            amp = math.exp(-t * 11.0)
            val = math.sin(2.0 * math.pi * pitch * t) * amp * 0.95
            # Add click at onset
            if t < 0.008:
                click = (rng.random() * 2.0 - 1.0) * math.exp(-t * 500.0) * 0.4
                val += click
            left[idx] += val
            right[idx] += val

    # 2. Snare / Cyber Clang (beats 1, 3, 5, 7... i.e. 2 and 4 in 4/4)
    for b in range(1, total_beats, 2):
        snare_start = int(b * beat_sec * SAMPLE_RATE)
        snare_dur = int(0.22 * SAMPLE_RATE)
        for i in range(snare_dur):
            idx = snare_start + i
            if idx >= total_samples:
                break
            t = i / SAMPLE_RATE
            # Tonal body (190Hz with slight pitch drop)
            body = math.sin(2.0 * math.pi * (190.0 * math.exp(-t * 12.0)) * t) * math.exp(-t * 18.0) * 0.5
            # Noise burst
            noise = (rng.random() * 2.0 - 1.0) * math.exp(-t * 14.0) * 0.55
            # Metallic ring
            ring = math.sin(2.0 * math.pi * 840.0 * t) * math.exp(-t * 24.0) * 0.3
            val = body + noise + ring
            left[idx] += val * 0.8
            right[idx] += val * 0.8

    # 3. Hi-Hats (16th notes: every 0.25 beat)
    total_16ths = total_beats * 4
    step_samples = int((beat_sec / 4.0) * SAMPLE_RATE)
    for s in range(total_16ths):
        hat_start = s * step_samples
        hat_dur = int(0.06 * SAMPLE_RATE)
        # Accent every 2nd or 4th 16th
        accent = 0.5 if (s % 2 == 1) else 0.25
        if s % 4 == 2:
            accent = 0.65
        for i in range(hat_dur):
            idx = hat_start + i
            if idx >= total_samples:
                break
            t = i / SAMPLE_RATE
            # High frequency metallic noise
            noise = (rng.random() * 2.0 - 1.0) * math.exp(-t * 85.0) * accent
            # Slight stereo spread
            pan = 0.2 if (s % 2 == 0) else -0.2
            left[idx] += noise * (0.5 - pan)
            right[idx] += noise * (0.5 + pan)

    # 4. Rolling Cyber Bassline (16th notes in D minor: D2 (73.4Hz), F2 (87.3Hz), G2 (98Hz), A2 (110Hz))
    bass_notes = [
        73.42, 73.42, 146.83, 73.42,  # D2, D2, D3, D2
        87.31, 73.42, 98.00, 73.42,   # F2, D2, G2, D2
        110.00, 73.42, 87.31, 73.42,  # A2, D2, F2, D2
        98.00, 87.31, 73.42, 65.41    # G2, F2, D2, C2
    ]
    for s in range(total_16ths):
        note_freq = bass_notes[s % len(bass_notes)]
        bass_start = s * step_samples
        bass_dur = int((beat_sec / 4.0) * 0.85 * SAMPLE_RATE)
        for i in range(bass_dur):
            idx = bass_start + i
            if idx >= total_samples:
                break
            t = i / SAMPLE_RATE
            # Sawtooth-like rich harmonics
            fundamental = math.sin(2.0 * math.pi * note_freq * t)
            h2 = 0.5 * math.sin(4.0 * math.pi * note_freq * t)
            h3 = 0.25 * math.sin(6.0 * math.pi * note_freq * t)
            h4 = 0.12 * math.sin(8.0 * math.pi * note_freq * t)
            raw = (fundamental + h2 + h3 + h4)
            # Lowpass envelope
            env = math.exp(-t * 12.0)
            val = raw * env * 0.45
            left[idx] += val
            right[idx] += val

    # 5. Cyberpunk Lead Synth Arpeggios (in higher octaves: D4, F4, A4, C5, E5, D5, A4, F4)
    lead_notes = [
        293.66, 349.23, 440.00, 523.25, 659.25, 587.33, 440.00, 349.23,
        587.33, 523.25, 440.00, 392.00, 349.23, 293.66, 329.63, 261.63
    ]
    for s in range(total_16ths):
        note_freq = lead_notes[s % len(lead_notes)]
        # Filter modulation based on position
        filter_mod = 1.0 + 0.3 * math.sin(s * 0.4)
        lead_start = s * step_samples
        lead_dur = int((beat_sec / 4.0) * 0.9 * SAMPLE_RATE)
        for i in range(lead_dur):
            idx = lead_start + i
            if idx >= total_samples:
                break
            t = i / SAMPLE_RATE
            # Square wave with PWM
            pwm = 0.5 + 0.2 * math.sin(t * 15.0)
            phase = (note_freq * t) % 1.0
            square = 1.0 if phase < pwm else -1.0
            # Detuned saw for supersaw cyberpunk feel
            saw = ((note_freq * 1.008 * t) % 1.0) * 2.0 - 1.0
            env = math.exp(-t * 10.0)
            val = (square * 0.5 + saw * 0.5) * env * 0.28 * filter_mod
            
            # Ping-pong pan
            pan = 0.35 * math.sin(s * 0.75)
            left[idx] += val * (0.5 - pan)
            right[idx] += val * (0.5 + pan)

    write_wav(output_path, left, right)

def generate_neon_rain(output_path="audio/neon_rain_ambient.wav"):
    """
    Synthesizes a slow, atmospheric 68 BPM cyberpunk ambient soundscape.
    68 BPM = 1.133 beats/sec -> 1 beat = 0.88235 sec
    16 beats = ~14.12 seconds
    """
    bpm = 68.0
    beat_sec = 60.0 / bpm
    total_beats = 16
    total_samples = int(total_beats * beat_sec * SAMPLE_RATE)
    
    left = [0.0] * total_samples
    right = [0.0] * total_samples
    rng = random.Random(77)

    # 1. Warm Sweeping Ambient Chords (Dm9 -> Bbmaj7)
    # Chord 1: D3 (146.8), F3 (174.6), A3 (220.0), C4 (261.6), E4 (329.6)
    # Chord 2: Bb2 (116.5), D3 (146.8), F3 (174.6), A3 (220.0), C4 (261.6)
    chords = [
        ([146.83, 174.61, 220.00, 261.63, 329.63], 0.0, 8.0 * beat_sec),
        ([116.54, 146.83, 174.61, 220.00, 261.63], 8.0 * beat_sec, 8.0 * beat_sec),
    ]
    
    for freqs, start_sec, dur_sec in chords:
        start_sample = int(start_sec * SAMPLE_RATE)
        dur_samples = int(dur_sec * SAMPLE_RATE)
        for i in range(dur_samples):
            idx = start_sample + i
            if idx >= total_samples:
                break
            t = i / SAMPLE_RATE
            # Gentle envelope: slow attack (1.8s), long release
            attack = min(1.0, t / 1.8)
            remaining = (dur_sec - t)
            release = min(1.0, max(0.0, remaining / 1.5))
            env = attack * release
            
            # Slow LFO filter breathing
            lfo = 0.6 + 0.4 * math.sin(2.0 * math.pi * 0.18 * t)
            
            val_l = 0.0
            val_r = 0.0
            for idx_f, f in enumerate(freqs):
                # Detuned stereo oscillators for lush width
                s1 = math.sin(2.0 * math.pi * f * t)
                s2 = math.sin(2.0 * math.pi * (f * 1.003) * t + 0.5)
                # Soft harmonics
                sh = 0.25 * math.sin(4.0 * math.pi * f * t)
                voice = (s1 + s2 + sh) * (0.28 / len(freqs))
                # Slight spread across voices
                pan_v = (idx_f - 2) * 0.15
                val_l += voice * (0.5 - pan_v)
                val_r += voice * (0.5 + pan_v)
            
            left[idx] += val_l * env * lfo
            right[idx] += val_r * env * lfo

    # 2. Deep Gentle Sub-Bass Drone (36.7Hz / 43.65Hz - D1 / F1)
    sub_dur = total_samples
    for i in range(sub_dur):
        t = i / SAMPLE_RATE
        freq = 36.71 if t < (8.0 * beat_sec) else 29.14 # D1 -> Bb0
        env = min(1.0, t / 2.0) * min(1.0, (total_samples - i) / (2.0 * SAMPLE_RATE))
        sub = math.sin(2.0 * math.pi * freq * t) * 0.38 * env
        left[i] += sub
        right[i] += sub

    # 3. Soft Cyberpunk Rain & Distant Texture (Filtered noise with stereo flutter)
    for i in range(total_samples):
        t = i / SAMPLE_RATE
        raw_noise_l = rng.random() * 2.0 - 1.0
        raw_noise_r = rng.random() * 2.0 - 1.0
        # Very quiet background shimmer
        rain_amp = 0.035 * (0.7 + 0.3 * math.sin(t * 0.6))
        left[i] += raw_noise_l * rain_amp
        right[i] += raw_noise_r * rain_amp

    # 4. Sparse Holographic Chimes (Gentle high sine drops with decay)
    chime_times = [1.2, 3.8, 6.2, 9.5, 11.8, 13.5]
    chime_pitches = [880.0, 1046.5, 1318.5, 1174.6, 1567.9, 1318.5]
    for ct, cp in zip(chime_times, chime_pitches):
        c_start = int(ct * SAMPLE_RATE)
        c_dur = int(1.6 * SAMPLE_RATE)
        for i in range(c_dur):
            idx = c_start + i
            if idx >= total_samples:
                break
            t = i / SAMPLE_RATE
            chime_env = math.exp(-t * 2.8)
            chime_val = math.sin(2.0 * math.pi * cp * t) * chime_env * 0.12
            # Add overtone
            chime_val += math.sin(4.0 * math.pi * cp * t) * math.exp(-t * 4.5) * 0.04
            pan = math.sin(cp) * 0.4
            left[idx] += chime_val * (0.5 - pan)
            right[idx] += chime_val * (0.5 + pan)

    write_wav(output_path, left, right)

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    audio_dir = os.path.join(base_dir, "audio")
    os.makedirs(audio_dir, exist_ok=True)
    
    print("Synthesizing procedural audio tracks...")
    generate_cyber_overdrive(os.path.join(audio_dir, "cyber_overdrive_140bpm.wav"))
    generate_neon_rain(os.path.join(audio_dir, "neon_rain_ambient.wav"))
    print("Done! Generated demo audio files.")
