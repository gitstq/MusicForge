"""
MusicForge - Template System
模板系统模块

Provides built-in music templates and custom template management
for quick music generation with predefined configurations.
"""

import json
import os
from typing import Dict, List, Optional


# ──────────────────────────────────────────────
# Built-in Templates
# ──────────────────────────────────────────────

BUILTIN_TEMPLATES: Dict[str, Dict] = {
    'pop_upbeat': {
        'name': 'Pop Upbeat',
        'description': 'Upbeat pop song with catchy chords and melody',
        'root': 'C',
        'scale': 'major',
        'progression': 'pop',
        'bpm': 128,
        'include_melody': True,
        'include_bass': True,
        'include_drums': True,
        'repeats': 3,
        'waveform': 'triangle',
        'envelope': 'piano',
        'tags': ['pop', 'upbeat', 'happy', 'energetic'],
    },
    'lofi_chill': {
        'name': 'Lo-Fi Chill',
        'description': 'Relaxed lo-fi hip hop vibes',
        'root': 'D',
        'scale': 'minor',
        'progression': 'lofi',
        'bpm': 82,
        'include_melody': True,
        'include_bass': True,
        'include_drums': True,
        'repeats': 4,
        'waveform': 'sine',
        'envelope': 'pad',
        'tags': ['lofi', 'chill', 'relaxing', 'study'],
    },
    'epic_cinematic': {
        'name': 'Epic Cinematic',
        'description': 'Grand cinematic orchestral feel',
        'root': 'D',
        'scale': 'minor',
        'progression': 'epic',
        'bpm': 100,
        'include_melody': True,
        'include_bass': True,
        'include_drums': True,
        'repeats': 2,
        'waveform': 'triangle',
        'envelope': 'pad',
        'tags': ['epic', 'cinematic', 'dramatic', 'orchestral'],
    },
    'jazz_smooth': {
        'name': 'Smooth Jazz',
        'description': 'Smooth jazz with ii-V-I progressions',
        'root': 'F',
        'scale': 'major',
        'progression': 'jazz_ii_v_i',
        'bpm': 95,
        'include_melody': True,
        'include_bass': True,
        'include_drums': False,
        'repeats': 4,
        'waveform': 'sine',
        'envelope': 'organ',
        'tags': ['jazz', 'smooth', 'sophisticated', 'relaxing'],
    },
    'rock_energy': {
        'name': 'Rock Energy',
        'description': 'High energy rock with power chords',
        'root': 'E',
        'scale': 'minor',
        'progression': 'rock',
        'bpm': 140,
        'include_melody': True,
        'include_bass': True,
        'include_drums': True,
        'repeats': 3,
        'waveform': 'sawtooth',
        'envelope': 'guitar',
        'tags': ['rock', 'energy', 'powerful', 'guitar'],
    },
    'emotional_ballad': {
        'name': 'Emotional Ballad',
        'description': 'Heartfelt emotional ballad',
        'root': 'A',
        'scale': 'minor',
        'progression': 'emotional',
        'bpm': 72,
        'include_melody': True,
        'include_bass': True,
        'include_drums': False,
        'repeats': 2,
        'waveform': 'sine',
        'envelope': 'piano',
        'tags': ['emotional', 'ballad', 'sad', 'piano'],
    },
    'blues_classic': {
        'name': 'Classic Blues',
        'description': '12-bar blues with authentic feel',
        'root': 'E',
        'scale': 'blues',
        'progression': 'blues_12',
        'bpm': 90,
        'include_melody': True,
        'include_bass': True,
        'include_drums': True,
        'repeats': 2,
        'waveform': 'sawtooth',
        'envelope': 'guitar',
        'tags': ['blues', 'classic', 'raw', 'guitar'],
    },
    'ambient_pad': {
        'name': 'Ambient Pad',
        'description': 'Atmospheric ambient soundscape',
        'root': 'C',
        'scale': 'lydian',
        'progression': 'emotional',
        'bpm': 60,
        'include_melody': True,
        'include_bass': True,
        'include_drums': False,
        'repeats': 3,
        'waveform': 'sine',
        'envelope': 'pad',
        'tags': ['ambient', 'atmospheric', 'meditation', 'pad'],
    },
    'sad_pop': {
        'name': 'Sad Pop',
        'description': 'Melancholic pop with nostalgic feel',
        'root': 'G',
        'scale': 'major',
        'progression': 'sad_pop',
        'bpm': 88,
        'include_melody': True,
        'include_bass': True,
        'include_drums': True,
        'repeats': 3,
        'waveform': 'triangle',
        'envelope': 'piano',
        'tags': ['sad', 'pop', 'nostalgic', 'emotional'],
    },
    'electronic_dance': {
        'name': 'Electronic Dance',
        'description': 'Upbeat electronic dance track',
        'root': 'A',
        'scale': 'minor',
        'progression': 'pop',
        'bpm': 128,
        'include_melody': True,
        'include_bass': True,
        'include_drums': True,
        'repeats': 4,
        'waveform': 'square',
        'envelope': 'lead',
        'tags': ['electronic', 'dance', 'edm', 'energetic'],
    },
}


