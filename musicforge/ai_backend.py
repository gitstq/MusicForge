"""
MusicForge - AI Backend Module
AI后端模块

Provides AI-powered music generation capabilities through multiple LLM backends.
Supports OpenAI-compatible APIs, local models, and custom endpoints.
"""

import json
import os
import urllib.request
import urllib.error
from typing import Dict, List, Optional, Any


# ──────────────────────────────────────────────
# AI Backend Configuration
# ──────────────────────────────────────────────

class AIBackendConfig:
    """Configuration for AI music generation backend."""

    def __init__(
        self,
        provider: str = 'openai',
        api_key: str = '',
        base_url: str = 'https://api.openai.com/v1',
        model: str = 'gpt-4o-mini',
        max_tokens: int = 2048,
        temperature: float = 0.8,
    ):
        self.provider = provider
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY', '')
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature

    def to_dict(self) -> Dict:
        """Serialize config to dict (excluding sensitive data)."""
        return {
            'provider': self.provider,
            'base_url': self.base_url,
            'model': self.model,
            'max_tokens': self.max_tokens,
            'temperature': self.temperature,
            'has_api_key': bool(self.api_key),
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'AIBackendConfig':
        """Deserialize config from dict."""
        return cls(
            provider=data.get('provider', 'openai'),
            api_key=data.get('api_key', ''),
            base_url=data.get('base_url', 'https://api.openai.com/v1'),
            model=data.get('model', 'gpt-4o-mini'),
            max_tokens=data.get('max_tokens', 2048),
            temperature=data.get('temperature', 0.8),
        )

    @classmethod
    def from_env(cls) -> 'AIBackendConfig':
        """Create config from environment variables."""
        return cls(
            provider=os.environ.get('MUSICFORGE_AI_PROVIDER', 'openai'),
            api_key=os.environ.get('MUSICFORGE_AI_API_KEY', '') or os.environ.get('OPENAI_API_KEY', ''),
            base_url=os.environ.get('MUSICFORGE_AI_BASE_URL', 'https://api.openai.com/v1'),
            model=os.environ.get('MUSICFORGE_AI_MODEL', 'gpt-4o-mini'),
            max_tokens=int(os.environ.get('MUSICFORGE_AI_MAX_TOKENS', '2048')),
            temperature=float(os.environ.get('MUSICFORGE_AI_TEMPERATURE', '0.8')),
        )


# ──────────────────────────────────────────────
# Music Generation Prompts
# ──────────────────────────────────────────────

MUSIC_PROMPTS = {
    'chord_progression': """You are a music theory expert. Generate a chord progression in JSON format.

Requirements:
- Root key: {root}
- Scale: {scale}
- Mood: {mood}
- Number of chords: {num_chords}

Return ONLY valid JSON in this exact format (no markdown, no explanation):
{{
  "name": "progression name",
  "mood": "description of mood",
  "chords": [
    {{"root": "C", "type": "major", "duration_beats": 4}},
    {{"root": "G", "type": "major", "duration_beats": 4}},
    {{"root": "Am", "type": "minor", "duration_beats": 4}},
    {{"root": "F", "type": "major", "duration_beats": 4}}
  ]
}}""",

    'melody': """You are a music composition expert. Generate a melody in JSON format.

Requirements:
- Root key: {root}
- Scale: {scale}
- Mood: {mood}
- Length: {length} notes
- Rhythm: {rhythm}

Return ONLY valid JSON in this exact format (no markdown, no explanation):
{{
  "name": "melody description",
  "notes": [
    {{"midi": 60, "duration_beats": 0.5, "velocity": 0.9}},
    {{"midi": 64, "duration_beats": 0.5, "velocity": 0.85}},
    {{"midi": 67, "duration_beats": 1.0, "velocity": 1.0}}
  ]
}}

MIDI note numbers: C4=60, D4=62, E4=64, F4=65, G4=67, A4=69, B4=71""",

    'arrangement': """You are a music arrangement expert. Create an arrangement suggestion in JSON format.

Requirements:
- Genre: {genre}
- Mood: {mood}
- Duration: {duration} seconds
- Instruments: {instruments}

Return ONLY valid JSON in this exact format (no markdown, no explanation):
{{
  "genre": "{genre}",
  "tempo_bpm": 120,
  "time_signature": "4/4",
  "key": "C",
  "scale": "major",
  "sections": [
    {{
      "name": "intro",
      "duration_bars": 4,
      "instruments": ["piano", "pad"],
      "dynamics": "piano",
      "description": "Gentle piano intro with pad"
    }},
    {{
      "name": "verse",
      "duration_bars": 8,
      "instruments": ["piano", "bass", "drums"],
      "dynamics": "mezzo-forte",
      "description": "Main verse with full rhythm section"
    }}
  ]
}}""",
}


# ──────────────────────────────────────────────
# AI Client
# ──────────────────────────────────────────────

class AIClient:
    """AI client for music generation tasks."""

    def __init__(self, config: Optional[AIBackendConfig] = None):
        self.config = config or AIBackendConfig.from_env()
        self._validate_config()

    def _validate_config(self):
        """Validate the configuration."""
        if not self.config.api_key:
            # Allow operation without API key (offline mode)
            pass

    def _make_request(self, messages: List[Dict]) -> Optional[str]:
        """Make an API request to the AI backend."""
        if not self.config.api_key:
            return None

        url = f"{self.config.base_url}/chat/completions"
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.config.api_key}',
        }
        payload = {
            'model': self.config.model,
            'messages': messages,
            'max_tokens': self.config.max_tokens,
            'temperature': self.config.temperature,
        }

        try:
            data = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(url, data=data, headers=headers, method='POST')
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result['choices'][0]['message']['content']
        except urllib.error.URLError as e:
            raise ConnectionError(f"AI API request failed: {e}")
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            raise ValueError(f"Invalid AI API response: {e}")
        except Exception as e:
            raise RuntimeError(f"AI API error: {e}")

    def _parse_json_response(self, response: str) -> Optional[Dict]:
        """Parse JSON from AI response, handling markdown code blocks."""
        if not response:
            return None

        # Try direct parse
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        # Try extracting from markdown code block
        if '```' in response:
            start = response.find('```') + 3
            if response[start:start + 4] == 'json':
                start += 4
            end = response.find('```', start)
            if end > start:
                try:
                    return json.loads(response[start:end].strip())
                except json.JSONDecodeError:
                    pass

        # Try finding JSON object
        start = response.find('{')
        end = response.rfind('}')
        if start >= 0 and end > start:
            try:
                return json.loads(response[start:end + 1])
            except json.JSONDecodeError:
                pass

        return None

    def generate_chord_progression(
        self,
        root: str = 'C',
        scale: str = 'major',
        mood: str = 'uplifting',
        num_chords: int = 4,
    ) -> Optional[Dict]:
        """Generate a chord progression using AI."""
        prompt = MUSIC_PROMPTS['chord_progression'].format(
            root=root, scale=scale, mood=mood, num_chords=num_chords
        )
        messages = [
            {'role': 'system', 'content': 'You are a music theory expert. Always respond with valid JSON only.'},
            {'role': 'user', 'content': prompt},
        ]

        response = self._make_request(messages)
        return self._parse_json_response(response) if response else None

    def generate_melody(
        self,
        root: str = 'C',
        scale: str = 'major',
        mood: str = 'uplifting',
        length: int = 16,
        rhythm: str = 'mixed',
    ) -> Optional[Dict]:
        """Generate a melody using AI."""
        prompt = MUSIC_PROMPTS['melody'].format(
            root=root, scale=scale, mood=mood, length=length, rhythm=rhythm
        )
        messages = [
            {'role': 'system', 'content': 'You are a music composition expert. Always respond with valid JSON only.'},
            {'role': 'user', 'content': prompt},
        ]

        response = self._make_request(messages)
        return self._parse_json_response(response) if response else None

    def generate_arrangement(
        self,
        genre: str = 'pop',
        mood: str = 'uplifting',
        duration: int = 120,
        instruments: str = 'piano, bass, drums, strings',
    ) -> Optional[Dict]:
        """Generate an arrangement suggestion using AI."""
        prompt = MUSIC_PROMPTS['arrangement'].format(
            genre=genre, mood=mood, duration=duration, instruments=instruments
        )
        messages = [
            {'role': 'system', 'content': 'You are a music arrangement expert. Always respond with valid JSON only.'},
            {'role': 'user', 'content': prompt},
        ]

        response = self._make_request(messages)
        return self._parse_json_response(response) if response else None

    def is_available(self) -> bool:
        """Check if the AI backend is available."""
        return bool(self.config.api_key)
