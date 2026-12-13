"""Run one Perplexity Agent API request in background mode and save the raw report.

A run attached to a connection is cancelled when the connection drops, and both the hosted
Perplexity MCP server and direct streamed calls lost theirs after a few seconds of deep research
(NOME-12, 2026-12-11). In background mode the run keeps going on Perplexity's side: this script
submits it, then polls GET /v1/agent/{id} until it finishes.

The output file holds Perplexity's text followed by a "Citations:" list, the shape
perplexity_turn.py expects. The key comes from PERPLEXITY_API_KEY in the environment, or from
the repo's .env (gitignored).

Usage: perplexity_api.py --out FILE [--preset deep-research] [--json FILE] < prompt
Prints a JSON summary: ok, id, words, tokens, cost_usd, seconds, error (the text goes to --out).
"""
import argparse
import dataclasses
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

URL = "https://api.perplexity.ai/v1/agent"
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
HTTP_TIMEOUT_SECONDS = 60
POLL_SECONDS = 15
MAX_SECONDS = 1800
RETRY_DELAYS_SECONDS = (2, 5, 15)  # Tier 0 allows one Agent API request per second
RUNNING = ("queued", "in_progress")


@dataclasses.dataclass(frozen=True)
class PerplexityResult:
    ok: bool
    id: str | None
    text: str
    tokens: int
    cost_usd: float
    seconds: int
    error: str | None
    response: dict | None = dataclasses.field(default=None, repr=False)


def api_key(environ=os.environ, env_file: Path = ENV_FILE) -> str | None:
    if environ.get("PERPLEXITY_API_KEY"):
        return environ["PERPLEXITY_API_KEY"]
    if not env_file.exists():
        return None
    for line in env_file.read_text(encoding="utf-8").splitlines():
        name, sep, value = line.strip().removeprefix("export ").partition("=")
        if sep and name.strip() == "PERPLEXITY_API_KEY":
            return value.strip().strip("'\"") or None
    return None


class Client:
    """The two HTTP calls the runner needs, retried on 429."""

    def __init__(self, key: str, opener=urllib.request.urlopen, sleep=time.sleep):
        self._key, self._opener, self._sleep = key, opener, sleep

    def submit(self, prompt: str, preset: str) -> dict:
        body = json.dumps({"preset": preset, "input": prompt, "background": True}).encode()
        return self._call(urllib.request.Request(URL, data=body, method="POST", headers=self._headers()))

    def retrieve(self, response_id: str) -> dict:
        return self._call(urllib.request.Request(f"{URL}/{response_id}", method="GET", headers=self._headers()))

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self._key}", "Content-Type": "application/json"}

    def _call(self, request) -> dict:
        for delay in (*RETRY_DELAYS_SECONDS, None):
            try:
                with self._opener(request, timeout=HTTP_TIMEOUT_SECONDS) as r:
                    return json.loads(r.read())
            except urllib.error.HTTPError as e:
                if e.code != 429 or delay is None:
                    raise
                self._sleep(delay)
        raise AssertionError("unreachable")


CITED = re.compile(r"\[(?:web:)?(\d+)\]")


def report(response: dict) -> str:
    """The answer text, then a Citations list of the search results it cites."""
    urls: dict[int, str] = {}
    parts: list[str] = []
    for item in response.get("output") or []:
        if item.get("type") == "search_results":
            for r in item.get("results") or []:
                urls.setdefault(r["id"], r["url"])
        elif item.get("type") == "message":
            parts += [c["text"] for c in item.get("content", []) if c.get("type") == "output_text"]
    text = "\n\n".join(parts).strip()
    cited = sorted({int(n) for n in CITED.findall(text)} & urls.keys())
    if cited:
        text += "\n\nCitations:\n" + "\n".join(f"[{n}] {urls[n]}" for n in cited)
    return text


def run_perplexity(prompt: str, preset: str, client: Client,
                   sleep=time.sleep, clock=time.monotonic) -> PerplexityResult:
    start = clock()
    elapsed = lambda: int(clock() - start)  # noqa: E731
    response_id = None
    try:
        response = client.submit(prompt, preset)
        response_id = response.get("id")
        while response.get("status") in RUNNING:  # a run paused at a token limit stays in_progress
            if elapsed() >= MAX_SECONDS:
                return PerplexityResult(False, response_id, "", 0, 0.0, elapsed(),
                                        f"still {response['status']} after {MAX_SECONDS}s; not cancelled", response)
            sleep(POLL_SECONDS)
            response = client.retrieve(response_id)
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        return PerplexityResult(False, response_id, "", 0, 0.0, elapsed(), f"HTTP {e.code}: {detail}")
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        return PerplexityResult(False, response_id, "", 0, 0.0, elapsed(), f"connection: {e}")
    usage = response.get("usage") or {}
    tokens = usage.get("total_tokens", 0)
    cost = (usage.get("cost") or {}).get("total_cost", 0.0)
    status = response.get("status")
    if status != "completed" or response.get("error"):
        detail = response.get("error") or response.get("incomplete_details")
        return PerplexityResult(False, response_id, "", tokens, cost, elapsed(),
                                f"{status}: {json.dumps(detail)}", response)
    text = report(response)
    if not text:
        return PerplexityResult(False, response_id, "", tokens, cost, elapsed(), "perplexity returned no text", response)
    return PerplexityResult(True, response_id, text, tokens, cost, elapsed(), None, response)


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Run one Perplexity Agent API request in background mode.")
    p.add_argument("--out", type=Path, required=True, help="raw report (text plus Citations list)")
    p.add_argument("--preset", default="deep-research")
    p.add_argument("--json", type=Path, help="optional copy of the final response object")
    a = p.parse_args(argv[1:])
    key = api_key()
    if not key:
        print(json.dumps({"ok": False, "error": "PERPLEXITY_API_KEY not in the environment or .env"}))
        return 1
    result = run_perplexity(sys.stdin.read(), a.preset, Client(key))
    if a.json and result.response is not None:
        a.json.write_text(json.dumps(result.response, indent=1), encoding="utf-8")
    if result.ok:
        a.out.write_text(result.text + "\n", encoding="utf-8")
    summary = dataclasses.asdict(result)
    summary.pop("response")
    summary["words"] = len(summary.pop("text").split())
    print(json.dumps(summary))
    return 0 if result.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