# ──────────────────────────────────────────────
# Template Manager
# ──────────────────────────────────────────────

class TemplateManager:
    """Manages music generation templates."""

    def __init__(self, custom_dir: Optional[str] = None):
        self._templates = dict(BUILTIN_TEMPLATES)
        self._custom_dir = custom_dir
        if custom_dir:
            self._load_custom_templates(custom_dir)

    def _load_custom_templates(self, directory: str):
        """Load custom templates from a directory."""
        if not os.path.isdir(directory):
            return

        for filename in os.listdir(directory):
            if filename.endswith('.json'):
                filepath = os.path.join(directory, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        template = json.load(f)
                    name = template.get('name', filename[:-5])
                    self._templates[name] = template
                except (json.JSONDecodeError, IOError):
                    continue

    def list_templates(self, tag: Optional[str] = None) -> List[Dict]:
        """List all available templates, optionally filtered by tag."""
        templates = []
        for name, template in self._templates.items():
            if tag and tag not in template.get('tags', []):
                continue
            templates.append({
                'name': name,
                'description': template.get('description', ''),
                'bpm': template.get('bpm', 120),
                'key': template.get('root', 'C'),
                'scale': template.get('scale', 'major'),
                'tags': template.get('tags', []),
            })
        return templates

    def get_template(self, name: str) -> Optional[Dict]:
        """Get a template by name."""
        return self._templates.get(name)

    def add_custom_template(self, name: str, template: Dict, save: bool = True) -> bool:
        """Add a custom template."""
        if not name or not template:
            return False

        template['name'] = name
        self._templates[name] = template

        if save and self._custom_dir:
            os.makedirs(self._custom_dir, exist_ok=True)
            filepath = os.path.join(self._custom_dir, f"{name}.json")
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(template, f, indent=2, ensure_ascii=False)
                return True
            except IOError:
                return False

        return True

    def remove_template(self, name: str) -> bool:
        """Remove a custom template."""
        if name in BUILTIN_TEMPLATES:
            return False  # Cannot remove built-in templates

        if name in self._templates:
            del self._templates[name]

            if self._custom_dir:
                filepath = os.path.join(self._custom_dir, f"{name}.json")
                if os.path.exists(filepath):
                    os.remove(filepath)

            return True

        return False

    def search_templates(self, query: str) -> List[Dict]:
        """Search templates by name, description, or tags."""
        query = query.lower()
        results = []

        for name, template in self._templates.items():
            searchable = f"{name} {template.get('description', '')} {' '.join(template.get('tags', []))}"
            if query in searchable.lower():
                results.append({
                    'name': name,
                    'description': template.get('description', ''),
                    'bpm': template.get('bpm', 120),
                    'key': template.get('root', 'C'),
                    'scale': template.get('scale', 'major'),
                    'tags': template.get('tags', []),
                })

        return results

    def get_all_tags(self) -> List[str]:
        """Get all unique tags across templates."""
        tags = set()
        for template in self._templates.values():
            tags.update(template.get('tags', []))
        return sorted(tags)
