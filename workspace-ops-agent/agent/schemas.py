"""JSON schemas for tool arguments. Every planner call is validated against these."""

from jsonschema import validate, ValidationError

SCHEMAS = {
    "read_sheet": {
        "type": "object",
        "properties": {
            "status": {"type": "string", "maxLength": 50},
        },
        "additionalProperties": False,
    },
    "draft_email": {
        "type": "object",
        "properties": {
            "to": {"type": "string", "format": "email", "maxLength": 254},
            "subject": {"type": "string", "minLength": 1, "maxLength": 200},
            "body": {"type": "string", "minLength": 1, "maxLength": 5000},
        },
        "required": ["to", "subject", "body"],
        "additionalProperties": False,
    },
    "create_calendar_slot": {
        "type": "object",
        "properties": {
            "title": {"type": "string", "minLength": 1, "maxLength": 200},
            "start": {"type": "string", "format": "date-time"},
            "end": {"type": "string", "format": "date-time"},
            "attendee": {"type": "string", "format": "email", "maxLength": 254},
        },
        "required": ["title", "start", "end"],
        "additionalProperties": False,
    },
}


class ArgumentError(ValueError):
    pass


def validate_args(tool_name: str, args: dict) -> None:
    """Raise ArgumentError if args do not match the tool's schema."""
    if tool_name not in SCHEMAS:
        raise ArgumentError(f"no schema for tool {tool_name!r}")
    try:
        validate(instance=args, schema=SCHEMAS[tool_name],
                 format_checker=_format_checker())
    except ValidationError as exc:
        raise ArgumentError(f"invalid arguments for {tool_name}: {exc.message}") from exc


def _format_checker():
    from jsonschema import FormatChecker
    return FormatChecker()
