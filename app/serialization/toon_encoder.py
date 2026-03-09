from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any


Primitive = str | int | float | bool | None


def _escape(value: Primitive) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    text = str(value)
    return text.replace("\n", "\\n")


def _is_primitive(value: Any) -> bool:
    return isinstance(value, (str, int, float, bool)) or value is None


def _sorted_items(data: Mapping[str, Any]) -> list[tuple[str, Any]]:
    return sorted(data.items(), key=lambda kv: kv[0])


class ToonEncoder:
    """Token-Oriented Object Notation (TOON) encoder for deterministic structured payloads."""

    def encode(self, data: Mapping[str, Any]) -> str:
        lines: list[str] = []
        for key, value in _sorted_items(data):
            self._encode_value(key, value, lines)
        return "\n".join(lines)

    def _encode_value(self, key: str, value: Any, lines: list[str]) -> None:
        if _is_primitive(value):
            lines.append(f"{key}: {_escape(value)}")
            return

        if isinstance(value, Mapping):
            for child_key, child_value in _sorted_items(value):
                self._encode_value(f"{key}.{child_key}", child_value, lines)
            return

        if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
            self._encode_list(key, list(value), lines)
            return

        lines.append(f"{key}: {_escape(str(value))}")

    def _encode_list(self, key: str, values: list[Any], lines: list[str]) -> None:
        if not values:
            lines.append(f"{key}[0]:")
            return

        if all(_is_primitive(item) for item in values):
            joined = ",".join(_escape(item) for item in values)
            lines.append(f"{key}[{len(values)}]: {joined}")
            return

        if all(isinstance(item, Mapping) for item in values):
            self._encode_object_rows(key, values, lines)
            return

        lines.append(f"{key}[{len(values)}]:")
        for idx, item in enumerate(values):
            nested_key = f"{key}[{idx}]"
            if _is_primitive(item):
                lines.append(f"  {nested_key}: {_escape(item)}")
            elif isinstance(item, Mapping):
                for child_key, child_value in _sorted_items(item):
                    self._encode_value(f"{nested_key}.{child_key}", child_value, lines)
            else:
                lines.append(f"  {nested_key}: {_escape(str(item))}")

    def _encode_object_rows(self, key: str, values: list[Any], lines: list[str]) -> None:
        field_names = sorted({field for item in values for field in item.keys()})
        field_csv = ",".join(field_names)
        lines.append(f"{key}[{len(values)}]{{{field_csv}}}:")
        for item in values:
            row = []
            for field in field_names:
                row.append(_escape(item.get(field)))
            lines.append(f"  {','.join(row)}")


def to_toon(data: Mapping[str, Any]) -> str:
    return ToonEncoder().encode(data)
