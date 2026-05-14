"""
MusicForge - CLI Interface
命令行界面模块

Provides the main CLI entry point with rich terminal output,
interactive prompts, and batch processing capabilities.
"""

import sys
import os
import argparse
import json
import time
from typing import Optional, List

from . import __version__
from .theory import (
    list_available_scales, list_available_chord_types,
    list_available_progressions, list_available_rhythms,
    get_scale_notes, build_progression, note_to_frequency,
    CHORD_PROGRESSIONS, RHYTHM_PATTERNS, SCALES,
)
from .midi_gen import (
    MusicGenerator, generate_and_save, save_midi,
    MIDI_INSTRUMENTS, DRUM_MAP,
)
from .audio import (
    Synthesizer, samples_to_wav, generate_wav_from_midi_notes,
    ADSREnvelope, ENVELOPE_PRESETS, WAVEFORMS,
)
from .templates import TemplateManager, BUILTIN_TEMPLATES
from .ai_backend import AIClient, AIBackendConfig


# ──────────────────────────────────────────────
# Terminal Colors & Symbols
# ──────────────────────────────────────────────

class Style:
    """Terminal styling helpers."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'

    @staticmethod
    def bold(text: str) -> str:
        return f"{Style.BOLD}{text}{Style.RESET}"

    @staticmethod
    def green(text: str) -> str:
        return f"{Style.GREEN}{text}{Style.RESET}"

    @staticmethod
    def yellow(text: str) -> str:
        return f"{Style.YELLOW}{text}{Style.RESET}"

    @staticmethod
    def blue(text: str) -> str:
        return f"{Style.BLUE}{text}{Style.RESET}"

    @staticmethod
    def cyan(text: str) -> str:
        return f"{Style.CYAN}{text}{Style.RESET}"

    @staticmethod
    def red(text: str) -> str:
        return f"{Style.RED}{text}{Style.RESET}"

    @staticmethod
    def dim(text: str) -> str:
        return f"{Style.DIM}{text}{Style.RESET}"


# ──────────────────────────────────────────────
# Banner & Helpers
# ──────────────────────────────────────────────

BANNER = f"""
{Style.CYAN}╔══════════════════════════════════════════════════╗
║  🎵 MusicForge v{__version__}                          ║
║  Lightweight AI Music Generation Studio CLI     ║
║  轻量级AI音乐生成工作室CLI工具                    ║
╚══════════════════════════════════════════════════╝{Style.RESET}
"""


def print_banner():
    """Print the MusicForge banner."""
    print(BANNER)


def print_success(msg: str):
    print(f"  {Style.GREEN}✓{Style.RESET} {msg}")


def print_error(msg: str):
    print(f"  {Style.RED}✗{Style.RESET} {msg}")


def print_info(msg: str):
    print(f"  {Style.BLUE}ℹ{Style.RESET} {msg}")


def print_warning(msg: str):
    print(f"  {Style.YELLOW}⚠{Style.RESET} {msg}")


def print_header(msg: str):
    print(f"\n  {Style.BOLD}{Style.CYAN}── {msg} ──{Style.RESET}\n")


def print_table(headers: List[str], rows: List[List[str]], col_widths: Optional[List[int]] = None):
    """Print a formatted table."""
    if not col_widths:
        col_widths = [max(len(str(h)), max(len(str(row[i])) for row in rows)) + 2
                      for i, h in enumerate(headers)]

    # Header
    header_line = ""
    for i, h in enumerate(headers):
        header_line += f"  {Style.BOLD}{str(h).ljust(col_widths[i])}{Style.RESET}"
    print(f"  {header_line}")

    # Separator
    sep = "  " + "─" * (sum(col_widths) + len(col_widths) * 2 - 2)
    print(f"  {Style.DIM}{sep}{Style.RESET}")

    # Rows
    for row in rows:
        row_line = ""
        for i, cell in enumerate(row):
            row_line += f"  {str(cell).ljust(col_widths[i])}"
        print(f"  {row_line}")


# ──────────────────────────────────────────────
# CLI Commands
# ──────────────────────────────────────────────

def cmd_generate(args):
    """Generate music from parameters or template."""
    print_banner()
    print_header("🎵 Music Generation")

    template_mgr = TemplateManager()

    if args.template:
        template = template_mgr.get_template(args.template)
        if not template:
            print_error(f"Template '{args.template}' not found")
            print_info(f"Available templates: {', '.join(t['name'] for t in template_mgr.list_templates())}")
            return 1

        print_info(f"Using template: {Style.bold(template['name'])} - {template.get('description', '')}")
        root = template.get('root', 'C')
        scale = template.get('scale', 'major')
        progression = template.get('progression', 'pop')
        bpm = template.get('bpm', 120)
        repeats = template.get('repeats', 2)
        include_melody = template.get('include_melody', True)
        include_bass = template.get('include_bass', True)
        include_drums = template.get('include_drums', True)
    else:
        root = args.root.upper()
        scale = args.scale
        progression = args.progression
        bpm = args.bpm
        repeats = args.repeats
        include_melody = not args.no_melody
        include_bass = not args.no_bass
        include_drums = not args.no_drums

    # Validate parameters
    if scale not in SCALES:
        print_error(f"Invalid scale: {scale}")
        print_info(f"Available scales: {', '.join(list_available_scales())}")
        return 1

    if progression not in CHORD_PROGRESSIONS:
        print_error(f"Invalid progression: {progression}")
        print_info(f"Available progressions: {', '.join(list_available_progressions())}")
        return 1

    # Determine output
    output_dir = args.output or '.'
    os.makedirs(output_dir, exist_ok=True)
    base_name = args.name or f"{root}_{scale}_{progression}"

    print_info(f"Key: {Style.bold(root)} | Scale: {Style.bold(scale)} | "
               f"Progression: {Style.bold(progression)} | BPM: {Style.bold(bpm)}")
    print_info(f"Tracks: melody={'✓' if include_melody else '✗'} "
               f"bass={'✓' if include_bass else '✗'} "
               f"drums={'✓' if include_drums else '✗'}")

    # Generate MIDI
    print_info("Generating MIDI...")
    start_time = time.time()

    try:
        midi_path = generate_and_save(
            os.path.join(output_dir, f"{base_name}.mid"),
            root=root, scale_name=scale, progression_name=progression,
            bpm=bpm, include_melody=include_melody,
            include_bass=include_bass, include_drums=include_drums,
            repeats=repeats,
        )
        elapsed = time.time() - start_time
        print_success(f"MIDI generated: {midi_path} ({elapsed:.2f}s)")
    except Exception as e:
        print_error(f"MIDI generation failed: {e}")
        return 1

    # Generate WAV if requested
    if args.wav:
        print_info("Generating WAV audio...")
        try:
            generator = MusicGenerator(bpm=bpm)
            midi_data = generator.generate_full_song(
                root, scale, progression, bpm,
                include_melody, include_bass, include_drums, repeats
            )

            # Convert MIDI to WAV using synthesizer
            synth = Synthesizer()
            all_samples = []
            beat_dur = 60.0 / bpm

            # Generate chord track audio
            prog = build_progression(root, progression, scale, 4)
            for _ in range(repeats):
                for chord in prog:
                    chord_samples = synth.synthesize_chord(
                        chord['midi'], 4 * beat_dur, 'triangle',
                        ENVELOPE_PRESETS.get('piano'), 0.4
                    )
                    all_samples.extend(chord_samples)

            wav_path = os.path.join(output_dir, f"{base_name}.wav")
            samples_to_wav(all_samples, wav_path)
            print_success(f"WAV generated: {wav_path}")
        except Exception as e:
            print_warning(f"WAV generation failed: {e}")

    print_header("✅ Generation Complete")
    print_success(f"Output directory: {os.path.abspath(output_dir)}")
    return 0


def cmd_list(args):
    """List available resources."""
    print_banner()

    if args.type == 'scales':
        print_header("🎼 Available Scales")
        rows = []
        for name, intervals in SCALES.items():
            rows.append([name, str(len(intervals)), str(intervals)])
        print_table(['Scale', 'Notes', 'Intervals'], rows)

    elif args.type == 'progressions':
        print_header("🎶 Available Chord Progressions")
        rows = []
        for name, info in CHORD_PROGRESSIONS.items():
            rows.append([name, info['description'], info['mood']])
        print_table(['Name', 'Description', 'Mood'], rows)

    elif args.type == 'instruments':
        print_header("🎹 Available MIDI Instruments")
        rows = []
        for name, program in sorted(MIDI_INSTRUMENTS.items()):
            rows.append([name, str(program)])
        print_table(['Name', 'Program #'], rows)

    elif args.type == 'templates':
        print_header("📋 Available Templates")
        template_mgr = TemplateManager()
        templates = template_mgr.list_templates(args.tag)
        if not templates:
            print_info("No templates found.")
            return 0
        rows = []
        for t in templates:
            rows.append([t['name'], t['key'], t['scale'], str(t['bpm']), ', '.join(t['tags'][:3])])
        print_table(['Name', 'Key', 'Scale', 'BPM', 'Tags'], rows)

    elif args.type == 'waveforms':
        print_header("🔊 Available Waveforms")
        rows = [[name] for name in WAVEFORMS.keys()]
        print_table(['Waveform'], rows)

    elif args.type == 'envelopes':
        print_header("📦 Available Envelopes")
        rows = []
        for name, env in ENVELOPE_PRESETS.items():
            rows.append([name, f"A={env.attack:.3f} D={env.decay:.3f} S={env.sustain:.1f} R={env.release:.3f}"])
        print_table(['Name', 'ADSR Parameters'], rows)

    elif args.type == 'rhythms':
        print_header("🥁 Available Rhythm Patterns")
        rows = []
        for name, info in RHYTHM_PATTERNS.items():
            rows.append([name, info['time_signature'], info['description']])
        print_table(['Name', 'Time Sig', 'Description'], rows)

    else:
        print_error(f"Unknown type: {args.type}")
        print_info("Available types: scales, progressions, instruments, templates, waveforms, envelopes, rhythms")
        return 1

    return 0


def cmd_info(args):
    """Display music theory information."""
    print_banner()
    print_header("🎵 Music Theory Info")

    if args.note:
        freq = note_to_frequency(args.note.upper(), args.octave)
        print_info(f"Note: {Style.bold(args.note.upper())}{args.octave} → Frequency: {Style.bold(f'{freq:.2f} Hz')}")

    if args.scale:
        root = args.root.upper() if args.root else 'C'
        notes = get_scale_notes(root, args.scale, args.octave)
        note_str = ' '.join(f"{n}{o}" for n, o in notes)
        print_info(f"Scale: {Style.bold(f'{root} {args.scale}')} → {note_str}")

    if args.progression:
        root = args.root.upper() if args.root else 'C'
        prog = build_progression(root, args.progression, 'major', 4)
        chord_str = ' → '.join(c['name'] for c in prog)
        print_info(f"Progression: {Style.bold(args.progression)} in {root} → {chord_str}")

    return 0


def cmd_batch(args):
    """Batch generate music from multiple templates."""
    print_banner()
    print_header("📦 Batch Generation")

    template_mgr = TemplateManager()

    if args.all:
        templates = template_mgr.list_templates()
    elif args.templates:
        templates = []
        for name in args.templates:
            t = template_mgr.get_template(name)
            if t:
                templates.append({'name': name, **t})
            else:
                print_warning(f"Template '{name}' not found, skipping")
    else:
        print_error("Specify --all or --templates")
        return 1

    if not templates:
        print_error("No templates to process")
        return 1

    output_dir = args.output or './batch_output'
    os.makedirs(output_dir, exist_ok=True)

    success_count = 0
    for i, template in enumerate(templates, 1):
        name = template['name']
        print_info(f"[{i}/{len(templates)}] Generating: {Style.bold(name)}...")

        try:
            base_name = name.replace(' ', '_')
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
            print_success(f"  → {midi_path}")
            success_count += 1
        except Exception as e:
            print_error(f"  → Failed: {e}")

    print_header("📊 Batch Summary")
    print_success(f"Generated: {success_count}/{len(templates)}")
    print_info(f"Output: {os.path.abspath(output_dir)}")
    return 0


def cmd_ai(args):
    """AI-powered music generation."""
    print_banner()
    print_header("🤖 AI Music Generation")

    config = AIBackendConfig.from_env()
    if args.api_key:
        config.api_key = args.api_key
    if args.model:
        config.model = args.model
    if args.base_url:
        config.base_url = args.base_url

    client = AIClient(config)

    if not client.is_available():
        print_warning("No API key configured. Set MUSICFORGE_AI_API_KEY or use --api-key")
        print_info("AI generation requires an OpenAI-compatible API endpoint")
        print_info("Falling back to algorithmic generation...")
        return cmd_generate(args)

    print_info(f"AI Backend: {Style.bold(config.provider)} | Model: {Style.bold(config.model)}")

    if args.task == 'chords':
        print_info("Generating chord progression with AI...")
        result = client.generate_chord_progression(
            root=args.root.upper(),
            scale=args.scale,
            mood=args.mood,
        )
        if result:
            print_success("AI generated progression:")
            print(json.dumps(result, indent=2))
        else:
            print_error("AI generation failed")

    elif args.task == 'melody':
        print_info("Generating melody with AI...")
        result = client.generate_melody(
            root=args.root.upper(),
            scale=args.scale,
            mood=args.mood,
            length=args.length,
        )
        if result:
            print_success("AI generated melody:")
            print(json.dumps(result, indent=2))
        else:
            print_error("AI generation failed")

    elif args.task == 'arrangement':
        print_info("Generating arrangement with AI...")
        result = client.generate_arrangement(
            genre=args.genre,
            mood=args.mood,
            duration=args.duration,
        )
        if result:
            print_success("AI generated arrangement:")
            print(json.dumps(result, indent=2))
        else:
            print_error("AI generation failed")

    return 0


def cmd_version(args):
    """Show version information."""
    print(f"MusicForge v{__version__}")
    print(f"Python {sys.version.split()[0]}")
    return 0


# ──────────────────────────────────────────────
# Argument Parser
# ──────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    """Build the main argument parser."""
    parser = argparse.ArgumentParser(
        prog='musicforge',
        description='🎵 MusicForge - Lightweight AI Music Generation Studio CLI',
        epilog='Examples:\n'
               '  musicforge generate --root C --scale major --progression pop --bpm 120\n'
               '  musicforge generate --template lofi_chill --output ./music\n'
               '  musicforge list --type templates\n'
               '  musicforge batch --all --output ./batch_output\n'
               '  musicforge info --scale minor --root A\n',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument('-v', '--version', action='version', version=f'MusicForge v{__version__}')

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # ── generate ──
    gen_parser = subparsers.add_parser('generate', help='Generate music', aliases=['gen'])
    gen_parser.add_argument('-r', '--root', default='C', help='Root key note (default: C)')
    gen_parser.add_argument('-s', '--scale', default='major', help='Scale name (default: major)')
    gen_parser.add_argument('-p', '--progression', default='pop', help='Chord progression (default: pop)')
    gen_parser.add_argument('-b', '--bpm', type=float, default=120, help='Tempo in BPM (default: 120)')
    gen_parser.add_argument('--repeats', type=int, default=2, help='Number of repeats (default: 2)')
    gen_parser.add_argument('-t', '--template', help='Use a built-in template')
    gen_parser.add_argument('-n', '--name', help='Output file name (without extension)')
    gen_parser.add_argument('-o', '--output', help='Output directory')
    gen_parser.add_argument('--wav', action='store_true', help='Also generate WAV audio')
    gen_parser.add_argument('--no-melody', action='store_true', help='Exclude melody track')
    gen_parser.add_argument('--no-bass', action='store_true', help='Exclude bass track')
    gen_parser.add_argument('--no-drums', action='store_true', help='Exclude drum track')
    gen_parser.set_defaults(func=cmd_generate)

    # ── list ──
    list_parser = subparsers.add_parser('list', help='List available resources')
    list_parser.add_argument('type', choices=[
        'scales', 'progressions', 'instruments', 'templates',
        'waveforms', 'envelopes', 'rhythms'
    ], help='Resource type to list')
    list_parser.add_argument('--tag', help='Filter templates by tag')
    list_parser.set_defaults(func=cmd_list)

    # ── info ──
    info_parser = subparsers.add_parser('info', help='Display music theory info')
    info_parser.add_argument('--note', help='Note name to look up')
    info_parser.add_argument('--octave', type=int, default=4, help='Octave (default: 4)')
    info_parser.add_argument('--scale', help='Scale to display')
    info_parser.add_argument('--root', help='Root note for scale/progression')
    info_parser.add_argument('--progression', help='Chord progression to display')
    info_parser.set_defaults(func=cmd_info)

    # ── batch ──
    batch_parser = subparsers.add_parser('batch', help='Batch generate from templates')
    batch_parser.add_argument('--all', action='store_true', help='Generate all templates')
    batch_parser.add_argument('--templates', nargs='+', help='Specific template names')
    batch_parser.add_argument('-o', '--output', help='Output directory')
    batch_parser.set_defaults(func=cmd_batch)

    # ── ai ──
    ai_parser = subparsers.add_parser('ai', help='AI-powered music generation')
    ai_parser.add_argument('task', choices=['chords', 'melody', 'arrangement'], help='AI generation task')
    ai_parser.add_argument('-r', '--root', default='C', help='Root key note')
    ai_parser.add_argument('-s', '--scale', default='major', help='Scale name')
    ai_parser.add_argument('--mood', default='uplifting', help='Desired mood')
    ai_parser.add_argument('--genre', default='pop', help='Music genre')
    ai_parser.add_argument('--length', type=int, default=16, help='Melody length')
    ai_parser.add_argument('--duration', type=int, default=120, help='Duration in seconds')
    ai_parser.add_argument('--api-key', help='API key for AI backend')
    ai_parser.add_argument('--model', help='AI model name')
    ai_parser.add_argument('--base-url', help='AI API base URL')
    ai_parser.set_defaults(func=cmd_ai)

    # ── version ──
    subparsers.add_parser('version', help='Show version')

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.command:
        print_banner()
        parser.print_help()
        return 0

    if args.command == 'version':
        return cmd_version(args)

    if hasattr(args, 'func'):
        try:
            return args.func(args)
        except KeyboardInterrupt:
            print(f"\n{Style.YELLOW}  Interrupted by user{Style.RESET}")
            return 130
        except Exception as e:
            print_error(f"Unexpected error: {e}")
            return 1
    else:
        parser.print_help()
        return 0


if __name__ == '__main__':
    sys.exit(main())
