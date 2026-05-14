"""
MusicForge - Music Theory Engine
音乐理论引擎模块

Provides chord progressions, scale definitions, melody patterns,
rhythm templates, and key signature utilities for music generation.
"""

from typing import List, Dict, Tuple, Optional
import random
import math


# ──────────────────────────────────────────────
# Note & Frequency Constants
# ──────────────────────────────────────────────

NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
NOTE_TO_SEMITONE = {name: i for i, name in enumerate(NOTE_NAMES)}
SEMITONE_TO_NOTE = {i: name for i, name in enumerate(NOTE_NAMES)}

# A4 = 440Hz reference
A4_FREQUENCY = 440.0
A4_SEMITONE = 57  # C0 = 0, A4 = semitone 57


def note_to_frequency(note: str, octave: int = 4) -> float:
    """Convert a note name and octave to frequency in Hz."""
    note = note.upper()
    if note not in NOTE_TO_SEMITONE:
        raise ValueError(f"Invalid note: {note}. Must be one of {NOTE_NAMES}")
    semitone = octave * 12 + NOTE_TO_SEMITONE[note]
    return A4_FREQUENCY * (2.0 ** ((semitone - A4_SEMITONE) / 12.0))


def frequency_to_note(freq: float) -> Tuple[str, int]:
    """Convert frequency to the nearest note name and octave."""
    semitone = round(12 * math.log2(freq / A4_FREQUENCY) + A4_SEMITONE)
    octave = semitone // 12
    note_index = semitone % 12
    return SEMITONE_TO_NOTE[note_index], octave


def midi_to_frequency(midi_note: int) -> float:
    """Convert MIDI note number to frequency."""
    return A4_FREQUENCY * (2.0 ** ((midi_note - 69) / 12.0))


def frequency_to_midi(freq: float) -> int:
    """Convert frequency to the nearest MIDI note number."""
    return round(12 * math.log2(freq / A4_FREQUENCY) + 69)


# ──────────────────────────────────────────────
# Scale Definitions
# ──────────────────────────────────────────────

