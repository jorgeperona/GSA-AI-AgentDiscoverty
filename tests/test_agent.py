import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from demo import agent, agentdemo2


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

    def test_accepts_foundry_endpoints_and_uses_chat_completions(self):
        for endpoint in (
            "https://demo.openai.azure.com/",
            "https://demo.services.ai.azure.com",
            "https://demo.services.ai.azure.com/openai/v1/",
            "https://demo.services.ai.azure.com/openai/v1/responses",
            "https://demo.services.ai.azure.com/openai/v1/chat/completions",
        ):
            with self.subTest(endpoint=endpoint):
                url, deployment, key = agent.configuration({**ENV, "AZURE_OPENAI_ENDPOINT": endpoint})
                self.assertEqual(url, endpoint.split("/openai/")[0].rstrip("/") + "/openai/v1/chat/completions")
                self.assertEqual((deployment, key), ("demo-model", "test-key"))

    def test_rejects_untrusted_or_invalid_endpoints(self):
        for endpoint in (
            "http://demo.openai.azure.com",
            "https://evil.example",
            "https://demo.services.ai.azure.com.evil.example/openai/v1/responses",
            "https://demo.services.ai.azure.com/path",
            "https://demo.services.ai.azure.com/openai/v1/responses?api-version=1",
            "https://user@demo.services.ai.azure.com",
            "https://demo.services.ai.azure.com:8443",
        ):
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


class InteractiveAgentTests(unittest.TestCase):
    def test_conversation_preserves_history_and_deployment(self):
        history = [{"role": "system", "content": agentdemo2.SYSTEM}]
        responses = [
            {"role": "assistant", "content": "Primera respuesta"},
            {"role": "assistant", "content": "Segunda respuesta"},
        ]
        with patch.object(agent, "request_completion", side_effect=responses) as send:
            self.assertEqual(agentdemo2.respond("url", "gpt-4o", "key", history, "Hola"), "Primera respuesta")
            self.assertEqual(agentdemo2.respond("url", "gpt-4o", "key", history, "¿Y después?"), "Segunda respuesta")
        payload = send.call_args_list[1].args[2]
        self.assertEqual(payload["model"], "gpt-4o")
        self.assertEqual([item["content"] for item in payload["messages"][1:]],
                         ["Hola", "Primera respuesta", "¿Y después?"])

    def test_tool_result_is_fictional_and_added_to_history(self):
        history = [{"role": "system", "content": agentdemo2.SYSTEM}]
        tool_call = {"role": "assistant", "content": None, "tool_calls": [{
            "id": "call-1", "type": "function",
            "function": {"name": agent.TOOL_NAME, "arguments": "{}"},
        }]}
        final = {"role": "assistant", "content": "Es una señal ficticia."}
        with patch.object(agent, "request_completion", side_effect=[tool_call, final]) as send:
            self.assertEqual(agentdemo2.respond("url", "gpt-4o", "key", history, "Consulta la señal"),
                             "Es una señal ficticia.")
        tool_result = send.call_args_list[1].args[2]["messages"][-1]
        self.assertEqual(tool_result["tool_call_id"], "call-1")
        self.assertEqual(json.loads(tool_result["content"]), agent.TOOL_RESULT)
        self.assertEqual(history[-1], final)

    def test_failed_turn_does_not_change_history(self):
        history = [{"role": "system", "content": agentdemo2.SYSTEM}]
        invalid = {"role": "assistant", "tool_calls": [{
            "id": "call-1", "type": "function",
            "function": {"name": "unknown", "arguments": "{}"},
        }]}
        with patch.object(agent, "request_completion", return_value=invalid):
            with self.assertRaisesRegex(RuntimeError, "inesperada"):
                agentdemo2.respond("url", "gpt-4o", "key", history, "Consulta")
        self.assertEqual(history, [{"role": "system", "content": agentdemo2.SYSTEM}])


if __name__ == "__main__":
    unittest.main()
