# safeguard

<p align="center">
  <img src="assets/logo.svg" alt="safeguard logo" width="140" height="140" />
</p>

<p align="center">
  <strong>Validate environment variables at import time.</strong><br>
  Crash early. Crash clearly. Zero dependencies.
</p>

<p align="center">
  <a href="https://github.com/ZachDreamZ/safeguard/actions/workflows/ci.yml"><img src="https://github.com/ZachDreamZ/safeguard/actions/workflows/ci.yml/badge.svg?branch=master" alt="CI"></a>
  <a href="https://github.com/ZachDreamZ/safeguard/blob/master/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB.svg" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-47%20passing-brightgreen.svg" alt="47 tests passing">
  <img src="https://img.shields.io/badge/dependencies-zero-success.svg" alt="Zero dependencies">
</p>

---

## The problem

Your app deploys. Health check passes. Then 5 minutes later — `KeyError: 'DATABASE_URL'` or `TypeError: 'NoneType' object is not callable`. The env var wasn't set. The app crashed. The monitoring page shows 500s.

This happens because Python validates environment variables **lazily** — inside functions, at the moment they're accessed. By then, the app has already started serving traffic.

Existing tools don't fix this:

| Tool | Loads .env? | Validates? | Validates *when*? |
|------|------------|-----------|-------------------|
| `os.environ` | No | No | — |
| `python-dotenv` | Yes | No | — |
| `pydantic-settings` | Yes | Yes | **Lazily** (on attribute access) |
| **safeguard** | No | Yes | **At import time** |

---

## The solution

safeguard validates ALL environment variables at module import time — before any line of business logic executes. If a variable is missing or invalid, the import fails. The app never starts. You get a clear error immediately.

```python
# config.py — this runs at import time
from safeguard import Env

env = Env(
    DATABASE_URL=str,             # required — must be set
    PORT=(int, 8080),             # optional — defaults to 8080
    DEBUG=(bool, False),          # optional — "true"/"1"/"yes"/"on" → True
    ALLOWED_HOSTS=(list, []),     # optional — comma-separated
)
```

If `DATABASE_URL` is not set:

```
✗ safeguard — Environment validation failed

  ✗ MISSING — DATABASE_URL (type: str)
  ✗ MISSING — SECRET_KEY    (type: str)

Import failed. Fix your .env and re-run.
```

---

## Preview

<p align="center">
  <img src="assets/terminal-preview.png" alt="safeguard terminal demo" width="760" />
</p>

---

## Install

```bash
pip install safeguard
```

Or from source:

```bash
git clone https://github.com/ZachDreamZ/safeguard.git
cd safeguard
pip install -e ".[dev]"
```

---

## Quick start

```python
# config.py
from safeguard import Env

env = Env(
    DATABASE_URL=str,
    PORT=(int, 8080),
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, ["localhost"]),
)

# Use it anywhere:
print(env.DATABASE_URL)  # "postgresql://..."
print(env.PORT)          # 8080 (int, not str)
print(env.DEBUG)         # False (bool)
```

```bash
# .env
DATABASE_URL=postgresql://user:pass@localhost:5432/app
PORT=8080
DEBUG=true
ALLOWED_HOSTS=localhost,app.example.com
```

```bash
python -c "import config"  # validates immediately
```

---

## Architecture

<p align="center">
  <img src="assets/architecture.png" alt="safeguard architecture" width="720" />
</p>

`os.environ` feeds into `Env()` which validates and coerces every variable. On success, you get a typed config object. On failure, `ValidationError` is raised at import time — the app never starts.

---

## API

### `Env(**fields)`

Create a validated environment variable accessor. Validates ALL fields immediately.

```python
env = Env(
    NAME=str,                  # required string
    COUNT=(int, 0),            # optional int, default 0
    RATIO=(float, 1.0),        # optional float, default 1.0
    FLAG=(bool, False),        # optional bool, default False
    ITEMS=(list, []),          # optional list, default []
    CFG=(dict, {}),            # optional dict, default {}
)
```

| Syntax | Meaning |
|--------|---------|
| `NAME=str` | Required. Must be set. Returns `str`. |
| `NAME=(str,)` | Same as above (tuple form). |
| `NAME=(str, "default")` | Optional. Uses default if not set. |
| `NAME=int` | Required. Coerces to `int`. Raises on invalid. |
| `NAME=bool` | Required. Accepts `1/true/yes/on` → `True`, `0/false/no/off` → `False`. |

### `env.VARNAME`

Access a validated value. Raises `AttributeError` if the var was not defined.

### `env.to_dict()`

Export all validated values as a plain dict.

### `Env.generate_example(fields)`

Generate `.env.example` content from field specs:

```python
print(Env.generate_example({
    "DATABASE_URL": str,
    "PORT": (int, 8080),
    "DEBUG": (bool, False),
}))
```

Output:

```
# DATABASE_URL (required, type: str)
DATABASE_URL=

# PORT (optional, default: 8080, type: int)
PORT=8080

# DEBUG (optional, default: False, type: bool)
DEBUG=false
```

---

## Examples

### Detect missing vars before they cause crashes

```python
# config.py
from safeguard import Env

env = Env(
    DATABASE_URL=str,
    SECRET_KEY=str,
    PORT=(int, 8080),
)
```

```bash
$ python -c "import config"

✗ safeguard — Environment validation failed

  ✗ MISSING — DATABASE_URL (type: str)
  ✗ MISSING — SECRET_KEY (type: str)

Import failed. Fix your .env and re-run.
```

### Catch type errors early

```bash
$ PORT=abc python -c "import config"

✗ safeguard — Environment validation failed

  ✗ INVALID — PORT: cannot coerce 'abc' to int
```

### List and dict support

```python
env = Env(
    HOSTS=(list, ["localhost"]),          # from "a,b,c" → ["a", "b", "c"]
    CONFIG=(dict, {"env": "production"}),  # from JSON string
)
```

---

## Development

```bash
pip install -e ".[dev]"
python -m pytest -v    # 47 tests
```

---

## License

[MIT](LICENSE) &copy; ZachDreamZ
