"""
MusicForge - Audio Synthesis Engine
音频合成引擎模块

Generates WAV audio from MIDI data using waveform synthesis,
envelope shaping, and effects processing. Pure Python implementation
with no external audio dependencies.
"""

import struct
import math
import random
from typing import List, Dict, Optional, Tuple


# ──────────────────────────────────────────────
# Audio Constants
# ──────────────────────────────────────────────

SAMPLE_RATE = 44100
BIT_DEPTH = 16
MAX_AMPLITUDE = 32767  # 16-bit signed PCM


# ──────────────────────────────────────────────
# Waveform Generators
# ──────────────────────────────────────────────

def sine_wave(frequency: float, phase: float = 0.0) -> float:
    """Generate a sine wave sample."""
    return math.sin(2.0 * math.pi * frequency * phase)


def square_wave(frequency: float, phase: float = 0.0) -> float:
    """Generate a square wave sample."""
    t = (frequency * phase) % 1.0
    return 1.0 if t < 0.5 else -1.0


def sawtooth_wave(frequency: float, phase: float = 0.0) -> float:
    """Generate a sawtooth wave sample."""
    t = (frequency * phase) % 1.0
    return 2.0 * t - 1.0


def triangle_wave(frequency: float, phase: float = 0.0) -> float:
    """Generate a triangle wave sample."""
    t = (frequency * phase) % 1.0
    return 4.0 * abs(t - 0.5) - 1.0


def noise_sample() -> float:
    """Generate a white noise sample."""
    return random.uniform(-1.0, 1.0)


WAVEFORMS = {
    'sine': sine_wave,
    'square': square_wave,
    'sawtooth': sawtooth_wave,
    'triangle': triangle_wave,
}


# ──────────────────────────────────────────────
# ADSR Envelope
# ──────────────────────────────────────────────

class ADSREnvelope:
    """ADSR (Attack, Decay, Sustain, Release) envelope generator."""

    def __init__(
        self,
        attack: float = 0.01,
        decay: float = 0.1,
        sustain: float = 0.7,
        release: float = 0.3,
    ):
        self.attack = attack
        self.decay = decay
        self.sustain = sustain
        self.release = release

    def get_amplitude(self, t: float, duration: float) -> float:
        """Get the envelope amplitude at time t for a note of given duration."""
        if t < 0:
            return 0.0
        elif t < self.attack:
            # Attack phase
            return t / self.attack if self.attack > 0 else 1.0
        elif t < self.attack + self.decay:
            # Decay phase
            decay_progress = (t - self.attack) / self.decay if self.decay > 0 else 1.0
            return 1.0 - (1.0 - self.sustain) * decay_progress
        elif t < duration:
            # Sustain phase
            return self.sustain
        elif t < duration + self.release:
            # Release phase
            release_progress = (t - duration) / self.release if self.release > 0 else 1.0
            return self.sustain * (1.0 - release_progress)
        else:
            return 0.0


# Predefined envelope presets
ENVELOPE_PRESETS = {
    'piano': ADSREnvelope(attack=0.005, decay=0.3, sustain=0.4, release=0.5),
    'organ': ADSREnvelope(attack=0.01, decay=0.05, sustain=0.9, release=0.1),
    'guitar': ADSREnvelope(attack=0.002, decay=0.2, sustain=0.3, release=0.4),
    'bass': ADSREnvelope(attack=0.01, decay=0.1, sustain=0.6, release=0.2),
    'pad': ADSREnvelope(attack=0.3, decay=0.2, sustain=0.8, release=1.0),
    'lead': ADSREnvelope(attack=0.01, decay=0.15, sustain=0.7, release=0.3),
    'pluck': ADSREnvelope(attack=0.001, decay=0.15, sustain=0.1, release=0.2),
    'bell': ADSREnvelope(attack=0.001, decay=0.5, sustain=0.2, release=1.5),
    'drum_kick': ADSREnvelope(attack=0.001, decay=0.15, sustain=0.0, release=0.1),
    'drum_snare': ADSREnvelope(attack=0.001, decay=0.1, sustain=0.0, release=0.08),
    'drum_hihat': ADSREnvelope(attack=0.001, decay=0.05, sustain=0.0, release=0.03),
}


# ──────────────────────────────────────────────
# Audio Synthesizer
# ──────────────────────────────────────────────

