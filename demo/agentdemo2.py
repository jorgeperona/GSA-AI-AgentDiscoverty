"""Chat local de demostración con una herramienta de datos sintéticos."""

import json
import os
import sys

if __package__:
    from . import agent
else:
    import agent


SYSTEM = (
    "Eres un asistente de seguridad para una demostración. Responde en español. "
    "Puedes consultar una herramienta con señales ficticias; aclara que sus datos "
    "son simulados y no son alertas reales de Global Secure Access."
)
TOOLS = [{
    "type": "function",
    "function": {
        "name": agent.TOOL_NAME,
        "description": "Consulta señales de seguridad ficticias para la demo.",
        "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
    },
}]


def respond(url, deployment, key, history, prompt):
    messages = [*history, {"role": "user", "content": prompt}]
    response = agent.request_completion(url, key, {
        "model": deployment,
        "messages": list(messages),
        "tools": TOOLS,
        "tool_choice": "auto",
    })
    calls = response.get("tool_calls")
    if calls is not None:
        if not isinstance(calls, list) or not calls:
            raise RuntimeError("El modelo devolvió llamadas a herramientas no válidas.")
        results = []
        for call in calls:
            if (
                not isinstance(call, dict)
                or not isinstance(call.get("id"), str)
                or not call["id"]
                or call.get("type") != "function"
                or not isinstance(call.get("function"), dict)
                or call["function"].get("name") != agent.TOOL_NAME
            ):
                raise RuntimeError("El modelo devolvió una llamada a herramienta inesperada.")
            try:
                arguments = json.loads(call["function"]["arguments"])
            except (KeyError, TypeError, ValueError) as error:
                raise RuntimeError("Los argumentos de la herramienta no son válidos.") from error
            if arguments != {}:
                raise RuntimeError("La herramienta de demostración no acepta argumentos.")
            results.append({
                "role": "tool",
                "tool_call_id": call["id"],
                "content": json.dumps(agent.TOOL_RESULT, ensure_ascii=False),
            })
        messages.extend([response, *results])
        response = agent.request_completion(url, key, {
            "model": deployment,
            "messages": list(messages),
        })
    content = response.get("content")
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("El modelo no devolvió una respuesta de texto.")
    messages.append(response)
    history[:] = messages
    return content.strip()


def main():
    try:
        url, deployment, key = agent.configuration(os.environ)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    history = [{"role": "system", "content": SYSTEM}]
    print("Chat de demostración con datos ficticios. Escribe 'salir' para terminar.")
    while True:
        try:
            prompt = input("Tú: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if prompt.casefold() == "salir":
            return 0
        if not prompt:
            continue
        try:
            print(f"Agente: {respond(url, deployment, key, history, prompt)}")
        except RuntimeError as error:
            print(f"Error: {error}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
