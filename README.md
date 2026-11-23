# engine-google — Google AI Engine

Engine wrapping the [Google Generative AI](https://ai.google.dev) API
(google-genai SDK) behind a uniform Engine interface.
Generators call this Engine instead of importing the google-genai SDK
directly. Supports Gemini models for text generation and vision tasks.

## Quick Start

```bash
# Clone into the project's engines folder
git clone https://github.com/vivid-allusion/engine-google.git \
  .00_TOOLS/GENERATORS/ENGINES/engine-google/

# Or pip install
pip install git+https://github.com/vivid-allusion/engine-google.git
```

## Usage

```python
from engine_google import Engine, InputFile
from pathlib import Path

profile = {
    "platform": "google",
    "endpoint": "gemini-2.0-flash",
    "media_type": "text",
}

engine = Engine(profile, "/tmp/output", api_key="AIza...")
results = engine.run([InputFile(path=Path("prompt.md"), prompt="Summarize AI")])

for r in results:
    print(r.status, r.path)
```

## API Key

Set `GOOGLE_API_KEY` in your environment or `.env` file:

```bash
export GOOGLE_API_KEY=AIza...
```

Get a key at https://aistudio.google.com/apikey

## Repo Structure

```
engine-google/
├── engine_google/
│   ├── engine.py          ← Engine class wrapping google-genai SDK
│   ├── runner.py          ← parallel runner
│   ├── retry_policy.py    ← guarded retries and circuit breaker
│   ├── datatypes.py       ← InputFile, OutputFile, ProgressEvent, EngineError
│   ├── metadata.py        ← Zero-dependency identity constants
│   ├── __init__.py        ← Re-exports
│   └── endpoints/
│       ├── IMG-Models/    ← imagen-4.0.toml
│       ├── VID-Models/    ← veo-3.1.toml
│       ├── TXT-Models/    ← gemini-3.5-flash.toml
│       └── Vision-Models/ ← gemini-3.5-flash-vision.toml
├── tests/
│   ├── test_engine.py
│   ├── test_parallel_runner.py
│   └── test_retry_policy.py
├── pyproject.toml         ← pip install definition
└── requirements.txt       ← google-genai>=1.0
```

## Contract

See `docs/architecture/ENGINE_CONTRACT.md` in helmer-transceiver for the full Engine specification.

## License

MIT, see [LICENSE](LICENSE).