class Synthesizer:
    """Multi-voice audio synthesizer."""

    def __init__(self, sample_rate: int = SAMPLE_RATE, bit_depth: int = BIT_DEPTH):
        self.sample_rate = sample_rate
        self.bit_depth = bit_depth
        self.max_amplitude = (2 ** (bit_depth - 1)) - 1

    def _midi_to_freq(self, midi_note: int) -> float:
        """Convert MIDI note to frequency."""
        return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))

    def synthesize_note(
        self,
        midi_note: int,
        duration: float,
        waveform: str = 'sine',
        envelope: Optional[ADSREnvelope] = None,
        velocity: float = 1.0,
        detune: float = 0.0,
        vibrato_depth: float = 0.0,
        vibrato_rate: float = 5.0,
    ) -> List[float]:
        """Synthesize a single note into a list of float samples."""
        if midi_note <= 0:
            return [0.0] * int(duration * self.sample_rate)

        freq = self._midi_to_freq(midi_note) + detune
        if freq <= 0:
            freq = 20.0  # Minimum audible frequency

        wave_func = WAVEFORMS.get(waveform, sine_wave)
        if envelope is None:
            envelope = ENVELOPE_PRESETS.get('piano', ADSREnvelope())

        num_samples = int((duration + envelope.release) * self.sample_rate)
        samples = []

        for i in range(num_samples):
            t = i / self.sample_rate

            # Apply vibrato
            vibrato = 1.0 + vibrato_depth * math.sin(2.0 * math.pi * vibrato_rate * t)
            current_freq = freq * vibrato

            # Generate waveform
            sample = wave_func(current_freq, t)

            # Apply envelope
            amp = envelope.get_amplitude(t, duration)
            sample *= amp * velocity

            samples.append(sample)

        return samples

    def synthesize_chord(
        self,
        midi_notes: List[int],
        duration: float,
        waveform: str = 'sine',
        envelope: Optional[ADSREnvelope] = None,
        velocity: float = 0.6,
    ) -> List[float]:
        """Synthesize a chord (multiple notes)."""
        if not midi_notes:
            return [0.0] * int(duration * self.sample_rate)

        # Find the longest note duration
        note_samples = []
        for note in midi_notes:
            samples = self.synthesize_note(note, duration, waveform, envelope, velocity)
            note_samples.append(samples)

        # Mix all notes
        max_length = max(len(s) for s in note_samples)
        mixed = [0.0] * max_length

        for samples in note_samples:
            for i in range(len(samples)):
                mixed[i] += samples[i]

        # Normalize to prevent clipping
        max_val = max(abs(s) for s in mixed) if mixed else 1.0
        if max_val > 0:
            scale = min(1.0, 1.0 / max_val)
            mixed = [s * scale for s in mixed]

        return mixed

    def synthesize_drum(self, drum_type: str, duration: float = 0.2) -> List[float]:
        """Synthesize a drum sound."""
        envelope = ENVELOPE_PRESETS.get(f'drum_{drum_type}', ENVELOPE_PRESETS['drum_kick'])
        num_samples = int((duration + envelope.release) * self.sample_rate)
        samples = []

        if drum_type == 'kick':
            for i in range(num_samples):
                t = i / self.sample_rate
                # Pitch drops rapidly
                freq = 150.0 * math.exp(-t * 30) + 40.0
                sample = sine_wave(freq, t)
                amp = envelope.get_amplitude(t, duration)
                samples.append(sample * amp)

        elif drum_type == 'snare':
            for i in range(num_samples):
                t = i / self.sample_rate
                tone = sine_wave(200.0, t) * 0.5
                noise = noise_sample() * 0.5
                sample = tone + noise
                amp = envelope.get_amplitude(t, duration)
                samples.append(sample * amp)

        elif drum_type in ('hihat_closed', 'hihat_open', 'hihat_pedal'):
            dur = 0.05 if drum_type == 'hihat_closed' else (0.3 if drum_type == 'hihat_open' else 0.1)
            for i in range(num_samples):
                t = i / self.sample_rate
                sample = noise_sample()
                # High-pass effect: mix with previous sample
                if i > 0:
                    sample = sample * 0.5 - samples[i - 1] * 0.5
                amp = envelope.get_amplitude(t, dur)
                samples.append(sample * amp)

        else:
            # Default: simple noise burst
            for i in range(num_samples):
                t = i / self.sample_rate
                sample = noise_sample()
                amp = envelope.get_amplitude(t, duration)
                samples.append(sample * amp)

        return samples


# ──────────────────────────────────────────────
# WAV File Writer
# ──────────────────────────────────────────────

def samples_to_wav(
    samples: List[float],
    filepath: str,
    sample_rate: int = SAMPLE_RATE,
    bit_depth: int = BIT_DEPTH,
    channels: int = 1,
) -> str:
    """Convert float samples to a WAV file."""
    max_amp = (2 ** (bit_depth - 1)) - 1

    # Convert to integers
    int_samples = []
    for s in samples:
        clamped = max(-1.0, min(1.0, s))
        int_samples.append(int(clamped * max_amp))

    # Calculate sizes
    byte_rate = sample_rate * channels * (bit_depth // 8)
    block_align = channels * (bit_depth // 8)
    data_size = len(int_samples) * (bit_depth // 8) * channels

    with open(filepath, 'wb') as f:
        # RIFF header
        f.write(b'RIFF')
        f.write(struct.pack('<I', 36 + data_size))
        f.write(b'WAVE')

        # fmt chunk
        f.write(b'fmt ')
        f.write(struct.pack('<I', 16))  # chunk size
        f.write(struct.pack('<H', 1))   # PCM format
        f.write(struct.pack('<H', channels))
        f.write(struct.pack('<I', sample_rate))
        f.write(struct.pack('<I', byte_rate))
        f.write(struct.pack('<H', block_align))
        f.write(struct.pack('<H', bit_depth))

        # data chunk
        f.write(b'data')
        f.write(struct.pack('<I', data_size))

        for sample in int_samples:
            f.write(struct.pack('<h', sample))

    return filepath


def generate_wav_from_midi_notes(
    output_path: str,
    notes: List[Dict],
    waveform: str = 'sine',
    bpm: float = 120,
    envelope_name: str = 'piano',
) -> str:
    """
    Generate a WAV file from a list of note dicts.
    Each note dict: {'midi': int, 'duration_beats': float, 'velocity': float}
    """
    synth = Synthesizer()
    envelope = ENVELOPE_PRESETS.get(envelope_name, ENVELOPE_PRESETS['piano'])
    beat_duration = 60.0 / bpm

    all_samples = []
    for note in notes:
        duration = note['duration_beats'] * beat_duration
        velocity = note.get('velocity', 1.0)
        note_samples = synth.synthesize_note(
            note['midi'], duration, waveform, envelope, velocity
        )
        all_samples.extend(note_samples)

    return samples_to_wav(all_samples, output_path)
