# Configurar una prompt policy para la demo

Esta guía añade una política de **Prompt Injection Protection** de Global Secure Access (GSA) al piloto. Es independiente de AI agent discovery: intenta bloquear prompts identificados como ataques de inyección, pero no garantiza descubrir ni clasificar el agente.

La política analiza contenido, puede bloquear solicitudes y está sujeta a límites de solicitudes; al alcanzar esos límites, GSA puede bloquear las peticiones posteriores. Usar únicamente datos ficticios y aplicar la configuración al grupo de prueba.

## 1. Prerrequisitos

- Licencia de Microsoft Entra Internet Access para el piloto y roles **Global Secure Access Administrator** y, para acceso condicional, **Conditional Access Administrator**.
- Cliente GSA conectado y perfil de Internet Access asignado al usuario piloto.
- [Inspección TLS configurada](tls-inspection.md) y certificado de confianza instalado en la VM. Comprobar que GSA adquiere e inspecciona el tráfico al destino antes de probar la política.
- [Agente interactivo](vm-agent-setup.md#4-ejecutar-el-agente-de-demostración) y despliegue de GPT-4o configurados.

## 2. Crear la política

1. En el [centro de administración de Microsoft Entra](https://entra.microsoft.com), ir a **Global Secure Access > Secure > Prompt policies** y seleccionar **Create policy**.
2. En **Basics**, introducir un nombre, por ejemplo `Demo-GSA-Prompt-Pilot`, y una descripción. Seleccionar **Next**.
3. En **Rules**, seleccionar **Add rule**. Introducir un nombre, prioridad y estado habilitado; establecer **Action** en **Block**.
4. Seleccionar **+ Conversation scheme**. Para el endpoint propio de Foundry, seleccionar **Custom** en **Type**.
5. En **URL**, introducir la URL exacta de Chat Completions del recurso, con formato `https://NOMBRE.services.ai.azure.com/openai/v1/chat/completions`. Sustituir `NOMBRE` por el recurso real. Si se usa un endpoint `*.openai.azure.com`, utilizar ese host. Aunque la variable del script termine en `/responses`, el agente envía las peticiones a `/openai/v1/chat/completions`.
6. En **JSON path**, indicar dónde se encuentra el texto en el cuerpo de la solicitud. El primer prompt del usuario en ambos scripts está en `messages[1].content`: como punto de partida para una prueba del primer turno, se puede probar `$.messages[1].content` si el portal acepta esa sintaxis. La documentación de Microsoft consultada no especifica la sintaxis admitida ni confirma esta expresión; validarla en el tenant.
7. Seleccionar **Add** para agregar el esquema, guardar la regla y continuar con **Next > Create**.

**Límite de esta configuración:** el chat conserva el historial y añade los nuevos mensajes al final de `messages`; `messages[1]` solo corresponde al primer prompt del usuario, no a los posteriores. Para probar otro prompt con esa ruta, iniciar una nueva sesión. No considerar protegidos todos los turnos hasta validar una ruta compatible que seleccione los mensajes de usuario pertinentes.

## 3. Vincular al perfil piloto

1. Ir a **Global Secure Access > Secure > Security profiles** y seleccionar el perfil piloto que ya contiene la política TLS.
2. En **Link policies**, seleccionar **+ Link a policy > Existing prompt policy**.
3. Elegir la política creada y seleccionar **Add**.
4. Comprobar que el perfil sigue asignado solo al grupo piloto mediante la directiva de acceso condicional descrita en la [guía TLS](tls-inspection.md#4-asignar-el-perfil-solo-al-grupo-piloto). No es necesario crear otra directiva si la existente ya asigna ese perfil.

## 4. Comprobar y revertir

1. Iniciar una sesión nueva de `agentdemo2.py` y enviar un prompt de prueba inocuo y ficticio. Comprobar que el agente responde.
2. En **Global Secure Access > Monitor > Traffic logs**, buscar usuario, destino y hora. Confirmar adquisición e inspección TLS; comprobar los detalles de la política y el resultado disponibles en el tenant.
3. Una respuesta correcta no demuestra que la regla de prompts haya analizado el contenido. Verificar por separado la coincidencia del esquema y los registros de la política; si no hay evidencia, revisar la URL, la ruta JSON, el perfil y las asignaciones. No se garantiza el bloqueo de un prompt concreto.
4. Al terminar, desvincular la política del perfil piloto y eliminarla solo si se creó para la demo y no tiene otras dependencias. Conservar las políticas y asignaciones preexistentes.

## Referencia

- [Configurar Prompt Injection Protection en GSA](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-ai-prompt-injection-protection)
