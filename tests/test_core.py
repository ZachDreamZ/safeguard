"""safeguard — tests"""
import os
import json
import pytest
from safeguard import Env, ValidationError


# ── required str ────────────────────────────────────────────────────────

def test_required_str_set():
    os.environ["TEST_DB_URL"] = "postgresql://localhost/mydb"
    env = Env(TEST_DB_URL=str)
    assert env.TEST_DB_URL == "postgresql://localhost/mydb"


def test_required_str_missing():
    os.environ.pop("TEST_MISSING", None)
    with pytest.raises(ValidationError) as exc:
        Env(TEST_MISSING=str)
    assert "MISSING" in str(exc.value)


def test_required_str_empty():
    os.environ["TEST_EMPTY"] = ""
    env = Env(TEST_EMPTY=str)
    assert env.TEST_EMPTY == ""


# ── required int ────────────────────────────────────────────────────────

def test_required_int_set():
    os.environ["TEST_PORT"] = "5432"
    env = Env(TEST_PORT=int)
    assert env.TEST_PORT == 5432


def test_required_int_invalid():
    os.environ["TEST_PORT"] = "not-a-number"
    with pytest.raises(ValidationError) as exc:
        Env(TEST_PORT=int)
    assert "INVALID" in str(exc.value)


def test_required_int_missing():
    os.environ.pop("TEST_PORT_M", None)
    with pytest.raises(ValidationError):
        Env(TEST_PORT_M=int)


# ── optional int with default ──────────────────────────────────────────

def test_optional_int_with_default():
    os.environ.pop("TEST_TIMEOUT", None)
    env = Env(TEST_TIMEOUT=(int, 30))
    assert env.TEST_TIMEOUT == 30


def test_optional_int_env_overrides():
    os.environ["TEST_TIMEOUT"] = "60"
    env = Env(TEST_TIMEOUT=(int, 30))
    assert env.TEST_TIMEOUT == 60


# ── float ──────────────────────────────────────────────────────────────

def test_float():
    os.environ["TEST_RATE"] = "3.14"
    env = Env(TEST_RATE=float)
    assert env.TEST_RATE == 3.14


def test_float_with_default():
    os.environ.pop("TEST_RATE_D", None)
    env = Env(TEST_RATE_D=(float, 1.0))
    assert env.TEST_RATE_D == 1.0


# ── bool ────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("raw,expected", [
    ("1", True), ("true", True), ("True", True), ("TRUE", True),
    ("yes", True), ("on", True), ("y", True), ("t", True),
    ("0", False), ("false", False), ("False", False), ("FALSE", False),
    ("no", False), ("off", False), ("n", False), ("f", False),
])
def test_bool_coercion(raw, expected):
    os.environ["TEST_FLAG"] = raw
    env = Env(TEST_FLAG=bool)
    assert env.TEST_FLAG is expected


def test_bool_invalid():
    os.environ["TEST_FLAG"] = "maybe"
    with pytest.raises(ValidationError):
        Env(TEST_FLAG=bool)


def test_bool_default():
    os.environ.pop("TEST_FLAG_D", None)
    env = Env(TEST_FLAG_D=(bool, True))
    assert env.TEST_FLAG_D is True


# ── list ────────────────────────────────────────────────────────────────

def test_list():
    os.environ["TEST_HOSTS"] = "a,b,c"
    env = Env(TEST_HOSTS=list)
    assert env.TEST_HOSTS == ["a", "b", "c"]


def test_list_empty():
    os.environ["TEST_HOSTS"] = ""
    env = Env(TEST_HOSTS=list)
    assert env.TEST_HOSTS == []


def test_list_default():
    os.environ.pop("TEST_HOSTS_D", None)
    env = Env(TEST_HOSTS_D=(list, ["localhost"]))
    assert env.TEST_HOSTS_D == ["localhost"]


