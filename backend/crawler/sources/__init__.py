"""Source configuration loader from YAML files."""

import os
from pathlib import Path

import yaml


def load_sources_from_yaml(directory: str | None = None) -> list[dict]:
    """Load news source configurations from YAML files.

    Args:
        directory: Directory containing YAML files. Defaults to this package's directory.

    Returns:
        List of source configuration dicts.
    """
    if directory is None:
        directory = str(Path(__file__).parent)

    sources = []
    for filename in os.listdir(directory):
        if not filename.endswith(".yml"):
            continue

        filepath = os.path.join(directory, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if not isinstance(data, dict):
            continue

        # Normalize and validate
        source = {
            "name": data.get("name", ""),
            "slug": data.get("slug", ""),
            "url": data.get("url", ""),
            "type": data.get("type", "rss"),
            "language": data.get("language", "en"),
            "country": data.get("country", ""),
            "category": data.get("category", ""),
            "priority": data.get("priority", 50),
            "authorship_score": data.get("authorship_score", 50),
            "fetch_interval_minutes": data.get("fetch_interval_minutes", 60),
            "is_active": data.get("is_active", True),
        }

        if source["name"] and source["url"]:
            sources.append(source)

    return sources
