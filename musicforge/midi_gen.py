"""
MusicForge - MIDI Generator Module
MIDI生成模块

Generates MIDI files from music theory data including chord progressions,
melodies, bass lines, and drum patterns.
"""

import struct
import random
from typing import List, Dict, Optional, Tuple
from .theory import (
    midi_to_frequency, frequency_to_midi,
    build_progression, generate_melody_from_scale,
    generate_bass_line, get_rhythm_pattern,
    CHORD_TYPES, SCALES, CHORD_PROGRESSIONS, RHYTHM_PATTERNS,
)


# ──────────────────────────────────────────────
# MIDI File Constants
# ──────────────────────────────────────────────

MIDI_HEADER = b'MThd'
MIDI_TRACK = b'MTrk'

# MIDI Status Bytes
NOTE_ON = 0x90
NOTE_OFF = 0x80
PROGRAM_CHANGE = 0xC0
TIME_SIGNATURE = 0x58
TEMPO = 0x51
TRACK_END = b'\xff\x2f\x00'
META_EVENT = 0xFF

# Default MIDI channel
DEFAULT_CHANNEL = 0

# Standard MIDI instrument programs
MIDI_INSTRUMENTS = {
    'piano': 0,
    'acoustic_grand': 0,
    'bright_acoustic': 1,
    'electric_piano': 4,
    'organ': 19,
    'guitar_acoustic': 24,
    'guitar_electric': 27,
    'boon': 32,
    'bass_acoustic': 32,
    'bass_electric': 33,
    'bass_finger': 34,
    'bass_pick': 35,
    'violin': 40,
    'cello': 42,
    'flute': 73,
    'pad': 88,
    'strings': 48,
    'choir': 52,
    'synth_lead': 80,
    'synth_pad': 88,
    'synth_bass': 38,
    'drums': 0,  # Channel 10 (9 zero-indexed)
}

# General MIDI Drum Map (Channel 10)
DRUM_MAP = {
    'kick': 36,
    'snare': 38,
    'hihat_closed': 42,
    'hihat_open': 46,
    'hihat_pedal': 44,
    'crash': 49,
    'ride': 51,
    'tom_low': 45,
    'tom_mid': 47,
    'tom_high': 50,
    'rimshot': 37,
    'clap': 39,
    'cowbell': 56,
    'tambourine': 54,
}


# ──────────────────────────────────────────────
# MIDI Event Helpers
# ──────────────────────────────────────────────

def _encode_variable_length(value: int) -> bytes:
    """Encode an integer as a MIDI variable-length quantity."""
    if value < 0:
        value = 0
    result = []
    result.append(value & 0x7F)
    value >>= 7
    while value:
        result.append((value & 0x7F) | 0x80)
        value >>= 7
    return bytes(reversed(result))


def _create_meta_event(meta_type: int, data: bytes) -> bytes:
    """Create a MIDI meta event."""
    return bytes([META_EVENT, meta_type, len(data)]) + data


def _create_tempo_event(bpm: float) -> bytes:
    """Create a tempo meta event."""
    microseconds = int(60000000 / bpm)
    data = struct.pack('>I', microseconds)[1:]  # 3 bytes
    return _create_meta_event(0x51, data)


def _create_time_signature_event(numerator: int, denominator: int) -> bytes:
    """Create a time signature meta event."""
    data = struct.pack('BBBB', numerator, denominator, 24, 8)
    return _create_meta_event(0x58, data)


def _create_program_change(channel: int, instrument: int) -> bytes:
    """Create a program change event."""
    return bytes([0xC0 | (channel & 0x0F), instrument & 0x7F])


def _create_note_event(status: int, channel: int, note: int, velocity: int) -> bytes:
    """Create a note on/off event."""
    return bytes([
        status | (channel & 0x0F),
        note & 0x7F,
        velocity & 0x7F,
    ])


# ──────────────────────────────────────────────
# MIDI Track Builder
# ──────────────────────────────────────────────

class MIDITrackBuilder:
    """Builds a single MIDI track from events."""

    def __init__(self):
        self.events: List[Tuple[int, bytes]] = []  # (delta_ticks, event_bytes)

    def add_event(self, delta_ticks: int, event_bytes: bytes):
        """Add an event with a delta time in ticks."""
        self.events.append((delta_ticks, event_bytes))

    def add_note(self, start_tick: int, duration_ticks: int,
                 note: int, velocity: int = 100, channel: int = 0):
        """Add a note on/off pair."""
        self.events.append((start_tick, _create_note_event(NOTE_ON, channel, note, velocity)))
        self.events.append((duration_ticks, _create_note_event(NOTE_OFF, channel, note, 0)))

    def add_chord(self, start_tick: int, duration_ticks: int,
                  notes: List[int], velocity: int = 80, channel: int = 0):
        """Add a chord (multiple simultaneous notes)."""
        for note in notes:
            self.add_note(start_tick, duration_ticks, note, velocity, channel)

    def add_program_change(self, tick: int, instrument: int, channel: int = 0):
        """Add a program change event."""
        self.events.append((tick, _create_program_change(channel, instrument)))

    def add_tempo(self, tick: int, bpm: float):
        """Add a tempo change event."""
        self.events.append((tick, _create_tempo_event(bpm)))

    def add_time_signature(self, tick: int, numerator: int, denominator: int):
        """Add a time signature event."""
        self.events.append((tick, _create_time_signature_event(numerator, denominator)))

    def build(self) -> bytes:
        """Build the complete track data."""
        # Sort events by absolute tick time
        self.events.sort(key=lambda x: x[0])

        # Convert to delta times
        track_data = bytearray()
        prev_tick = 0

        for abs_tick, event_bytes in self.events:
            delta = max(0, abs_tick - prev_tick)
            track_data.extend(_encode_variable_length(delta))
            track_data.extend(event_bytes)
            prev_tick = abs_tick

        # Add end of track
        track_data.extend(_encode_variable_length(0))
        track_data.extend(TRACK_END)

        return bytes(track_data)


