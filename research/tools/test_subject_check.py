import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).parent))

from subject_check import Endpoint, generate_samples, main, resolve  # noqa: E402

LAPTOP = Endpoint("laptop", "http://localhost:11434", None)
LITELLM = Endpoint("litellm", "http://127.0.0.1:4000", "LITELLM_API_KEY")
EPS = {"laptop": LAPTOP, "litellm": LITELLM}
REPLY = {"choices": [{"message": {"content": "x = 1"}}]}


class SubjectCheckTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "endpoints.json").write_text(
            '{"laptop": {"base_url": "http://l:1", "api_key_env": null},'
            ' "litellm": {"base_url": "http://m:2", "api_key_env": "LITELLM_API_KEY"}}')
        (self.root / "prompt.md").write_text("Write a record.")

    def tearDown(self):
        self._tmp.cleanup()

    def _main(self, models, post, env=None, n="2"):
        return main(["x", "--spike-dir", str(self.root / "S"), "--check-id", "c1", "--variant", "braces",
                     "--prompt-file", str(self.root / "prompt.md"), "--models", models, "--n", n,
                     "--endpoints", str(self.root / "endpoints.json")], post=post, env=env or {})

    def test_resolve_splits_on_first_slash(self):
        ep, model = resolve("laptop/gemma4:e4b-it-qat", EPS)
        self.assertEqual((ep.name, model), ("laptop", "gemma4:e4b-it-qat"))

    def test_generates_n_samples(self):
        post = Mock(return_value=REPLY)
        samples = generate_samples(LAPTOP, "m", "p", 5, post=post, env={})
        self.assertEqual([s.text for s in samples], ["x = 1"] * 5)
        self.assertEqual(post.call_count, 5)

    def test_no_auth_header_without_key_env(self):
        post = Mock(return_value=REPLY)
        generate_samples(LAPTOP, "m", "p", 1, post=post, env={})
        url, headers, body = post.call_args.args
        self.assertTrue(url.endswith("/v1/chat/completions"))
        self.assertNotIn("Authorization", headers)
        self.assertEqual(body["model"], "m")

    def test_num_ctx_uses_ollama_native_chat_with_context_option(self):
        ollama = Endpoint("laptop", "http://l:1", None, 16384)
        post = Mock(return_value={"message": {"content": "x = 1"}, "done_reason": "stop"})
        samples = generate_samples(ollama, "m", "p", 1, post=post, env={})
        url, _, body = post.call_args.args
        self.assertEqual(url, "http://l:1/api/chat")
        self.assertEqual((body["options"], body["stream"]), ({"num_ctx": 16384}, False))
        self.assertEqual(samples[0].text, "x = 1")

    def test_truncated_reply_is_a_failed_sample(self):
        cut = {"choices": [{"message": {"content": "[ {"}, "finish_reason": "length"}]}
        samples = generate_samples(LAPTOP, "m", "p", 1, post=Mock(return_value=cut), env={})
        self.assertEqual((samples[0].ok, samples[0].error), (False, "truncated: the model hit its token limit"))
        ollama = Endpoint("laptop", "http://l:1", None, 4096)
        cut_native = {"message": {"content": "[ {"}, "done_reason": "length"}
        samples = generate_samples(ollama, "m", "p", 1, post=Mock(return_value=cut_native), env={})
        self.assertFalse(samples[0].ok)

    def test_bearer_header_with_key_env(self):
        post = Mock(return_value=REPLY)
        generate_samples(LITELLM, "m", "p", 1, post=post, env={"LITELLM_API_KEY": "k"})
        self.assertEqual(post.call_args.args[1]["Authorization"], "Bearer k")

    def test_missing_key_message(self):
        with self.assertRaises(SystemExit) as ctx:
            generate_samples(LITELLM, "m", "p", 1, post=Mock(), env={})
        self.assertEqual(str(ctx.exception), "LITELLM_API_KEY is not set; export it before running subject checks")

    def test_one_model_failing_does_not_stop_others(self):
        def post(url, headers, body):
            if url.startswith("http://l:1"):
                raise urllib.error.URLError("host down")
            return REPLY
        self._main("laptop/a,litellm/b", post, env={"LITELLM_API_KEY": "k"})
        failed = (self.root / "S/evidence/c1/laptop_a/braces-1.md").read_text()
        ok = (self.root / "S/evidence/c1/litellm_b/braces-1.md").read_text()
        self.assertIn("FAILED:", failed)
        self.assertEqual(ok, "x = 1\n")

    def test_writes_evidence_files(self):
        self._main("laptop/gemma4:e4b-it-qat", Mock(return_value=REPLY), n="5")
        d = self.root / "S/evidence/c1/laptop_gemma4_e4b-it-qat"
        self.assertEqual(sorted(p.name for p in d.iterdir()), [f"braces-{i}.md" for i in range(1, 6)])


if __name__ == "__main__":
    unittest.main()
