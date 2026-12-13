import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from demo import agent


ENV = {
    "AZURE_OPENAI_ENDPOINT": "https://demo.openai.azure.com/",
    "AZURE_OPENAI_DEPLOYMENT": "demo-model",
    "AZURE_OPENAI_API_KEY": "test-key",
}


class Response(io.BytesIO):
    def __init__(self, message):
        super().__init__(json.dumps({"choices": [{"message": message}]}).encode())

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class AgentTests(unittest.TestCase):
    def test_runs_tool_then_returns_summary(self):
        first = {"role": "assistant", "content": None, "tool_calls": [{
            "id": "call-1", "type": "function",
            "function": {"name": agent.TOOL_NAME, "arguments": "{}"},
        }]}
        final = {"role": "assistant", "content": "Investiga el destino."}
        with patch("demo.agent.urllib.request.OpenerDirector.open", side_effect=[Response(first), Response(final)]) as send:
            self.assertEqual(agent.run(ENV), "Investiga el destino.")
        request = send.call_args_list[1].args[0]
        payload = json.loads(request.data)
        self.assertEqual(payload["messages"][-1]["tool_call_id"], "call-1")
        self.assertEqual(json.loads(payload["messages"][-1]["content"]), agent.TOOL_RESULT)
        self.assertEqual(send.call_count, 2)

    def test_rejects_non_azure_or_path_endpoint(self):
        for endpoint in ("http://demo.openai.azure.com", "https://evil.example", "https://demo.openai.azure.com/path"):
            with self.subTest(endpoint=endpoint), self.assertRaises(ValueError):
                agent.configuration({**ENV, "AZURE_OPENAI_ENDPOINT": endpoint})

    def test_rejects_unexpected_tool_without_second_request(self):
        message = {"tool_calls": [{"id": "1", "type": "function", "function": {"name": "other", "arguments": "{}"}}]}
        with patch("demo.agent.urllib.request.OpenerDirector.open", return_value=Response(message)) as send:
            with self.assertRaisesRegex(RuntimeError, "inesperada"):
                agent.run(ENV)
        self.assertEqual(send.call_count, 1)

    def test_http_error_does_not_expose_response_body(self):
        error = urllib.error.HTTPError("https://example", 401, "Unauthorized", {}, io.BytesIO(b"secret"))
        with patch("demo.agent.urllib.request.OpenerDirector.open", side_effect=error):
            with self.assertRaisesRegex(RuntimeError, "HTTP 401") as caught:
                agent.run(ENV)
        self.assertNotIn("secret", str(caught.exception))

    def test_refuses_redirects_to_protect_api_key(self):
        handler = agent.NoRedirect()
        self.assertIsNone(handler.redirect_request(None, None, 302, "Found", {}, "https://evil.example"))


if __name__ == "__main__":
    unittest.main()
