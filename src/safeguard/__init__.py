"""safeguard — environment variable validation at import time.

Usage:
    from safeguard import Env

    env = Env(
        DATABASE_URL=str,
        PORT=(int, 8080),
        DEBUG=(bool, False),
        ALLOWED_HOSTS=(list, ["localhost"]),
    )

    # If DATABASE_URL is not set, the IMPORT fails immediately.
    # Clear error: "✗ safeguard: MISSING — DATABASE_URL (type: str)"
"""

import os
import re
import json
import sys
from typing import Any, Union, get_origin, get_args

__all__ = ["Env", "ValidationError"]

_UNDEFINED = object()
_Field = Union[type, tuple[type, Any]]


class ValidationError(Exception):
    """Raised when an environment variable is missing or invalid."""

    def __init__(self, message: str, errors: list[str]):
        self.errors = errors
        super().__init__(message)


def _coerce(value: str, typ: type, name: str) -> Any:
    """Coerce a string value to the target type. Raises ValueError on failure."""
    if typ is str:
        return value
    if typ is int:
        return int(value)
    if typ is float:
        return float(value)
    if typ is bool:
        lowered = value.strip().lower()
        if lowered in ("1", "true", "yes", "on", "y", "t"):
            return True
        if lowered in ("0", "false", "no", "off", "n", "f"):
            return False
        raise ValueError(f"cannot coerce '{value}' to bool — accepted: 1/true/yes/on, 0/false/no/off")
    if typ is list:
        if not value.strip():
            return []
        return [item.strip() for item in value.split(",")]
    if typ is dict:
        return json.loads(value)
    raise TypeError(f"unsupported type: {typ.__name__}")


def _type_name(typ: type) -> str:
    return getattr(typ, "__name__", str(typ))


class _EnvMeta(type):
    """Ensures error aggregation — collect all failures before raising."""

    def __call__(cls, **fields: _Field):
        return cls._build(fields)


class Env(metaclass=_EnvMeta):
    """Validated environment variable accessor.

    Validates ALL variables at construction time and raises ValidationError
    with every missing/invalid variable listed at once.
    """

    _data: dict[str, Any]

    def __init__(self, **fields: _Field):
        pass  # handled by __init_subclass__ / metaclass

    @classmethod
    def _build(cls, fields: dict[str, _Field]) -> "Env":
        errors: list[str] = []
        data: dict[str, Any] = {}

        for name, field in fields.items():
            typ: type
            default: Any = _UNDEFINED

            if isinstance(field, tuple):
                if len(field) == 1:
                    typ = field[0]
                elif len(field) == 2:
                    typ, default = field
                else:
                    raise TypeError(f"invalid field spec for {name}: {field!r}")
            else:
                typ = field

            raw = os.environ.get(name)

            if raw is None:
                if default is _UNDEFINED:
                    errors.append(f"  ✗ MISSING — {name} ({_type_name(typ)})")
                    continue
                data[name] = default
                continue

            try:
                data[name] = _coerce(raw, typ, name)
            except (ValueError, json.JSONDecodeError) as exc:
                errors.append(f"  ✗ INVALID — {name}: {exc}")

        if errors:
            header = "\n"
            msg = header + "\n".join(errors)
            raise ValidationError(msg, errors)

        self = cls.__new__(cls)
        self._data = data
        return self

    def __getattr__(self, name: str) -> Any:
        try:
            return self._data[name]
        except KeyError:
            raise AttributeError(f"env has no attribute '{name}'")

    def __dir__(self) -> list[str]:
        return list(self._data.keys())

    def to_dict(self) -> dict[str, Any]:
        return dict(self._data)

    @classmethod
    def generate_example(cls, fields: dict[str, _Field], comment: str = "") -> str:
        """Generate a .env.example file content from field specs."""
        lines = []
        if comment:
            lines.append(f"# {comment}")
        lines.append("")

        for name, field in fields.items():
            typ: type
            default: Any = _UNDEFINED

            if isinstance(field, tuple):
                typ = field[0] if len(field) >= 1 else str
                if len(field) >= 2:
                    default = field[1]
            else:
                typ = field

            example = _example_value(typ, default)
            if default is not _UNDEFINED:
                lines.append(f"# {name} (optional, default: {default!r}, type: {_type_name(typ)})")
            else:
                lines.append(f"# {name} (required, type: {_type_name(typ)})")
            lines.append(f"{name}={example}")
            lines.append("")

        return "\n".join(lines).rstrip() + "\n"


def _example_value(typ: type, default: Any) -> str:
    if default is not _UNDEFINED and default is not None:
        if isinstance(default, list):
            return ",".join(str(x) for x in default)
        if isinstance(default, bool):
            return str(default).lower()
        return str(default)
    if typ is str:
        return ""
    if typ is int:
        return "0"
    if typ is float:
        return "0.0"
    if typ is bool:
        return "false"
    if typ is list:
        return "item1,item2,item3"
    if typ is dict:
        return '{"key": "value"}'
    return ""
