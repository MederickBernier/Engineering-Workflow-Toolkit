"""Strict local JSON loading and offline Draft 2020-12 validation."""

from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError
from rfc3339_validator import validate_rfc3339

from .errors import InvalidInput

SCHEMAS = Path(__file__).resolve().parents[2] / "schemas"
FORMATS = FormatChecker()


@FORMATS.checks("date-time", raises=(ValueError, TypeError))
def utc_timestamp(value):
    if not isinstance(value, str):
        return True  # The schema's type constraint reports non-strings.
    return (validate_rfc3339(value) and
            datetime.fromisoformat(value).utcoffset() == timedelta(0))


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidInput(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_number(value):
    raise InvalidInput(f"floating-point/non-finite number is unsupported: {value}")


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"),
                          object_pairs_hook=unique_object,
                          parse_float=reject_number, parse_constant=reject_number)
    except (OSError, ValueError) as exc:
        raise InvalidInput(f"{path}: {exc}") from exc


def canonical_bytes(value):
    def inspect(item):
        if item is None or type(item) in (str, bool, int):
            return
        if type(item) is list:
            for child in item:
                inspect(child)
        elif type(item) is dict and all(type(key) is str for key in item):
            for child in item.values():
                inspect(child)
        else:
            raise InvalidInput("canonical JSON requires string keys and no floats or custom types")
    inspect(value)
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (ValueError, UnicodeError) as exc:
        raise InvalidInput(f"cannot encode canonical JSON: {exc}") from exc


def bytes_digest(raw):
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def digest(value):
    return bytes_digest(canonical_bytes(value))


def schema_errors(value, kind):
    if kind not in {"policy", "contract", "state", "evidence"}:
        raise InvalidInput(f"unsupported record schema: {kind}")
    schema = load_json(SCHEMAS / f"{kind}.schema.json")
    def inspect(item):
        if isinstance(item, dict):
            if "$ref" in item:
                ref = item["$ref"]
                if not isinstance(ref, str) or not ref.startswith("#/"):
                    raise InvalidInput("schemas may contain local fragment references only")
                from .paths import pointer
                pointer(schema, ref[1:])
            for child in item.values():
                inspect(child)
        elif isinstance(item, list):
            for child in item:
                inspect(child)
    inspect(schema)
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        raise InvalidInput(f"{kind}.schema.json: invalid schema: {exc.message}") from exc
    validator = Draft202012Validator(schema, format_checker=FORMATS)
    errors = []
    for error in sorted(validator.iter_errors(value), key=lambda err: str(list(err.absolute_path))):
        pointer = "/" + "/".join(str(part).replace("~", "~0").replace("/", "~1")
                                  for part in error.absolute_path)
        errors.append(f"{pointer}: {error.message}")
    return errors


def read_record(path, kind):
    value = load_json(path)
    if not isinstance(value, dict) or value.get("schema_version") != "0.1.0":
        raise InvalidInput(f"{path}: /schema_version: expected supported version 0.1.0")
    errors = schema_errors(value, kind)
    if errors:
        raise InvalidInput(f"{path}: " + "\n".join(errors))
    return value
