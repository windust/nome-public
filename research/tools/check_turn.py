"""Validate one discussion turn against research/PROTOCOL.md.

Usage: python3 research/tools/check_turn.py <turn-file> <role>
Prints one violation per line; exit 1 if there are any.
"""
import re
import sys

HEADER = re.compile(r"^## Round \d+ · .+ · .+$")
CLAIM_TAG = re.compile(r"\[(Evidence: [^\]]+|Hypothesis|Opinion)\]")
OBJECTION = "**Strongest objection to my position:**"
WORD_LIMITS = {"debater": 600, "reviewer": 600, "researcher": 1500}
NEEDS_OBJECTION = {"debater", "reviewer"}
# The researcher reports evidence; a heading that recommends or judges is an argument (NOME-12).
VERDICT_HEADING = re.compile(r"^#+\s*(recommendation|judgment|judgement|conclusion|verdict)s?\b",
                             re.IGNORECASE | re.MULTILINE)
GAPS_HEADING = re.compile(r"^#+\s*gaps\b", re.IGNORECASE | re.MULTILINE)


def check_turn(text: str, role: str) -> list[str]:
    if role not in WORD_LIMITS:
        raise ValueError(f"unknown role: {role}; known: {sorted(WORD_LIMITS)}")
    violations = []
    first_line = next((line for line in text.splitlines() if line.strip()), "")
    if not HEADER.match(first_line.strip()):
        violations.append("missing header")
    if not CLAIM_TAG.search(text):
        violations.append("missing claim tags")
    words, limit = len(text.split()), WORD_LIMITS[role]
    if words > limit:
        violations.append(f"over word limit ({words} > {limit})")
    if role in NEEDS_OBJECTION and OBJECTION not in text:
        violations.append("missing objection line")
    if role == "researcher" and "**Turn failed:**" not in text:
        for m in VERDICT_HEADING.finditer(text):
            violations.append(f"researcher gives a verdict: {m.group(0).strip()}")
        if not GAPS_HEADING.search(text):
            violations.append("researcher report has no Gaps section")
    return violations


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        violations = check_turn(f.read(), argv[2])
    for v in violations:
        print(v)
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
