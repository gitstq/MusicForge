"""
MusicForge - Test Suite
测试套件
"""

import sys
import os
import unittest
import tempfile
import json

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from musicforge.theory import (
    note_to_frequency, frequency_to_note, midi_to_frequency, frequency_to_midi,
    get_scale_notes, get_scale_midi, get_chord_midi, get_chord_name,
    build_progression, generate_melody_from_scale, generate_bass_line,
    degree_to_chord, get_rhythm_pattern,
    list_available_scales, list_available_chord_types,
    list_available_progressions, list_available_rhythms,
    SCALES, CHORD_TYPES, CHORD_PROGRESSIONS, RHYTHM_PATTERNS,
)
from musicforge.midi_gen import (
    MIDITrackBuilder, MIDIFileBuilder, MusicGenerator,
    save_midi, generate_and_save, _encode_variable_length,
    MIDI_INSTRUMENTS, DRUM_MAP,
)
from musicforge.audio import (
    Synthesizer, ADSREnvelope, samples_to_wav,
    sine_wave, square_wave, sawtooth_wave, triangle_wave,
    ENVELOPE_PRESETS, WAVEFORMS, SAMPLE_RATE,
)
from musicforge.templates import TemplateManager, BUILTIN_TEMPLATES
from musicforge.ai_backend import AIBackendConfig, AIClient
from musicforge.export import batch_generate, export_generation_report


class TestMusicTheory(unittest.TestCase):
    """Test music theory module."""

    def test_note_to_frequency_a4(self):
        """A4 should be 440Hz."""
        self.assertAlmostEqual(note_to_frequency('A', 4), 440.0, places=1)

    def test_note_to_frequency_c4(self):
        """C4 should be approximately 261.6Hz."""
        self.assertAlmostEqual(note_to_frequency('C', 4), 261.6, places=0)

    def test_frequency_to_note(self):
        """440Hz should map to A4."""
        note, octave = frequency_to_note(440.0)
        self.assertEqual(note, 'A')
        self.assertEqual(octave, 4)

    def test_midi_to_frequency(self):
        """MIDI 69 should be A4 (440Hz)."""
        self.assertAlmostEqual(midi_to_frequency(69), 440.0, places=1)

    def test_frequency_to_midi(self):
        """440Hz should map to MIDI 69."""
        self.assertEqual(frequency_to_midi(440.0), 69)

    def test_get_scale_notes_major(self):
        """C major scale should have 7 notes."""
        notes = get_scale_notes('C', 'major', 4)
        self.assertEqual(len(notes), 7)
        self.assertEqual(notes[0][0], 'C')
        self.assertEqual(notes[1][0], 'D')

    def test_get_scale_notes_pentatonic(self):
        """Pentatonic scale should have 5 notes."""
        notes = get_scale_notes('C', 'pentatonic', 4)
        self.assertEqual(len(notes), 5)

    def test_get_chord_midi_major(self):
        """C major chord should have 3 notes."""
        chord = get_chord_midi('C', 'major', 4)
        self.assertEqual(len(chord), 3)
        self.assertEqual(chord[0], 60)  # C4

    def test_get_chord_midi_minor(self):
        """A minor chord should have 3 notes."""
        chord = get_chord_midi('A', 'minor', 4)
        self.assertEqual(len(chord), 3)

    def test_get_chord_name(self):
        """Chord name formatting."""
        self.assertEqual(get_chord_name('C', 'major'), 'C')
        self.assertEqual(get_chord_name('A', 'minor'), 'Am')
        self.assertEqual(get_chord_name('G', 'dom7'), 'G7')

    def test_build_progression_pop(self):
        """Pop progression should have 4 chords."""
        prog = build_progression('C', 'pop', 'major', 4)
        self.assertEqual(len(prog), 4)
        self.assertEqual(prog[0]['root'], 'C')

    def test_build_progression_blues(self):
        """12-bar blues should have 12 chords."""
        prog = build_progression('E', 'blues_12', 'major', 4)
        self.assertEqual(len(prog), 12)

    def test_generate_melody(self):
        """Melody generation should produce correct number of notes."""
        melody = generate_melody_from_scale('C', 'major', 4, length=16)
        self.assertEqual(len(melody), 16)

    def test_generate_bass_line(self):
        """Bass line should follow chord progression."""
        prog = build_progression('C', 'pop', 'major', 4)
        bass = generate_bass_line('C', 'major', prog, 2, notes_per_chord=4)
        self.assertEqual(len(bass), 16)  # 4 chords * 4 notes

    def test_list_functions(self):
        """List functions should return non-empty lists."""
        self.assertTrue(len(list_available_scales()) > 0)
        self.assertTrue(len(list_available_chord_types()) > 0)
        self.assertTrue(len(list_available_progressions()) > 0)
        self.assertTrue(len(list_available_rhythms()) > 0)

    def test_invalid_note_raises(self):
        """Invalid note should raise ValueError."""
        with self.assertRaises(ValueError):
            note_to_frequency('H', 4)

    def test_invalid_scale_raises(self):
        """Invalid scale should raise ValueError."""
        with self.assertRaises(ValueError):
            get_scale_notes('C', 'nonexistent', 4)