# ──────────────────────────────────────────────
# MIDI File Builder
# ──────────────────────────────────────────────

class MIDIFileBuilder:
    """Builds a complete MIDI file."""

    def __init__(self, ticks_per_beat: int = 480):
        self.ticks_per_beat = ticks_per_beat
        self.tracks: List[bytes] = []

    def add_track(self, track_data: bytes):
        """Add a track to the file."""
        self.tracks.append(track_data)

    def build(self) -> bytes:
        """Build the complete MIDI file."""
        # Header: MThd + length(6) + format(1) + num_tracks + ticks_per_beat
        num_tracks = len(self.tracks)
        header = MIDI_HEADER + struct.pack('>IHHH', 6, 1, num_tracks, self.ticks_per_beat)

        # Tracks
        track_data = bytearray()
        for track in self.tracks:
            track_data.extend(MIDI_TRACK)
            track_data.extend(struct.pack('>I', len(track)))
            track_data.extend(track)

        return header + bytes(track_data)


# ──────────────────────────────────────────────
# High-Level Music Generator
# ──────────────────────────────────────────────

class MusicGenerator:
    """High-level music generator combining theory and MIDI output."""

    def __init__(self, bpm: float = 120, ticks_per_beat: int = 480):
        self.bpm = bpm
        self.ticks_per_beat = ticks_per_beat
        self.file_builder = MIDIFileBuilder(ticks_per_beat)

    def _duration_to_ticks(self, duration_beats: float) -> int:
        """Convert duration in beats to ticks."""
        return int(duration_beats * self.ticks_per_beat)

    def generate_chord_progression_track(
        self,
        root: str,
        progression_name: str,
        scale_name: str = 'major',
        octave: int = 4,
        instrument: str = 'piano',
        channel: int = 0,
        velocity: int = 80,
        repeats: int = 1,
    ) -> bytes:
        """Generate a MIDI track with a chord progression."""
        track = MIDITrackBuilder()
        prog = build_progression(root, progression_name, scale_name, octave)

        # Set instrument
        inst_num = MIDI_INSTRUMENTS.get(instrument, 0)
        track.add_program_change(0, inst_num, channel)

        # Set tempo and time signature
        track.add_tempo(0, self.bpm)
        track.add_time_signature(0, 4, 4)

        chords_per_loop = len(prog)
        beats_per_chord = 4  # Each chord lasts 4 beats
        current_tick = 0

        for _ in range(repeats):
            for chord in prog:
                duration = self._duration_to_ticks(beats_per_chord)
                track.add_chord(current_tick, duration, chord['midi'], velocity, channel)
                current_tick += duration

        return track.build()

    def generate_melody_track(
        self,
        root: str,
        scale_name: str = 'major',
        octave: int = 5,
        length: int = 32,
        rhythm_name: str = 'pop_4_4',
        instrument: str = 'flute',
        channel: int = 1,
        velocity: int = 100,
    ) -> bytes:
        """Generate a MIDI track with a melody."""
        track = MIDITrackBuilder()
        rhythm = get_rhythm_pattern(rhythm_name)

        # Set instrument
        inst_num = MIDI_INSTRUMENTS.get(instrument, 73)
        track.add_program_change(0, inst_num, channel)

        melody = generate_melody_from_scale(root, scale_name, octave, length, rhythm)

        current_tick = 0
        for note_info in melody:
            if note_info['rest']:
                current_tick += self._duration_to_ticks(note_info['duration'])
                continue
            duration = self._duration_to_ticks(note_info['duration'] * 0.9)  # Slight gap
            track.add_note(current_tick, duration, note_info['midi'], velocity, channel)
            current_tick += self._duration_to_ticks(note_info['duration'])

        return track.build()

    def generate_bass_track(
        self,
        root: str,
        progression_name: str,
        scale_name: str = 'major',
        octave: int = 2,
        instrument: str = 'bass_finger',
        channel: int = 2,
        velocity: int = 90,
        repeats: int = 1,
    ) -> bytes:
        """Generate a MIDI bass track following a chord progression."""
        track = MIDITrackBuilder()
        prog = build_progression(root, progression_name, scale_name, octave)

        inst_num = MIDI_INSTRUMENTS.get(instrument, 34)
        track.add_program_change(0, inst_num, channel)

        bass_line = generate_bass_line(root, scale_name, prog, octave, notes_per_chord=4)

        current_tick = 0
        for note_info in bass_line:
            duration = self._duration_to_ticks(note_info['duration'] * 0.8)
            track.add_note(current_tick, duration, note_info['midi'], velocity, channel)
            current_tick += self._duration_to_ticks(note_info['duration'])

        return track.build()

    def generate_drum_track(
        self,
        pattern_name: str = 'straight_4_4',
        repeats: int = 4,
        channel: int = 9,
    ) -> bytes:
        """Generate a MIDI drum track."""
        track = MIDITrackBuilder()

        # Drum patterns (kick, snare, hihat) per beat
        drum_patterns = {
            'straight_4_4': [
                ('kick', 0), ('hihat_closed', 0),
                ('hihat_closed', 1), ('snare', 1),
                ('hihat_closed', 2), ('kick', 2),
                ('hihat_closed', 3), ('snare', 3),
            ],
            'pop_4_4': [
                ('kick', 0), ('hihat_closed', 0),
                ('hihat_closed', 0.5), ('snare', 1),
                ('hihat_closed', 1.5), ('kick', 2),
                ('hihat_closed', 2.5), ('snare', 3),
                ('hihat_closed', 3.5),
            ],
            'rock': [
                ('kick', 0), ('hihat_closed', 0),
                ('hihat_closed', 0.5), ('snare', 1), ('kick', 1),
                ('hihat_closed', 1.5), ('hihat_closed', 2),
                ('hihat_closed', 2.5), ('snare', 3), ('kick', 3),
                ('hihat_closed', 3.5),
            ],
            'lofi_chill': [
                ('kick', 0), ('hihat_closed', 0),
                ('hihat_closed', 0.5), ('snare', 1),
                ('hihat_closed', 1.5), ('kick', 2),
                ('hihat_closed', 2.5), ('snare', 3),
                ('hihat_open', 3.5),
            ],
        }

        pattern = drum_patterns.get(pattern_name, drum_patterns['straight_4_4'])

        current_tick = 0
        for _ in range(repeats):
            for drum_name, beat in pattern:
                tick = self._duration_to_ticks(beat)
                note = DRUM_MAP.get(drum_name, 36)
                velocity = random.randint(70, 110) if drum_name != 'hihat_closed' else random.randint(50, 80)
                track.add_note(tick, self._duration_to_ticks(0.1), note, velocity, channel)
            current_tick += self._duration_to_ticks(4)

        return track.build()

    def generate_full_song(
        self,
        root: str = 'C',
        scale_name: str = 'major',
        progression_name: str = 'pop',
        bpm: float = 120,
        include_melody: bool = True,
        include_bass: bool = True,
        include_drums: bool = True,
        repeats: int = 2,
    ) -> bytes:
        """Generate a complete multi-track MIDI song."""
        self.bpm = bpm
        builder = MIDIFileBuilder(self.ticks_per_beat)

        # Chord progression track
        chords = self.generate_chord_progression_track(
            root, progression_name, scale_name, 4, 'piano', 0, 80, repeats
        )
        builder.add_track(chords)

        # Melody track
        if include_melody:
            melody_length = len(CHORD_PROGRESSIONS[progression_name]['degrees']) * 4 * repeats
            melody = self.generate_melody_track(
                root, scale_name, 5, melody_length, 'pop_4_4', 'flute', 1, 100
            )
            builder.add_track(melody)

        # Bass track
        if include_bass:
            bass = self.generate_bass_track(
                root, progression_name, scale_name, 2, 'bass_finger', 2, 90, repeats
            )
            builder.add_track(bass)

        # Drum track
        if include_drums:
            drums = self.generate_drum_track('pop_4_4', repeats, 9)
            builder.add_track(drums)

        return builder.build()

    def generate_from_template(self, template: Dict) -> bytes:
        """Generate music from a template configuration dict."""
        return self.generate_full_song(
            root=template.get('root', 'C'),
            scale_name=template.get('scale', 'major'),
            progression_name=template.get('progression', 'pop'),
            bpm=template.get('bpm', 120),
            include_melody=template.get('include_melody', True),
            include_bass=template.get('include_bass', True),
            include_drums=template.get('include_drums', True),
            repeats=template.get('repeats', 2),
        )


def save_midi(data: bytes, filepath: str):
    """Save MIDI data to a file."""
    with open(filepath, 'wb') as f:
        f.write(data)


def generate_and_save(
    output_path: str,
    root: str = 'C',
    scale_name: str = 'major',
    progression_name: str = 'pop',
    bpm: float = 120,
    include_melody: bool = True,
    include_bass: bool = True,
    include_drums: bool = True,
    repeats: int = 2,
) -> str:
    """Generate a complete MIDI song and save to file. Returns the file path."""
    generator = MusicGenerator(bpm=bpm)
    midi_data = generator.generate_full_song(
        root, scale_name, progression_name, bpm,
        include_melody, include_bass, include_drums, repeats
    )
    save_midi(midi_data, output_path)
    return output_path
