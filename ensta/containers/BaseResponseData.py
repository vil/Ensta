from dataclasses import fields, is_dataclass
from typing import Any, get_args, get_origin

from ..lib.Exceptions import APIError


def is_list(field_type: type):
    return get_origin(field_type) is list


def get_list_item_type(list_type: type):
    args = get_args(list_type)
    if len(args) > 0:
        return args[0]
    return Any


def parse_item(raw_value: Any, field_type: type) -> Any:
    if not isinstance(field_type, type):
        return raw_value
    elif issubclass(field_type, BaseResponseData):
        return field_type.from_data(raw_value)
    elif is_dataclass(field_type):
        return field_type(**raw_value)
    else:
        return raw_value


class BaseResponseData:
    @classmethod
    def from_data(cls, data):
        parsed_data = {}
        for field in fields(cls):
            raw_value = data.get(field.name, None)
            if raw_value is None:
                parsed_data[field.name] = None
                continue
            if is_list(field.type):
                field_type = get_list_item_type(field.type)
                value = [parse_item(it, field_type) for it in raw_value]
            else:
                value = parse_item(raw_value, field.type)
            parsed_data[field.name] = value

        return cls(**parsed_data)

    @classmethod
    def from_response_data(cls, response_data: dict):
        if response_data.get("status", "") != "ok":
            raise APIError(
                "Key 'status' not 'ok' in response JSON. "
                "Please check the images or videos you supplied."
            )

        data = response_data.get("media")

        if data is None:
            raise APIError(
                "Either Instagram's Internal Server Error or this library needs to be updated."
            )

        return cls.from_data(data)
