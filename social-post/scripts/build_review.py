#!/usr/bin/env python3
"""Embed a publication package and its local media in the review template."""

import argparse
import base64
import json
import re
from pathlib import Path
from urllib.parse import urlparse


IMAGE_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
PLATFORMS = {"facebook", "instagram", "linkedin", "x"}


def build_review(package_path, output_path):
    package = json.loads(package_path.read_text(encoding="utf-8"))
    for field in ("title", "publication_id"):
        if not isinstance(package.get(field), str) or not package[field].strip():
            raise ValueError(f"Missing publication field: {field}")

    variants = package.get("variants")
    if not isinstance(variants, list) or not variants:
        raise ValueError("At least one variant is required")

    variant_identifiers = set()
    for variant in variants:
        for field in ("id", "platform", "voice", "account", "version", "status", "format", "caption"):
            if not isinstance(variant.get(field), str) or not variant[field].strip():
                raise ValueError(f"Missing variant field: {field}")

        if variant["id"] in variant_identifiers:
            raise ValueError(f"Duplicate variant ID: {variant['id']}")
        variant_identifiers.add(variant["id"])

        if variant["platform"] not in PLATFORMS:
            raise ValueError(f"Unknown platform: {variant['platform']}")

        for medium in variant.get("media", []):
            if not isinstance(medium.get("alt"), str) or not medium["alt"].strip():
                raise ValueError("Every medium needs a visual description")
            ratio = medium.get("ratio", "4/5")
            if not isinstance(ratio, str) or not re.fullmatch(r"[1-9][0-9]*/[1-9][0-9]*", ratio):
                raise ValueError(f"Invalid media ratio: {ratio}")

            media_path = (package_path.parent / medium.pop("path")).resolve()
            extension = media_path.suffix.lower()
            medium["ratio"] = ratio
            medium["filename"] = media_path.name
            if extension in (".html", ".htm"):
                medium["kind"] = "html"
                medium["content"] = media_path.read_text(encoding="utf-8")
            elif extension in IMAGE_TYPES:
                medium["kind"] = "image"
                encoded = base64.b64encode(media_path.read_bytes()).decode("ascii")
                medium["content"] = f"data:{IMAGE_TYPES[extension]};base64,{encoded}"
            else:
                raise ValueError(f"Unsupported preview medium: {media_path.name}")

    for source in package.get("sources", []):
        for field in ("rule", "url", "checked_at", "applies_to", "result"):
            if not isinstance(source.get(field), str) or not source[field].strip():
                raise ValueError(f"Missing source field: {field}")
        if urlparse(source["url"]).scheme not in ("http", "https"):
            raise ValueError("Source links must use HTTP or HTTPS")

    template_path = Path(__file__).resolve().parent.parent / "assets" / "review-template.html"
    template = template_path.read_text(encoding="utf-8")
    serialized = json.dumps(package, ensure_ascii=False).replace("<", "\\u003c")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(template.replace("__PUBLICATION_JSON__", serialized), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    try:
        build_review(arguments.package.resolve(), arguments.output.resolve())
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Cannot build review: {error}\n")
    print(arguments.output.resolve())


if __name__ == "__main__":
    main()
