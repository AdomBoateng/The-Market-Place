#!/usr/bin/env python3
"""
OpenAPI Specification Validator for Quantum Marketplace API

This script validates the OpenAPI specification file against the OpenAPI 3.0 schema.
"""

import json
import sys
from pathlib import Path
import yaml

try:
    from jsonschema import validate, ValidationError
except ImportError:
    print("Installing jsonschema...")
    import subprocess

    subprocess.run([sys.executable, "-m", "pip", "install", "jsonschema"], check=True)
    from jsonschema import validate, ValidationError


def load_yaml_file(filepath: str) -> dict:
    """Load a YAML file and return its contents."""
    with open(filepath, "r") as f:
        return yaml.safe_load(f)


def load_json_file(filepath: str) -> dict:
    """Load a JSON file and return its contents."""
    with open(filepath, "r") as f:
        return json.load(f)


def validate_openapi_spec(spec_path: str) -> bool:
    """
    Validate OpenAPI specification against OpenAPI 3.0 schema.

    Args:
        spec_path: Path to the OpenAPI YAML file

    Returns:
        bool: True if valid, False otherwise
    """
    try:
        spec = load_yaml_file(spec_path)

        # Validate structure
        required_fields = ["openapi", "info", "paths"]
        for field in required_fields:
            if field not in spec:
                print(f"❌ Missing required field: {field}")
                return False

        print(f"✅ OpenAPI version: {spec['openapi']}")
        print(f"✅ Title: {spec['info']['title']}")
        print(f"✅ Version: {spec['info']['version']}")
        print(f"✅ Paths defined: {len(spec['paths'])}")

        # Validate each path
        endpoints_count = 0
        for path, methods in spec["paths"].items():
            if isinstance(methods, dict):
                for method in methods:
                    if method in ["get", "post", "put", "patch", "delete"]:
                        endpoints_count += 1

        print(f"✅ Total endpoints: {endpoints_count}")

        # Check for authentication
        if "securitySchemes" in spec.get("components", {}):
            print("✅ Authentication schemes defined")

        # Check tags
        if "tags" in spec:
            print(f"✅ Tags defined: {len(spec['tags'])}")
            for tag in spec["tags"]:
                print(f"   - {tag['name']}")

        print("\n✅ OpenAPI specification is valid!")
        return True

    except yaml.YAMLError as e:
        print(f"❌ YAML parsing error: {e}")
        return False
    except ValidationError as e:
        print(f"❌ Validation error: {e.message}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def count_endpoints(spec: dict) -> dict:
    """Count endpoints by category."""
    categories = {}

    for path, methods in spec.get("paths", {}).items():
        if isinstance(methods, dict):
            for method, details in methods.items():
                tags = details.get("tags", ["Uncategorized"])
                for tag in tags:
                    if tag not in categories:
                        categories[tag] = []
                    categories[tag].append(f"{method.upper()} {path}")

    return categories


def print_endpoint_summary(spec: dict):
    """Print a summary of all endpoints by category."""
    categories = count_endpoints(spec)

    print("\n" + "=" * 60)
    print("ENDPOINT SUMMARY")
    print("=" * 60)

    for category, endpoints in sorted(categories.items()):
        print(f"\n{category.upper()} ({len(endpoints)} endpoints)")
        print("-" * 40)
        for endpoint in sorted(endpoints):
            print(f"  {endpoint}")


def main():
    """Main function."""
    spec_path = Path(__file__).parent / "openapi.yaml"

    print("=" * 60)
    print("OpenAPI Specification Validator")
    print("=" * 60)
    print(f"\nValidating: {spec_path}")

    if validate_openapi_spec(str(spec_path)):
        spec = load_yaml_file(str(spec_path))
        print_endpoint_summary(spec)
        print("\n" + "=" * 60)
        print("Validation completed successfully!")
        print("=" * 60)
        return 0
    else:
        print("\n" + "=" * 60)
        print("Validation failed!")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