class TestMIDIGenerator(unittest.TestCase):
    """Test MIDI generation module."""

    def test_variable_length_encoding(self):
        """Variable length encoding test."""
        self.assertEqual(_encode_variable_length(0), b'\x00')
        self.assertEqual(_encode_variable_length(127), b'\x7f')
        self.assertEqual(_encode_variable_length(128), b'\x81\x00')

    def test_track_builder_empty(self):
        """Empty track should produce valid data."""
        builder = MIDITrackBuilder()
        data = builder.build()
        self.assertIsInstance(data, bytes)
        self.assertTrue(len(data) > 0)

    def test_track_builder_with_notes(self):
        """Track with notes should produce valid data."""
        builder = MIDITrackBuilder()
        builder.add_note(0, 480, 60, 100, 0)
        builder.add_note(480, 480, 64, 100, 0)
        data = builder.build()
        self.assertIsInstance(data, bytes)
        self.assertTrue(len(data) > 10)

    def test_file_builder(self):
        """MIDI file builder should produce valid file."""
        builder = MIDIFileBuilder()
        track = MIDITrackBuilder()
        track.add_note(0, 480, 60, 100, 0)
        builder.add_track(track.build())
        data = builder.build()
        self.assertTrue(data.startswith(b'MThd'))
        self.assertTrue(b'MTrk' in data)

    def test_music_generator_chords(self):
        """Music generator should produce chord track."""
        gen = MusicGenerator(bpm=120)
        track = gen.generate_chord_progression_track('C', 'pop')
        self.assertIsInstance(track, bytes)
        self.assertTrue(len(track) > 0)

    def test_music_generator_melody(self):
        """Music generator should produce melody track."""
        gen = MusicGenerator(bpm=120)
        track = gen.generate_melody_track('C', 'major', 5, 16)
        self.assertIsInstance(track, bytes)
        self.assertTrue(len(track) > 0)

    def test_music_generator_bass(self):
        """Music generator should produce bass track."""
        gen = MusicGenerator(bpm=120)
        track = gen.generate_bass_track('C', 'pop')
        self.assertIsInstance(track, bytes)
        self.assertTrue(len(track) > 0)

    def test_music_generator_drums(self):
        """Music generator should produce drum track."""
        gen = MusicGenerator(bpm=120)
        track = gen.generate_drum_track('straight_4_4', 2)
        self.assertIsInstance(track, bytes)
        self.assertTrue(len(track) > 0)

    def test_music_generator_full_song(self):
        """Full song generation should produce valid MIDI."""
        gen = MusicGenerator(bpm=120)
        data = gen.generate_full_song('C', 'major', 'pop', 120, True, True, True, 1)
        self.assertIsInstance(data, bytes)
        self.assertTrue(data.startswith(b'MThd'))

    def test_save_midi(self):
        """Save MIDI should create a valid file."""
        with tempfile.NamedTemporaryFile(suffix='.mid', delete=False) as f:
            path = f.name
        try:
            gen = MusicGenerator(bpm=120)
            data = gen.generate_full_song('C', 'major', 'pop')
            save_midi(data, path)
            self.assertTrue(os.path.exists(path))
            self.assertTrue(os.path.getsize(path) > 0)
        finally:
            os.unlink(path)

    def test_generate_and_save(self):
        """Generate and save should create a valid file."""
        with tempfile.NamedTemporaryFile(suffix='.mid', delete=False) as f:
            path = f.name
        try:
            result = generate_and_save(path, 'C', 'major', 'pop', 120, repeats=1)
            self.assertEqual(result, path)
            self.assertTrue(os.path.exists(path))
        finally:
            os.unlink(path)


