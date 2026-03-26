"""
@File: dataflow.py
@Desc: Internal data flow model for request/response tracing
"""
import json
from typing import Any

from pydantic import BaseModel


def _make_serializable(value: Any) -> Any:
    """Convert a value to a JSON-serializable form.

    Replaces jsonable_encoder (from the web framework) to keep core free of framework dependencies (D-13).
    """
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    if hasattr(value, "__dict__"):
        return {k: _make_serializable(v) for k, v in value.__dict__.items()}
    return value


class Dataflow:
    def __init__(self, trace_id: str, consumer_name: str, request: Any = None):
        self.trace_id = trace_id
        self.consumer_name = consumer_name
        self.request = request
        self.response = None

    def __str__(self):
        data_dict = self.__dict__.copy()
        for key, value in data_dict.items():
            data_dict[key] = _make_serializable(value)

        return json.dumps(data_dict, ensure_ascii=False, default=str)

    @classmethod
    def from_request(cls, header_context: tuple[str, str], request: Any):
        trace_id, consumer_name = header_context

        return cls(trace_id, consumer_name, request)
