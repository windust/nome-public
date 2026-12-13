"""Generate subject-check samples from one or more local models.

Usage:
  subject_check.py --spike-dir D --check-id C --variant V --prompt-file F
                   --models "laptop/gemma4:e4b-it-qat[,endpoint/model...]" [--n 5]
                   [--endpoints research/endpoints.json]

Writes D/evidence/C/<model-slug>/<V>-<i>.md and prints "<model-ref>: <ok>/<n> ok" per model.
"""
import argparse
import dataclasses
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_ENDPOINTS = Path(__file__).resolve().parent.parent / "endpoints.json"
TIMEOUT_SECONDS = 300


@dataclasses.dataclass(frozen=True)
class Endpoint:
    name: str
    base_url: str
    api_key_env: str | None
    num_ctx: int | None = None


@dataclasses.dataclass(frozen=True)
class Sample:
    ok: bool
    text: str
    error: str | None


def load_endpoints(path: Path) -> dict[str, Endpoint]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return {name: Endpoint(name, cfg["base_url"], cfg.get("api_key_env"), cfg.get("num_ctx"))
            for name, cfg in raw.items()}


def resolve(model_ref: str, endpoints: dict[str, Endpoint]) -> tuple[Endpoint, str]:
    name, sep, model = model_ref.partition("/")
    if not sep or name not in endpoints:
        raise SystemExit(f"bad model reference {model_ref!r}; expected <endpoint>/<model> with endpoint in {sorted(endpoints)}")
    return endpoints[name], model


def urlopen_post(url: str, headers: dict, body: dict) -> dict:
    request = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read())


def generate_samples(endpoint: Endpoint, model: str, prompt: str, n: int,
                     post=urlopen_post, env=os.environ) -> list[Sample]:
    headers = {"Content-Type": "application/json"}
    if endpoint.api_key_env:
        key = env.get(endpoint.api_key_env)
        if not key:
            raise SystemExit(f"{endpoint.api_key_env} is not set; export it before running subject checks")
        headers["Authorization"] = f"Bearer {key}"
    messages = [{"role": "user", "content": prompt}]
    if endpoint.num_ctx:
        # Ollama's OpenAI-compatible endpoint ignores the context size, so use its native chat API.
        url = f"{endpoint.base_url}/api/chat"
        body = {"model": model, "messages": messages, "stream": False, "options": {"num_ctx": endpoint.num_ctx}}
    else:
        url = f"{endpoint.base_url}/v1/chat/completions"
        body = {"model": model, "messages": messages}
    samples = []
    for _ in range(n):
        try:
            samples.append(_sample(post(url, headers, body)))
        except (urllib.error.URLError, OSError, KeyError, ValueError) as e:
            samples.append(Sample(False, "", f"{type(e).__name__}: {e}"))
    return samples


def _sample(reply: dict) -> Sample:
    if "choices" in reply:
        text, stop = reply["choices"][0]["message"]["content"], reply["choices"][0].get("finish_reason")
    else:
        text, stop = reply["message"]["content"], reply.get("done_reason")
    if stop == "length":
        return Sample(False, text, "truncated: the model hit its token limit")
    return Sample(True, text, None)


def model_slug(model_ref: str) -> str:
    return model_ref.replace("/", "_").replace(":", "_")


def main(argv: list[str], post=urlopen_post, env=os.environ) -> int:
    p = argparse.ArgumentParser(description="Generate subject-check samples.")
    p.add_argument("--spike-dir", type=Path, required=True)
    p.add_argument("--check-id", required=True)
    p.add_argument("--variant", required=True)
    p.add_argument("--prompt-file", type=Path, required=True)
    p.add_argument("--models", required=True)
    p.add_argument("--n", type=int, default=5)
    p.add_argument("--endpoints", type=Path, default=DEFAULT_ENDPOINTS)
    a = p.parse_args(argv[1:])
    endpoints = load_endpoints(a.endpoints)
    prompt = a.prompt_file.read_text(encoding="utf-8")
    for model_ref in [m.strip() for m in a.models.split(",") if m.strip()]:
        endpoint, model = resolve(model_ref, endpoints)
        samples = generate_samples(endpoint, model, prompt, a.n, post=post, env=env)
        out_dir = a.spike_dir / "evidence" / a.check_id / model_slug(model_ref)
        out_dir.mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(samples, start=1):
            content = s.text if s.ok else f"FAILED: {s.error}"
            (out_dir / f"{a.variant}-{i}.md").write_text(content.rstrip() + "\n", encoding="utf-8")
        print(f"{model_ref}: {sum(s.ok for s in samples)}/{a.n} ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
