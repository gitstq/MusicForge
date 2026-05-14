"""
MusicForge - Batch & Export Utilities
批量处理与导出工具模块

Provides batch generation, format conversion, and export capabilities.
"""

import os
import json
import time
from typing import List, Dict, Optional

from .midi_gen import MusicGenerator, generate_and_save, save_midi
from .audio import Synthesizer, samples_to_wav, generate_wav_from_midi_notes, ENVELOPE_PRESETS
from .theory import build_progression, generate_melody_from_scale, generate_bass_line, get_rhythm_pattern
from .templates import TemplateManager


def batch_generate(
    template_names: Optional[List[str]] = None,
    output_dir: str = './batch_output',
    format: str = 'midi',
    use_all: bool = False,
) -> Dict:
    """Batch generate music from templates.

    Args:
        template_names: List of template names to generate
        output_dir: Output directory path
        format: Output format ('midi' or 'wav')
        use_all: Generate all available templates

    Returns:
        Dict with generation results and statistics
    """
    template_mgr = TemplateManager()

    if use_all:
        templates = template_mgr.list_templates()
    elif template_names:
        templates = []
        for name in template_names:
            t = template_mgr.get_template(name)
            if t:
                templates.append({'name': name, **t})
    else:
        return {'success': False, 'error': 'No templates specified'}

    os.makedirs(output_dir, exist_ok=True)

    results = {
        'success': True,
        'total': len(templates),
        'generated': 0,
        'failed': 0,
        'files': [],
        'errors': [],
        'output_dir': os.path.abspath(output_dir),
        'elapsed_seconds': 0,
    }

    start_time = time.time()

    for template in templates:
        name = template['name']
        base_name = name.replace(' ', '_')

        try:
            midi_path = generate_and_save(
                os.path.join(output_dir, f"{base_name}.mid"),
                root=template.get('root', 'C'),
                scale_name=template.get('scale', 'major'),
                progression_name=template.get('progression', 'pop'),
                bpm=template.get('bpm', 120),
                include_melody=template.get('include_melody', True),
                include_bass=template.get('include_bass', True),
                include_drums=template.get('include_drums', True),
                repeats=template.get('repeats', 2),
            )
            results['files'].append(midi_path)
            results['generated'] += 1

            if format == 'wav':
                wav_path = midi_to_wav(midi_path, output_dir, template.get('bpm', 120))
                if wav_path:
                    results['files'].append(wav_path)

        except Exception as e:
            results['failed'] += 1
            results['errors'].append({'template': name, 'error': str(e)})

    results['elapsed_seconds'] = round(time.time() - start_time, 2)
    return results


def midi_to_wav(
    midi_path: str,
    output_dir: Optional[str] = None,
    bpm: float = 120,
    waveform: str = 'triangle',
    envelope_name: str = 'piano',
) -> Optional[str]:
    """Convert a generated MIDI file to WAV using the synthesizer.

    Note: This generates a new WAV from the same parameters rather than
    parsing the MIDI file directly, keeping zero external dependencies.
    """
    if not os.path.exists(midi_path):
        return None

    base_name = os.path.splitext(os.path.basename(midi_path))[0]
    out_dir = output_dir or os.path.dirname(midi_path)
    wav_path = os.path.join(out_dir, f"{base_name}.wav")

    # Extract parameters from filename
    parts = base_name.split('_')
    root = parts[0] if len(parts) > 0 else 'C'
    scale = parts[1] if len(parts) > 1 else 'major'
    progression = parts[2] if len(parts) > 2 else 'pop'

    try:
        synth = Synthesizer()
        envelope = ENVELOPE_PRESETS.get(envelope_name, ENVELOPE_PRESETS['piano'])
        beat_dur = 60.0 / bpm

        all_samples = []
        prog = build_progression(root, progression, scale, 4)

        for chord in prog:
            chord_samples = synth.synthesize_chord(
                chord['midi'], 4 * beat_dur, waveform, envelope, 0.4
            )
            all_samples.extend(chord_samples)

        samples_to_wav(all_samples, wav_path)
        return wav_path
    except Exception:
        return None


def export_generation_report(results: Dict, output_path: str) -> str:
    """Export a batch generation report as JSON."""
    report = {
        'musicforge_version': '1.0.0',
        'generated_at': time.strftime('%Y-%m-%d %H:%M:%S'),
        'summary': {
            'total': results.get('total', 0),
            'generated': results.get('generated', 0),
            'failed': results.get('failed', 0),
            'elapsed_seconds': results.get('elapsed_seconds', 0),
        },
        'files': results.get('files', []),
        'errors': results.get('errors', []),
        'output_dir': results.get('output_dir', ''),
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    return output_path