def test_list_spaces():
    os.environ["TEST_HOSTS"] = " a , b , c "
    env = Env(TEST_HOSTS=list)
    assert env.TEST_HOSTS == ["a", "b", "c"]


# ── dict ────────────────────────────────────────────────────────────────

def test_dict():
    os.environ["TEST_CFG"] = '{"key": "value", "num": 42}'
    env = Env(TEST_CFG=dict)
    assert env.TEST_CFG == {"key": "value", "num": 42}


def test_dict_invalid_json():
    os.environ["TEST_CFG"] = "not-json"
    with pytest.raises(ValidationError):
        Env(TEST_CFG=dict)


def test_dict_default():
    os.environ.pop("TEST_CFG_D", None)
    env = Env(TEST_CFG_D=(dict, {}))
    assert env.TEST_CFG_D == {}


# ── multiple vars, aggregate errors ────────────────────────────────────

def test_aggregate_errors():
    os.environ.pop("MISSING_A", None)
    os.environ.pop("MISSING_B", None)
    with pytest.raises(ValidationError) as exc:
        Env(MISSING_A=str, MISSING_B=int)
    assert "MISSING_A" in str(exc.value)
    assert "MISSING_B" in str(exc.value)


def test_mixed_missing_and_invalid():
    os.environ.pop("MIX_A", None)
    os.environ["MIX_B"] = "not-int"
    with pytest.raises(ValidationError) as exc:
        Env(MIX_A=str, MIX_B=int)
    assert "MIX_A" in str(exc.value)
    assert "MIX_B" in str(exc.value)
    assert "INVALID" in str(exc.value) or "not-int" in str(exc.value)


# ── access ─────────────────────────────────────────────────────────────

def test_getattr_missing():
    os.environ["TEST_ONLY"] = "x"
    env = Env(TEST_ONLY=str)
    with pytest.raises(AttributeError):
        _ = env.NONEXISTENT


def test_to_dict():
    os.environ["TEST_A"] = "hello"
    os.environ["TEST_B"] = "42"
    env = Env(TEST_A=str, TEST_B=(int, 0))
    d = env.to_dict()
    assert d == {"TEST_A": "hello", "TEST_B": 42}


def test_dir():
    os.environ["TEST_DIR_A"] = "a"
    os.environ["TEST_DIR_B"] = "b"
    env = Env(TEST_DIR_A=str, TEST_DIR_B=str)
    assert "TEST_DIR_A" in dir(env)
    assert "TEST_DIR_B" in dir(env)


# ── generate example ───────────────────────────────────────────────────

def test_generate_example():
    example = Env.generate_example({
        "DATABASE_URL": str,
        "PORT": (int, 8080),
        "DEBUG": (bool, False),
    })
    assert "DATABASE_URL" in example
    assert "8080" in example  # default value in comment
    assert "required" in example.lower()
    assert "optional" in example.lower()


# ── tuple(typ,) form ───────────────────────────────────────────────────

def test_tuple_one_element():
    os.environ["TEST_T1"] = "val"
    env = Env(TEST_T1=(str,))
    assert env.TEST_T1 == "val"


def test_tuple_one_element_missing():
    os.environ.pop("TEST_T1M", None)
    with pytest.raises(ValidationError):
        Env(TEST_T1M=(str,))


# ── edge cases ─────────────────────────────────────────────────────────

def test_no_vars():
    env = Env()
    assert env.to_dict() == {}


def test_bool_edge_cases():
    os.environ["TEST_B1"] = "1"
    os.environ["TEST_B0"] = "0"
    env = Env(TEST_B1=bool, TEST_B0=bool)
    assert env.TEST_B1 is True
    assert env.TEST_B0 is False


def test_int_zero():
    os.environ["TEST_ZERO"] = "0"
    env = Env(TEST_ZERO=int)
    assert env.TEST_ZERO == 0


def test_float_sci_notation():
    os.environ["TEST_SCI"] = "1e3"
    env = Env(TEST_SCI=float)
    assert env.TEST_SCI == 1000.0