class TestAudioSynthesis(unittest.TestCase):
    """Test audio synthesis module."""

    def test_sine_wave(self):
        """Sine wave should produce values between -1 and 1."""
        for freq in [220, 440, 880]:
            val = sine_wave(freq, 0.001)
            self.assertTrue(-1.0 <= val <= 1.0)

    def test_square_wave(self):
        """Square wave should be exactly -1 or 1."""
        val = square_wave(440, 0.001)
        self.assertTrue(val == 1.0 or val == -1.0)

    def test_sawtooth_wave(self):
        """Sawtooth wave should be between -1 and 1."""
        val = sawtooth_wave(440, 0.001)
        self.assertTrue(-1.0 <= val <= 1.0)

    def test_triangle_wave(self):
        """Triangle wave should be between -1 and 1."""
        val = triangle_wave(440, 0.001)
        self.assertTrue(-1.0 <= val <= 1.0)

    def test_adsr_envelope(self):
        """ADSR envelope should return 0 before attack."""
        env = ADSREnvelope(attack=0.01, decay=0.1, sustain=0.7, release=0.3)
        self.assertEqual(env.get_amplitude(-0.1, 1.0), 0.0)

    def test_adsr_envelope_sustain(self):
        """ADSR should sustain at correct level."""
        env = ADSREnvelope(attack=0.01, decay=0.1, sustain=0.7, release=0.3)
        amp = env.get_amplitude(0.5, 1.0)
        self.assertAlmostEqual(amp, 0.7, places=1)

    def test_adsr_envelope_release(self):
        """ADSR should decay to 0 after release."""
        env = ADSREnvelope(attack=0.01, decay=0.1, sustain=0.7, release=0.3)
        amp = env.get_amplitude(2.0, 1.0)
        self.assertEqual(amp, 0.0)

    def test_synth_note(self):
        """Synthesizer should produce note samples."""
        synth = Synthesizer()
        samples = synth.synthesize_note(60, 0.5, 'sine')
        self.assertIsInstance(samples, list)
        self.assertTrue(len(samples) > 0)
        # Check all values are in valid range
        for s in samples:
            self.assertTrue(-1.5 <= s <= 1.5)  # Allow some overshoot

    def test_synth_chord(self):
        """Synthesizer should produce chord samples."""
        synth = Synthesizer()
        samples = synth.synthesize_chord([60, 64, 67], 0.5, 'sine')
        self.assertIsInstance(samples, list)
        self.assertTrue(len(samples) > 0)

    def test_synth_drum(self):
        """Synthesizer should produce drum sounds."""
        synth = Synthesizer()
        for drum in ['kick', 'snare', 'hihat_closed']:
            samples = synth.synthesize_drum(drum, 0.2)
            self.assertIsInstance(samples, list)
            self.assertTrue(len(samples) > 0)

    def test_samples_to_wav(self):
        """WAV file creation test."""
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
            path = f.name
        try:
            samples = [0.5 * (i % 100) / 100 for i in range(1000)]
            result = samples_to_wav(samples, path)
            self.assertEqual(result, path)
            self.assertTrue(os.path.exists(path))
            # Check WAV header
            with open(path, 'rb') as f:
                header = f.read(4)
                self.assertEqual(header, b'RIFF')
        finally:
            os.unlink(path)


