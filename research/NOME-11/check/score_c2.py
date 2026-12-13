"""Score NOME-11 check c2: does the model declare the same function name twice (an overload)?

For each sample: extract the code block, list the `fn` names, flag a repeated name, and compile
the module with the revision 1 `nome build`. Variant B (ban stated) passes when no name repeats
and the module compiles. Usage: python3 score_c2.py <O|B> <sample.md>...
"""
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

NOME = Path(__file__).resolve().parents[3] / "toolchain/build/install/nome/bin/nome"


def code_of(sample: str) -> str:
    m = re.search(r"```[a-zA-Z]*\s*\n(.*?)```", sample, re.S)
    return (m.group(1) if m else sample).strip() + "\n"


def fn_names(code: str) -> list[str]:
    return re.findall(r"^\s*fn\s+([A-Za-z_]\w*)\s*\(", code, re.M)


def compiles(code: str) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp, "src")
        src.mkdir()
        m = re.search(r"^\s*module\s+(\w+)", code, re.M)
        (src / f"{m.group(1) if m else 'Booking'}.nome").write_text(code, encoding="utf-8")
        r = subprocess.run([str(NOME), "build", "-o", str(Path(tmp, "out")), str(src)],
                           capture_output=True, text=True)
        return r.returncode == 0, (r.stdout + r.stderr).strip()[:300]


def score(sample: str) -> dict:
    code = code_of(sample)
    names = fn_names(code)
    repeated = sorted(n for n, c in Counter(names).items() if c > 1)
    ok, out = compiles(code)
    return {"fn_names": names, "repeated": repeated, "overloads": bool(repeated), "compiles": ok,
            "pass": ok and not repeated, "compiler": "" if ok else out}


def main(argv: list[str]) -> int:
    for path in argv[2:]:
        print(json.dumps({"check": "c2", "variant": argv[1], "sample": Path(path).name,
                          **score(Path(path).read_text(encoding="utf-8"))}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
