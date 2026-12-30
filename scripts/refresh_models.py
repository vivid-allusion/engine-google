#!/usr/bin/env python3
"""Rewrite the TXT and Vision model catalogues from Google's public docs pages."""

import argparse
import json
import re
import urllib.request
from pathlib import Path

DOCS_URL = "https://aistudio.google.com/docs/"
ENDPOINTS = Path(__file__).resolve().parent.parent / "engine_google" / "endpoints"


def read(path: str, docs: Path | None) -> str:
    if docs:
        return (docs / path).read_text(encoding="utf-8")
    with urllib.request.urlopen(DOCS_URL + path, timeout=60) as response:
        return response.read().decode("utf-8")


def listed_ids(models: str) -> list[str]:
    ids = []
    for generation in ("4", "3"):
        section = models.split(f"## All Gemini {generation} models", 1)[1]
        section = re.split(r"(?m)^## ", section)[0]
        # Only table rows: the notes around them also link routed and shut-down ids.
        for row in re.findall(r"<tr>.*?</tr>", section, re.S):
            ids += re.findall(r"\(/docs/models/([a-z0-9.-]+)\)", row)
    return list(dict.fromkeys(ids))


def answers_in_text(page: str) -> bool:
    types = re.search(r"\*\*Inputs?\*\*(.*?)\*\*Output\*\*(.*?)</td>", page, re.S)
    live = re.search(r"\*\*Live API\*\*\]\([^)]*\)\s+(\S+)", page)
    return bool(
        types
        and re.search(r"\bText\b", types[1])
        and types[2].strip() == "Text"
        and live
        and live[1] == "not-supported"
    )


def price(section: str, row: str) -> float:
    # The first such row is the Standard table's, its last cell the paid tier.
    html = re.search(rf"<tr>(?:(?!</tr>).)*?{row} price.*?</tr>", section, re.S)[0]
    cell = re.findall(r"<t[hd]>(.*?)</t[hd]>", html, re.S)[-1]
    # A dated change names the new price with "starting"; a prompt-size tier lists the lower first.
    amount = re.search(r"\$([\d.]+) starting", cell) or re.search(r"\$([\d.]+)", cell)
    return float(amount[1])


def tomls(model: str, pricing: str) -> dict[str, str]:
    section = re.search(
        rf"(?ms)^## ([^\n]*?) \{{#{re.escape(model)}\}}$(.*?)(?=^## |\Z)", pricing
    )
    name, body = section[1], section[2]
    about = re.search(r"\[Try it in[^\n]*\n\n(.*?)\n\n", body, re.S)[1]
    files = {}
    for folder, category, suffix, label in (
        ("TXT-Models", "TXT", "", name),
        ("Vision-Models", "VISION", "-vision", f"{name} (Vision)"),
    ):
        files[f"{folder}/{model}{suffix}.toml"] = f"""\
id = "{model}{suffix}"
label = {json.dumps(label, ensure_ascii=False)}
category = "{category}"
platform = "google"
endpoint = "{model}"
description = {json.dumps(" ".join(about.split()), ensure_ascii=False)}

[pricing]
type = "real_time"
input = {price(body, "Input"):.2f}
output = {price(body, "Output"):.2f}
currency = "USD per 1M tokens"
"""
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docs", type=Path, help="read saved pages from this folder")
    docs = parser.parse_args().docs
    pricing = read("pricing.md", docs)
    files = {}
    for model in listed_ids(read("models.md", docs)):
        if answers_in_text(read(f"models/{model}.md", docs)):
            files.update(tomls(model, pricing))
    # A changed page layout must not empty the catalogue.
    if not files:
        raise SystemExit("No text models found; nothing changed.")
    for old in ENDPOINTS.glob("*-Models/*.toml"):
        old.unlink()
    for path, text in files.items():
        (ENDPOINTS / path).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
