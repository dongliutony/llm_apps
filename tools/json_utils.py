import json
from typing import Union


def extract_json_keys(data: Union[str, dict]) -> list[str]:
    """Extract all keys from a JSON string or dict, including nested keys.
    
    Args:
    data: JSON string or dict to extract keys from

    Returns:
    List of all unique keys found in the JSON structure
    """
    if isinstance(data, str):
        data = json.loads(data)

    keys = []
    if isinstance(data, dict):
        for key, value in data.items():
            keys.append(key)
            if isinstance(value, (dict, list)):
                keys.extend(extract_json_keys(value))
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                keys.extend(extract_json_keys(item))
    return list(set(keys))

if __name__ == "__main__":
    json_str = '{"name": "John", "age": 30, "address": {"street": "Main St", "city": "Boston"}}'
    print("Extracted keys:", extract_json_keys(json_str))
