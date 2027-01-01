from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
errors = []

for markdown in ROOT.rglob("*.md"):
    if any(part in {".git", "node_modules"} for part in markdown.parts):
        continue
    text = markdown.read_text(encoding="utf-8")
    for raw in LINK_RE.findall(text):
        target = raw.strip().split(maxsplit=1)[0].strip("<>")
        if not target or target.startswith("#"):
            continue
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc:
            continue
        path = unquote(parsed.path)
        if not path:
            continue
        resolved = (markdown.parent / path).resolve()
        try:
            resolved.relative_to(ROOT)
        except ValueError:
            errors.append(f"{markdown.relative_to(ROOT)}: link escapes repository: {target}")
            continue
        if not resolved.exists():
            errors.append(f"{markdown.relative_to(ROOT)}: missing target: {target}")

if errors:
    print("\n".join(errors))
    sys.exit(1)

print("Markdown relative-link check passed.")
