import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, Mock

sys.path.insert(0, str(Path(__file__).parent))

from perplexity_api import MAX_SECONDS, POLL_SECONDS, Client, api_key, run_perplexity  # noqa: E402
from perplexity_turn import format_turn  # noqa: E402

RUNNING = {"id": "resp_1", "status": "in_progress", "output": []}
COMPLETED = {
    "id": "resp_1", "status": "completed", "error": None,
    "usage": {"total_tokens": 4789, "cost": {"total_cost": 0.0014}},
    "output": [
        {"type": "search_results", "results": [{"id": 1, "url": "https://a.example"},
                                                {"id": 2, "url": "https://b.example"}]},
        {"type": "message", "content": [{"type": "output_text", "text": "HTTP/2 is RFC 7540.[1][2]"}]},
    ],
}


def reply(obj):
    response = MagicMock()
    response.__enter__.return_value.read.return_value = json.dumps(obj).encode()
    return response


def http_error(code, body=b"{}"):
    return urllib.error.HTTPError("u", code, "msg", {}, io.BytesIO(body))


def fake_client(*responses):
    client = Mock()
    client.submit.return_value = responses[0]
    client.retrieve.side_effect = list(responses[1:])
    return client


def run(client, clock_values=(0, 1, 2, 42)):
    return run_perplexity("q", "deep-research", client, sleep=Mock(), clock=Mock(side_effect=list(clock_values)))


class RunPerplexityTest(unittest.TestCase):
    def test_polls_until_completed_and_returns_text_citations_tokens_cost(self):
        client = fake_client(RUNNING, RUNNING, COMPLETED)
        result = run(client)
        self.assertTrue(result.ok)
        self.assertEqual(client.retrieve.call_count, 2)
        client.retrieve.assert_called_with("resp_1")
        self.assertEqual(result.text, "HTTP/2 is RFC 7540.[1][2]\n\nCitations:\n[1] https://a.example\n[2] https://b.example")
        self.assertEqual((result.id, result.tokens, result.cost_usd, result.seconds), ("resp_1", 4789, 0.0014, 42))

    def test_citations_list_only_the_cited_web_results(self):
        cited_one = json.loads(json.dumps(COMPLETED))
        cited_one["output"][1]["content"][0]["text"] = "RFC 7540.[web:2]"
        self.assertEqual(run(fake_client(cited_one)).text, "RFC 7540.[web:2]\n\nCitations:\n[2] https://b.example")

    def test_report_converts_through_perplexity_turn(self):
        turn = format_turn(run(fake_client(COMPLETED)).text, "## H")
        self.assertIn("[Evidence: https://a.example] [Evidence: https://b.example]", turn)
        self.assertIn("### Sources\n1. https://a.example", turn)

    def test_cancelled_run_is_an_error(self):
        cancelled = {"id": "resp_1", "status": "cancelled", "error": {"code": "cancelled"}, "output": []}
        result = run(fake_client(RUNNING, cancelled))
        self.assertFalse(result.ok)
        self.assertIn("cancelled", result.error)

    def test_gives_up_after_max_seconds_without_cancelling(self):
        client = fake_client(RUNNING, RUNNING)
        result = run(client, clock_values=(0, MAX_SECONDS - POLL_SECONDS, MAX_SECONDS, MAX_SECONDS))
        self.assertFalse(result.ok)
        self.assertIn("not cancelled", result.error)
        client.cancel.assert_not_called()

    def test_http_error_is_reported_with_body(self):
        client = Mock()
        client.submit.side_effect = http_error(401, b'{"error":"bad key"}')
        result = run(client)
        self.assertIn("HTTP 401", result.error)
        self.assertIn("bad key", result.error)

    def test_connection_reset_is_reported(self):
        client = Mock()
        client.submit.return_value = RUNNING
        client.retrieve.side_effect = ConnectionResetError("reset")
        result = run(client)
        self.assertEqual((result.ok, result.id), (False, "resp_1"))
        self.assertIn("connection", result.error)


class ClientTest(unittest.TestCase):
    def test_submit_asks_for_background_mode_with_bearer_key(self):
        opener = Mock(return_value=reply(RUNNING))
        Client("k", opener, Mock()).submit("q", "deep-research")
        request = opener.call_args.args[0]
        self.assertEqual(json.loads(request.data), {"preset": "deep-research", "input": "q", "background": True})
        self.assertEqual(request.get_header("Authorization"), "Bearer k")

    def test_retrieve_gets_the_response_by_id(self):
        opener = Mock(return_value=reply(COMPLETED))
        self.assertEqual(Client("k", opener, Mock()).retrieve("resp_1"), COMPLETED)
        request = opener.call_args.args[0]
        self.assertEqual((request.get_method(), request.full_url), ("GET", "https://api.perplexity.ai/v1/agent/resp_1"))

    def test_rate_limit_is_retried_after_a_pause(self):
        sleep = Mock()
        opener = Mock(side_effect=[http_error(429), reply(RUNNING)])
        self.assertEqual(Client("k", opener, sleep).submit("q", "p"), RUNNING)
        sleep.assert_called_once_with(2)

    def test_rate_limit_gives_up_after_the_last_retry(self):
        opener = Mock(side_effect=[http_error(429)] * 4)
        with self.assertRaises(urllib.error.HTTPError):
            Client("k", opener, Mock()).submit("q", "p")
        self.assertEqual(opener.call_count, 4)

    def test_auth_error_is_not_retried(self):
        opener = Mock(side_effect=[http_error(401)])
        with self.assertRaises(urllib.error.HTTPError):
            Client("k", opener, Mock()).submit("q", "p")
        self.assertEqual(opener.call_count, 1)


class ApiKeyTest(unittest.TestCase):
    def test_environment_wins(self):
        self.assertEqual(api_key({"PERPLEXITY_API_KEY": "env"}, Path("/nonexistent")), "env")

    def test_reads_dotenv_with_export_and_quotes(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / ".env"
            f.write_text("OTHER=1\nexport PERPLEXITY_API_KEY='pplx-x'\n")
            self.assertEqual(api_key({}, f), "pplx-x")

    def test_missing_key_is_none(self):
        self.assertIsNone(api_key({}, Path("/nonexistent")))


if __name__ == "__main__":
    unittest.main()
