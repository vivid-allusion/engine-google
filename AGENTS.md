## Architecture: Engine SDK Wrapper

This repo is an **Engine** in the Helmer ecosystem. It wraps the
**Google AI** API and exposes a uniform interface that Generators call.

### The layers

```
Helmer → Transceiver (helmer-transceiver) → Generator → **Google AI Engine** → Provider API
```

Generators like Image Generator and Video Generator are SDK-agnostic. They
The Transceiver discovers this Engine and loads it for them; they call
`engine.run(inputs)`. This Engine handles all **Google AI**-specific logic.

### Contract

- **`Engine.__init__` is PURE.** No network I/O, no SDK imports in the
  constructor. It only stores: profile dict, output_dir, api_key,
  on_progress callback.
- **`Engine.run(inputs: list[InputFile]) -> list[OutputFile]`** is the ONLY
  entry point Generators call. Returns ALL results — success and failure —
  as OutputFile objects. Never raises for per-Markdown-file failures.
- **`EngineError`** is for unrecoverable pre-flight failures only: missing
  API key, invalid profile, provider auth rejection.
- **`datatypes.py`** defines InputFile, OutputFile, ProgressEvent,
  EngineError. Single source of truth per Engine.
- **`metadata.py`** is zero-dependency (stdlib only). Helmer imports this
  (NOT engine.py) to read PROVIDER_NAME for the provider name. This avoids
  pulling in the **Google AI** SDK transitively.
- **`endpoints/`** TOMLs are the canonical model catalog. One file per model,
  defining valid parameter ranges.
- **`profiles/standby/`** contains publishable YAML profiles. When installed,
  these are seeded into Generator repos' `USER-FILES/02.STANDBY/`.

### Provider details

| Field | Value |
|-------|-------|
| **Platform** | `google` |
| **API key env var** | `GOOGLE_API_KEY` |
| **Key pattern** | `^AIza[A-Za-z0-9_-]{30,}$` |
| **Homepage** | https://ai.google.dev |

### Engine discovery

The Transceiver (`hhc/engines.py`, `hhc/engine_registry.py` in helmer-transceiver) finds this Engine:
- Repo directory: `engine-google`
- Python package: `engine_google`
- The hyphen→underscore mapping is handled by the Transceiver
- Discovery order: the project's `.00_TOOLS/GENERATORS/ENGINES/` first (also `~/.config/helmer-transceiver/engines`), pip-installed package as fallback

### Source File Map

| File | Purpose |
|------|---------|
| `engine_google/engine.py` | Engine implementation — all SDK calls live here |
| `engine_google/runner.py` | Parallel runner for the per-Markdown-file work |
| `engine_google/retry_policy.py` | Guarded retries and circuit breaker |
| `engine_google/datatypes.py` | InputFile, OutputFile, ProgressEvent, EngineError |
| `engine_google/metadata.py` | Zero-dependency identity constants (the Transceiver reads this) |
| `engine_google/__init__.py` | Re-exports Engine + all datatypes |
| `engine_google/endpoints/` | TOML model catalog (IMG/VID/TXT/Vision) |
| `tests/test_engine.py` | Engine unit tests |
| `tests/test_parallel_runner.py` | Parallel runner tests |
| `tests/test_retry_policy.py` | Retry and breaker tests |
| `pyproject.toml` | Package metadata, pip-installable |
| `requirements.txt` | Provider SDK + dependencies |

### Reference

Loader-side contract: `docs/architecture/ENGINE_CONTRACT.md` in helmer-transceiver (this repo's own engine rules above are gold).
Session history: see [docs/HISTORY.md](docs/HISTORY.md).