class TestTemplateManager(unittest.TestCase):
    """Test template system."""

    def test_builtin_templates_exist(self):
        """Built-in templates should be available."""
        mgr = TemplateManager()
        templates = mgr.list_templates()
        self.assertTrue(len(templates) >= 8)

    def test_get_template(self):
        """Should retrieve template by name."""
        mgr = TemplateManager()
        template = mgr.get_template('pop_upbeat')
        self.assertIsNotNone(template)
        self.assertEqual(template['root'], 'C')

    def test_get_nonexistent_template(self):
        """Non-existent template should return None."""
        mgr = TemplateManager()
        template = mgr.get_template('nonexistent')
        self.assertIsNone(template)

    def test_search_templates(self):
        """Search should find matching templates."""
        mgr = TemplateManager()
        results = mgr.search_templates('chill')
        self.assertTrue(len(results) > 0)

    def test_get_all_tags(self):
        """Should return list of tags."""
        mgr = TemplateManager()
        tags = mgr.get_all_tags()
        self.assertIsInstance(tags, list)
        self.assertTrue(len(tags) > 0)

    def test_filter_by_tag(self):
        """Filter by tag should work."""
        mgr = TemplateManager()
        templates = mgr.list_templates(tag='pop')
        for t in templates:
            self.assertIn('pop', t['tags'])

    def test_add_custom_template(self):
        """Adding custom template should work."""
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = TemplateManager(custom_dir=tmpdir)
            result = mgr.add_custom_template('test_template', {
                'root': 'G', 'scale': 'minor', 'progression': 'rock',
                'bpm': 140, 'description': 'Test template', 'tags': ['test'],
            })
            self.assertTrue(result)
            template = mgr.get_template('test_template')
            self.assertIsNotNone(template)


class TestAIBackend(unittest.TestCase):
    """Test AI backend module."""

    def test_config_from_dict(self):
        """Config should load from dict."""
        config = AIBackendConfig.from_dict({
            'provider': 'openai',
            'api_key': 'test_key',
            'model': 'gpt-4',
        })
        self.assertEqual(config.provider, 'openai')
        self.assertEqual(config.api_key, 'test_key')
        self.assertEqual(config.model, 'gpt-4')

    def test_config_to_dict(self):
        """Config should serialize to dict."""
        config = AIBackendConfig(api_key='test')
        d = config.to_dict()
        self.assertEqual(d['provider'], 'openai')
        self.assertTrue(d['has_api_key'])

    def test_client_without_key(self):
        """Client without API key should report unavailable."""
        config = AIBackendConfig(api_key='')
        client = AIClient(config)
        self.assertFalse(client.is_available())


class TestExport(unittest.TestCase):
    """Test export utilities."""

    def test_export_report(self):
        """Export report should create valid JSON."""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False, mode='w') as f:
            path = f.name

        try:
            results = {
                'total': 2, 'generated': 2, 'failed': 0,
                'elapsed_seconds': 1.5, 'files': ['a.mid', 'b.mid'],
                'errors': [], 'output_dir': '/tmp',
            }
            result = export_generation_report(results, path)
            self.assertEqual(result, path)
            with open(path, 'r') as f:
                report = json.load(f)
            self.assertEqual(report['summary']['total'], 2)
        finally:
            os.unlink(path)


if __name__ == '__main__':
    unittest.main(verbosity=2)
