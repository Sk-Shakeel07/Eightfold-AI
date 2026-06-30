import json
import jsonschema

def load_schema(schema_path: str) -> dict:
    with open(schema_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def validate_record(record: dict, schema: dict) -> bool:
    try:
        jsonschema.validate(instance=record, schema=schema)
        return True
    except jsonschema.exceptions.ValidationError as e:
        # In a real app we'd log this properly
        print(f"Validation Error: {e.message}")
        return False
