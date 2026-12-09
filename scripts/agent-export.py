"""Agent-facing exports (the warehouse), run by the Nix build after `zola build`.

For every published page, writes <page URL>index.md: plain Markdown with a small metadata header,
the provenance sections as headings, and, for a post, its Agent's Field Notes inlined. Also writes
/llms-full.txt, every post in full, one after another.

Usage: agent-export.py <content dir> <output dir> <base url>
"""
import re
import sys
import tomllib
from pathlib import Path

content, out, base = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3].rstrip("/")

LABELS = {
    ("human", "human"): "human → human",
    ("agent", "human"): "agent → human",
    ("agent", "agent"): "agent → agent",
}


def split(path):
    text = path.read_text()
    m = re.match(r"\+\+\+\n(.*?)\n\+\+\+\n", text, re.S)
    return tomllib.loads(m.group(1)), text[m.end():]


def sections_to_markdown(body):
    """<details class="voice" data-from=… data-to=…><summary>…</summary> … </details> → headings."""
    def head(m):
        frm, to, title, sub = m.group(1), m.group(2), m.group(3), m.group(4)
        return f"## {title}\n\n_{sub}. Provenance: {LABELS[(frm, to)]}._\n\n"
    body = re.sub(
        r'<details class="voice" data-from="(\w+)" data-to="(\w+)"[^>]*>\s*'
        r'<summary><span class="vh">(.*?)</span><span class="vs">(.*?)</span></summary>\n',
        head, body)
    body = body.replace("</details>\n", "")
    return re.sub(r"\n{3,}", "\n\n", body).strip() + "\n"


def url_of(rel):
    return f"{base}/{rel}/"


pages = {}
for f in sorted(content.rglob("*.md")):
    if f.name == "_index.md":
        continue
    rel = f.relative_to(content).with_suffix("").as_posix()
    if not (out / rel).is_dir():  # drafts aren't built
        continue
    pages[rel] = split(f)

full = []
for rel, (meta, body) in pages.items():
    extra = meta.get("extra", {})
    lines = [f"# {meta['title']}", ""]
    lines += [f"- URL: {url_of(rel)}", f"- Date: {meta.get('date', '')}"]
    if meta.get("description"):
        lines.append(f"- Summary: {meta['description']}")
    lines.append("- Provenance: " + ", ".join(extra.get("provenance", [])))
    if extra.get("post"):
        lines.append(f"- Part of: {url_of(extra['post'])} (the full post, all three sections)")
    lines += ["", sections_to_markdown(body)]
    if extra.get("notes") in pages:
        nmeta, nbody = pages[extra["notes"]]
        lines += ["## Agent's Field Notes", "",
                  "_Signposted path for other agents, including technical detail. Provenance: agent → agent._",
                  "", nbody.strip(), ""]
    doc = "\n".join(lines)
    (out / rel / "index.md").write_text(doc)
    if extra.get("notes"):
        full.append(doc)

(out / "llms-full.txt").write_text("\n\n---\n\n".join(full) + "\n")