SCALES: Dict[str, List[int]] = {
    'major':          [0, 2, 4, 5, 7, 9, 11],
    'minor':          [0, 2, 3, 5, 7, 8, 10],
    'harmonic_minor': [0, 2, 3, 5, 7, 8, 11],
    'melodic_minor':  [0, 2, 3, 5, 7, 9, 11],
    'dorian':         [0, 2, 3, 5, 7, 9, 10],
    'mixolydian':     [0, 2, 4, 5, 7, 9, 10],
    'phrygian':       [0, 1, 3, 5, 7, 8, 10],
    'lydian':         [0, 2, 4, 6, 7, 9, 11],
    'pentatonic':     [0, 2, 4, 7, 9],
    'minor_pentatonic': [0, 3, 5, 7, 10],
    'blues':          [0, 3, 5, 6, 7, 10],
    'chromatic':      [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
}


def get_scale_notes(root: str, scale_name: str, octave: int = 4) -> List[Tuple[str, int]]:
    """Get all notes in a scale starting from a given root note."""
    root = root.upper()
    if root not in NOTE_TO_SEMITONE:
        raise ValueError(f"Invalid root note: {root}")
    if scale_name not in SCALES:
        raise ValueError(f"Invalid scale: {scale_name}. Available: {list(SCALES.keys())}")

    root_semitone = NOTE_TO_SEMITONE[root]
    intervals = SCALES[scale_name]
    notes = []
    for interval in intervals:
        semitone = (root_semitone + interval) % 12
        actual_octave = octave + (root_semitone + interval) // 12
        notes.append((SEMITONE_TO_NOTE[semitone], actual_octave))
    return notes


def get_scale_midi(root: str, scale_name: str, octave: int = 4) -> List[int]:
    """Get MIDI note numbers for a scale. Uses standard MIDI octave (C4 = MIDI 60)."""
    notes = get_scale_notes(root, scale_name, octave)
    return [(oct + 1) * 12 + NOTE_TO_SEMITONE[n] for n, oct in notes]


# ──────────────────────────────────────────────
# Chord Definitions
# ──────────────────────────────────────────────

CHORD_TYPES: Dict[str, List[int]] = {
    'major':      [0, 4, 7],
    'minor':      [0, 3, 7],
    'dim':        [0, 3, 6],
    'aug':        [0, 4, 8],
    'sus2':       [0, 2, 7],
    'sus4':       [0, 5, 7],
    'major7':     [0, 4, 7, 11],
    'minor7':     [0, 3, 7, 10],
    'dom7':       [0, 4, 7, 10],
    'dim7':       [0, 3, 6, 9],
    'add9':       [0, 4, 7, 14],
    'power':      [0, 7],
}


def get_chord_midi(root: str, chord_type: str, octave: int = 4) -> List[int]:
    """Get MIDI note numbers for a chord. Uses standard MIDI octave (C4 = MIDI 60)."""
    root = root.upper()
    if root not in NOTE_TO_SEMITONE:
        raise ValueError(f"Invalid root note: {root}")
    if chord_type not in CHORD_TYPES:
        raise ValueError(f"Invalid chord type: {chord_type}. Available: {list(CHORD_TYPES.keys())}")

    root_midi = (octave + 1) * 12 + NOTE_TO_SEMITONE[root]
    intervals = CHORD_TYPES[chord_type]
    return [root_midi + interval for interval in intervals]


def get_chord_name(root: str, chord_type: str) -> str:
    """Get the display name of a chord."""
    suffixes = {
        'major': '', 'minor': 'm', 'dim': 'dim', 'aug': 'aug',
        'sus2': 'sus2', 'sus4': 'sus4', 'major7': 'maj7',
        'minor7': 'm7', 'dom7': '7', 'dim7': 'dim7',
        'add9': 'add9', 'power': '5',
    }
    return f"{root}{suffixes.get(chord_type, chord_type)}"


# ──────────────────────────────────────────────
# Chord Progression Templates
# ──────────────────────────────────────────────

CHORD_PROGRESSIONS: Dict[str, Dict] = {
    'pop': {
        'description': 'Classic pop progression (I-V-vi-IV)',
        'degrees': ['I', 'V', 'vi', 'IV'],
        'mood': 'uplifting, cheerful',
    },
    'sad_pop': {
        'description': 'Melancholic pop progression (vi-IV-I-V)',
        'degrees': ['vi', 'IV', 'I', 'V'],
        'mood': 'nostalgic, emotional',
    },
    'jazz_ii_v_i': {
        'description': 'Jazz ii-V-I progression',
        'degrees': ['ii', 'V', 'I'],
        'mood': 'sophisticated, smooth',
    },
    'blues_12': {
        'description': '12-bar blues progression',
        'degrees': ['I', 'I', 'I', 'I', 'IV', 'IV', 'I', 'I', 'V', 'IV', 'I', 'V'],
        'mood': 'raw, expressive',
    },
    'rock': {
        'description': 'Classic rock progression (I-IV-V-I)',
        'degrees': ['I', 'IV', 'V', 'I'],
        'mood': 'energetic, powerful',
    },
    'emotional': {
        'description': 'Emotional ballad progression (I-vi-IV-V)',
        'degrees': ['I', 'vi', 'IV', 'V'],
        'mood': 'dramatic, heartfelt',
    },
    'epic': {
        'description': 'Epic cinematic progression (I-V-vi-iii-IV-I-ii-V)',
        'degrees': ['I', 'V', 'vi', 'iii', 'IV', 'I', 'ii', 'V'],
        'mood': 'grand, cinematic',
    },
    'lofi': {
        'description': 'Lo-fi chill progression (ii7-V7-Imaj7-vi7)',
        'degrees': ['ii7', 'V7', 'Imaj7', 'vi7'],
        'mood': 'relaxed, dreamy',
    },
}


def degree_to_chord(degree: str, root: str, scale_name: str = 'major') -> Tuple[str, str]:
    """Convert a Roman numeral degree to a chord root and type."""
    degree = degree.replace('maj7', '').replace('7', '')

    major_intervals = SCALES['major']
    minor_intervals = SCALES['minor']

    roman_map_major = {'I': 0, 'II': 1, 'III': 2, 'IV': 3, 'V': 4, 'VI': 5, 'VII': 6}
    roman_map_minor = {'i': 0, 'ii': 1, 'III': 2, 'iv': 3, 'v': 4, 'VI': 5, 'VII': 6}

    is_minor_degree = degree[0].islower()
    degree_clean = degree.upper().rstrip('7')

    if is_minor_degree:
        intervals = minor_intervals
        roman_map = roman_map_minor
    else:
        intervals = major_intervals
        roman_map = roman_map_major

    if degree_clean not in roman_map:
        raise ValueError(f"Invalid degree: {degree}")

    idx = roman_map[degree_clean]
    root_semitone = NOTE_TO_SEMITONE[root.upper()]
    chord_root_semitone = (root_semitone + intervals[idx]) % 12
    chord_root = SEMITONE_TO_NOTE[chord_root_semitone]

    # Determine chord quality based on scale degree
    if is_minor_degree or degree_clean in ('II', 'III', 'VI'):
        chord_type = 'minor'
    elif degree_clean == 'VII':
        chord_type = 'dim'
    else:
        chord_type = 'major'

    # Handle 7th chords
    if '7' in degree:
        if 'maj' in degree:
            chord_type = 'major7'
        elif is_minor_degree or degree_clean in ('II', 'III', 'VI'):
            chord_type = 'minor7'
        else:
            chord_type = 'dom7'

    return chord_root, chord_type


def build_progression(
    root: str,
    progression_name: str,
    scale_name: str = 'major',
    octave: int = 4
) -> List[Dict]:
    """Build a complete chord progression as a list of chord dicts."""
    if progression_name not in CHORD_PROGRESSIONS:
        raise ValueError(f"Unknown progression: {progression_name}. "
                         f"Available: {list(CHORD_PROGRESSIONS.keys())}")

    prog = CHORD_PROGRESSIONS[progression_name]
    chords = []

    for degree in prog['degrees']:
        chord_root, chord_type = degree_to_chord(degree, root, scale_name)
        midi_notes = get_chord_midi(chord_root, chord_type, octave)
        chords.append({
            'degree': degree,
            'root': chord_root,
            'type': chord_type,
            'name': get_chord_name(chord_root, chord_type),
            'midi': midi_notes,
        })

    return chords


# ──────────────────────────────────────────────
# Melody Generation Helpers
# ──────────────────────────────────────────────

def generate_melody_from_scale(
    root: str,
    scale_name: str,
    octave: int = 4,
    length: int = 16,
    rhythm_pattern: Optional[List[float]] = None,
    allow_rests: bool = True,
) -> List[Dict]:
    """Generate a simple melody from a scale with optional rhythm pattern."""
    scale_notes = get_scale_midi(root, scale_name, octave)
    # Extend scale across two octaves for range
    scale_notes_extended = scale_notes + [n + 12 for n in scale_notes]

    if rhythm_pattern is None:
        rhythm_pattern = [0.25] * length  # Default: all quarter notes

    melody = []
    prev_idx = len(scale_notes_extended) // 2  # Start from middle

    for i in range(length):
        if allow_rests and random.random() < 0.15:
            melody.append({'midi': 0, 'duration': rhythm_pattern[i % len(rhythm_pattern)], 'rest': True})
            continue

        # Stepwise motion with occasional leaps
        if random.random() < 0.7:
            step = random.choice([-2, -1, -1, 0, 0, 1, 1, 2])
        else:
            step = random.choice([-4, -3, 3, 4])

        prev_idx = max(0, min(len(scale_notes_extended) - 1, prev_idx + step))
        midi_note = scale_notes_extended[prev_idx]
        duration = rhythm_pattern[i % len(rhythm_pattern)]

        melody.append({'midi': midi_note, 'duration': duration, 'rest': False})

    return melody


def generate_bass_line(
    root: str,
    scale_name: str,
    chord_progression: List[Dict],
    octave: int = 2,
    notes_per_chord: int = 4,
) -> List[Dict]:
    """Generate a bass line following a chord progression."""
    bass_line = []
    scale_notes = get_scale_midi(root, scale_name, octave)

    for chord in chord_progression:
        chord_root_midi = chord['midi'][0]
        # Find closest scale note to chord root
        closest = min(scale_notes, key=lambda n: abs(n - chord_root_midi))
        bass_note = closest if abs(closest - chord_root_midi) <= 2 else chord_root_midi

        for _ in range(notes_per_chord):
            bass_line.append({'midi': bass_note, 'duration': 0.25})

    return bass_line


# ──────────────────────────────────────────────
# Rhythm Patterns
# ──────────────────────────────────────────────

RHYTHM_PATTERNS: Dict[str, Dict] = {
    'straight_4_4': {
        'time_signature': '4/4',
        'pattern': [0.25, 0.25, 0.25, 0.25],
        'description': 'Straight quarter notes in 4/4',
    },
    'pop_4_4': {
        'time_signature': '4/4',
        'pattern': [0.5, 0.25, 0.25, 0.5, 0.5],
        'description': 'Pop-style rhythm in 4/4',
    },
    'waltz_3_4': {
        'time_signature': '3/4',
        'pattern': [0.33, 0.33, 0.34],
        'description': 'Waltz rhythm in 3/4',
    },
    'syncopated': {
        'time_signature': '4/4',
        'pattern': [0.25, 0.5, 0.25, 0.25, 0.25, 0.5],
        'description': 'Syncopated rhythm pattern',
    },
    'ballad': {
        'time_signature': '4/4',
        'pattern': [1.0, 0.5, 0.5, 1.0],
        'description': 'Slow ballad rhythm',
    },
    'lofi_chill': {
        'time_signature': '4/4',
        'pattern': [0.5, 0.25, 0.25, 0.5, 0.25, 0.25],
        'description': 'Lo-fi chill hop rhythm',
    },
}


def get_rhythm_pattern(name: str) -> List[float]:
    """Get a rhythm pattern by name."""
    if name not in RHYTHM_PATTERNS:
        raise ValueError(f"Unknown rhythm pattern: {name}. "
                         f"Available: {list(RHYTHM_PATTERNS.keys())}")
    return RHYTHM_PATTERNS[name]['pattern']


def list_available_scales() -> List[str]:
    """List all available scale names."""
    return list(SCALES.keys())


def list_available_chord_types() -> List[str]:
    """List all available chord types."""
    return list(CHORD_TYPES.keys())


def list_available_progressions() -> List[str]:
    """List all available chord progression names."""
    return list(CHORD_PROGRESSIONS.keys())


def list_available_rhythms() -> List[str]:
    """List all available rhythm pattern names."""
    return list(RHYTHM_PATTERNS.keys())
