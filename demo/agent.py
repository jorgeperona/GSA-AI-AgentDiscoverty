"""Agente local de demostración con una herramienta de datos sintéticos."""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request


SYSTEM = (
    "Eres un asistente de seguridad para una demostración. Utiliza la herramienta "
    "disponible y resume sus resultados en español. Los datos son ficticios."
)
PROMPT = "Revisa las señales de seguridad de la demo y recomienda una acción breve."
TOOL_NAME = "consultar_senales_demo"
TOOL_RESULT = {
    "origen": "datos sintéticos",
    "senal": "Una aplicación de IA desconocida accedió a un servicio externo.",
    "accion_sugerida": "Investigar el destino y el propietario de la aplicación.",
}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def configuration(environ):
    endpoint = environ.get("AZURE_OPENAI_ENDPOINT", "").strip()
    deployment = environ.get("AZURE_OPENAI_DEPLOYMENT", "").strip()
    key = environ.get("AZURE_OPENAI_API_KEY", "").strip()
    if not endpoint or not deployment or not key:
        raise ValueError(
            "Define AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_DEPLOYMENT y "
            "AZURE_OPENAI_API_KEY en el entorno."
        )
    parsed = urllib.parse.urlsplit(endpoint)
    host = (parsed.hostname or "").lower()
    if (
        parsed.scheme != "https"
        or not host.endswith((".openai.azure.com", ".services.ai.azure.com"))
        or parsed.username
        or parsed.password
        or parsed.port not in (None, 443)
        or parsed.path not in (
            "", "/", "/openai/v1", "/openai/v1/",
            "/openai/v1/responses", "/openai/v1/chat/completions",
        )
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError(
            "AZURE_OPENAI_ENDPOINT debe ser un endpoint HTTPS de Foundry "
            "*.openai.azure.com o *.services.ai.azure.com, sin parámetros, "
            "con la raíz o una ruta /openai/v1 compatible."
        )
    return f"https://{host}/openai/v1/chat/completions", deployment, key


def request_completion(url, key, payload):
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "api-key": key},
        method="POST",
    )
    try:
        opener = urllib.request.build_opener(NoRedirect())
        with opener.open(request, timeout=60) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"Foundry devolvió HTTP {error.code}; revisa acceso, modelo y configuración."
        ) from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError(
            "No se pudo conectar con Foundry. Revisa red, DNS y confianza TLS."
        ) from error
    except (ValueError, UnicodeDecodeError) as error:
        raise RuntimeError("Foundry devolvió una respuesta JSON no válida.") from error
    try:
        message = result["choices"][0]["message"]
        if not isinstance(message, dict):
            raise TypeError("El mensaje no es un objeto")
        return message
    except (KeyError, IndexError, TypeError) as error:
        raise RuntimeError("La respuesta de Foundry no contiene un mensaje válido.") from error


def run(environ):
    url, deployment, key = configuration(environ)
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": PROMPT},
    ]
    tools = [{
        "type": "function",
        "function": {
            "name": TOOL_NAME,
            "description": "Consulta señales de seguridad ficticias para la demo.",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
        },
    }]
    first = request_completion(url, key, {
        "model": deployment,
        "messages": messages,
        "tools": tools,
        "tool_choice": {"type": "function", "function": {"name": TOOL_NAME}},
    })
    calls = first.get("tool_calls")
    if not isinstance(calls, list) or len(calls) != 1:
        raise RuntimeError("El modelo no devolvió la única llamada a herramienta esperada.")
    call = calls[0]
    if (
        not isinstance(call, dict)
        or not isinstance(call.get("id"), str)
        or not call["id"]
        or call.get("type") != "function"
        or not isinstance(call.get("function"), dict)
        or call["function"].get("name") != TOOL_NAME
    ):
        raise RuntimeError("El modelo devolvió una llamada a herramienta inesperada.")
    try:
        arguments = json.loads(call["function"]["arguments"])
    except (KeyError, TypeError, ValueError) as error:
        raise RuntimeError("Los argumentos de la herramienta no son válidos.") from error
    if arguments != {}:
        raise RuntimeError("La herramienta de demostración no acepta argumentos.")
    messages.extend([
        first,
        {"role": "tool", "tool_call_id": call["id"], "content": json.dumps(TOOL_RESULT, ensure_ascii=False)},
    ])
    final = request_completion(url, key, {"model": deployment, "messages": messages})
    content = final.get("content")
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("El modelo no devolvió un resumen de texto.")
    return content.strip()


def main():
    try:
        print(run(os.environ))
    except (ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
