"""Turn a raw Perplexity response into a protocol turn, without changing its content.

Adds the header line, replaces numbered citations [n] with [Evidence: <url>], and moves the
citation list to a "### Sources" section. Everything else is kept as Perplexity wrote it.

Usage: perplexity_turn.py <raw-response-file> <header-line> <turn-file>
"""
import json
import re
import sys

CITATIONS_HEADING = re.compile(r"^\s*(Citations|Sources|References):\s*$", re.MULTILINE | re.IGNORECASE)
CITATION_LINE = re.compile(r"^\s*\[(\d+)\]\s*(\S+)", re.MULTILINE)
CITATION_REF = re.compile(r"\[(?:web:)?(\d+)\]")  # the Agent API cites as [web:n]


def _unwrap(raw: str) -> str:
    stripped = raw.strip()
    if stripped.startswith("{"):
        try:
            data = json.loads(stripped)
            for key in ("response", "content", "answer", "text"):
                if isinstance(data.get(key), str):
                    return data[key]
        except json.JSONDecodeError:
            pass
    return raw


def format_turn(raw: str, header: str) -> str:
    text = _unwrap(raw)
    match = CITATIONS_HEADING.search(text)
    body, citation_block = (text[:match.start()], text[match.end():]) if match else (text, "")
    later = CITATIONS_HEADING.search(citation_block)
    if later:  # Perplexity can append a second, differently numbered list; the text cites the first
        citation_block = citation_block[:later.start()]
    urls = {int(n): url for n, url in CITATION_LINE.findall(citation_block)}

    def replace(m):
        n = int(m.group(1))
        return f"[Evidence: {urls[n]}]" if n in urls else f"[{n}: no matching source]"

    body = CITATION_REF.sub(replace, body)
    body = re.sub(r"\](\[Evidence:)", r"] \1", body)  # [a][b] -> [a] [b]
    sources = "\n".join(f"{n}. {urls[n]}" for n in sorted(urls))
    turn = f"{header}\n\n{body.strip()}\n"
    if sources:
        turn += f"\n### Sources\n{sources}\n"
    return turn


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        turn = format_turn(f.read(), argv[2])
    with open(argv[3], "w", encoding="utf-8") as f:
        f.write(turn)
    print(len(turn.split()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
