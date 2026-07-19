# Changelog

## 0.1.0 (2026-07-20)

- Initial release
- `Env()` validates ALL env vars at construction (import) time
- Supports str, int, float, bool, list, dict types
- Aggregate error reporting — all failures at once
- Default values for optional vars
- `.env.example` generation with `Env.generate_example()`
- Zero external dependencies
