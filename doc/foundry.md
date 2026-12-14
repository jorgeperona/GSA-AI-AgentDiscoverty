# Agente local con Microsoft Foundry

La demo ejecuta un agente local personalizado desde una VM Windows. El agente utiliza el modelo **GPT-4o** de Azure OpenAI en Microsoft Foundry para generar actividad de red que GSA puede registrar si adquiere el tráfico. La inspección TLS se comprueba por separado. La demo de visibilidad de red no requiere una licencia de Microsoft Defender for Endpoint.

El [README](../README.md) describe la demo. Para preparar y ejecutar el agente, seguir [Configurar el agente en la VM paso a paso](vm-agent-setup.md). La [guía de GSA](gsa.md) y la [guía TLS](tls-inspection.md) cubren la red y la inspección. El [artículo web](https://jorgeperona.github.io/GSA-AI-AgentDiscoverty/#preparacion) resume la preparación del entorno.

## Qué hace el agente

El script [`demo/agent.py`](../demo/agent.py) se ejecuta en la VM, no como agente alojado en Foundry:

1. Envía al modelo una solicitud con datos sintéticos mediante Chat Completions.
2. Procesa una llamada del modelo a una función local que devuelve señales ficticias.
3. Envía el resultado de la función al modelo e imprime un resumen.

La función no consulta datos reales, no modifica recursos y no utiliza MCP. El agente realiza solicitudes HTTPS al endpoint de Azure OpenAI; cada ejecución puede consumir cuota y generar costes.

La variante interactiva [`demo/agentdemo2.py`](../demo/agentdemo2.py) usa el mismo despliegue y permite conversar desde la terminal. Necesita `agent.py` en la misma carpeta; las señales de su herramienta también son ficticias.

> AI agent discovery está en preview. La detección del tráfico de este agente como **agentic traffic** no clasificado depende de las señales observadas y no está garantizada. Una respuesta del modelo tampoco demuestra que GSA haya capturado o inspeccionado la conexión. La identificación por tipo de agente local y el inventario de Defender requieren licencia y prerrequisitos de Defender for Endpoint; no forman parte del objetivo de esta demo sin Defender.

## Prerrequisitos

- Una suscripción de Azure con permisos para crear o usar un recurso Azure OpenAI y desplegar un modelo. Comprobar disponibilidad regional, cuota y costes.
- Un recurso accesible desde la VM con autenticación por clave habilitada y un despliegue de **GPT-4o**, compatible con **Chat Completions** y llamadas a funciones.
- VM Windows 11 de prueba, Python **3.10 o posterior**, y una copia de este repositorio. El script usa solo la biblioteca estándar de Python.
- Cliente GSA y perfil Internet Access. La [inspección TLS](tls-inspection.md) permite la inspección de tráfico HTTPS elegible y requiere confiar en el certificado raíz en la VM.

El script acepta endpoints HTTPS `*.openai.azure.com` y `*.services.ai.azure.com`, sin parámetros. Se puede indicar la raíz del recurso o la URL de Responses que muestra Foundry; el script utilizará la ruta de Chat Completions. Si el recurso solo ofrece otro dominio o únicamente conectividad privada, es necesario adaptar el agente y comprobar la ruta antes de utilizarlo en este escenario.

## Preparar el modelo

1. Abrir [Microsoft Foundry](https://ai.azure.com/), activar **New Foundry** y seleccionar o crear un proyecto asociado a un recurso compatible con Azure OpenAI.
2. Ir a **Build > Catalog > Model Catalog**, buscar **gpt-4o** y abrir su ficha.
3. Seleccionar **Deploy > Default settings** o **Custom settings**, revisar la región, el tipo de despliegue, la cuota y el coste, y seleccionar **Deploy**. Comprobar que el despliegue figura como **Succeeded** en **Build > Models**.
4. Abrir los detalles del despliegue y anotar el **endpoint** del recurso y el **nombre del despliegue**; este último puede diferir de `gpt-4o`. Si Foundry muestra una URL terminada en `/openai/v1/responses`, se puede usar tal cual; el script llamará a Chat Completions. No crear un agente en Foundry: el agente es el script que se ejecuta en la VM.
5. Obtener una clave de prueba mediante los permisos y procedimientos de la organización. Mantenerla fuera del repositorio, capturas y grabaciones; no pegarla en comandos ni ficheros.
6. Verificar que la configuración de red permite a la VM acceder al recurso. El acceso privado o el bypass de tráfico Microsoft pueden hacer que la conexión no pase por el perfil Internet Access de GSA.

La disponibilidad de GPT-4o depende de la región y la cuota. El script no está preparado para usar GPT-5.6 Terra sin cambios: Chat Completions con funciones requiere `reasoning_effort: none` para ese modelo.

Este script usa una clave en una variable de entorno para simplificar el laboratorio. La clave queda accesible temporalmente al proceso y a procesos con acceso a su entorno; para un sistema real deben seguirse las prácticas de autenticación y gestión de secretos de la organización.

Para preparar la VM, configurar las variables, ejecutar el agente, investigar la conectividad y limpiar la sesión, seguir [Configurar el agente en la VM](vm-agent-setup.md).

## Correlacionar con GSA

1. Registrar el usuario, la VM, el FQDN del endpoint y la hora de ejecución, sin guardar la clave ni datos sensibles.
2. En **Global Secure Access > Monitor > Traffic logs**, comprobar si aparece la conexión y si el destino es elegible para inspección TLS.
3. En **Agents > Discovered agents**, revisar el intervalo temporal y buscar actividad no clasificada, si aparece. Contrastar usuarios, dispositivos, destinos y transacciones.

Si el destino usa un bypass de tráfico Microsoft o una ruta privada, una solicitud satisfactoria puede no pasar por Internet Access. Si no se observa la conexión o no se inspecciona, revisar las reglas y limitaciones siguiendo la [guía de GSA](gsa.md#4-generar-y-comprobar-el-tráfico). No desactivar la validación TLS ni cambiar bypasses compartidos sin evaluar su impacto.

## Diagnóstico y limpieza

- **Error HTTP 401 o 403:** comprobar la clave, permisos y restricciones de red del recurso sin mostrar secretos.
- **Error de modelo o solicitud:** verificar el nombre del despliegue y que el modelo admita Chat Completions con llamadas a funciones.
- **Error de conexión o TLS:** comprobar DNS, conectividad y que Python confía en la CA apropiada. No desactivar la validación del certificado.
- **La aplicación responde pero no aparece una detección:** verificar primero adquisición y TLS en GSA. La detección no clasificada no está garantizada.

Al terminar, cerrar la sesión de prueba y eliminar únicamente los recursos y despliegues de Foundry creados para la demo que ya no se necesiten. La [limpieza de GSA](gsa.md#6-diagnóstico-y-limpieza) cubre los cambios de red del piloto.

## Referencias

- [AI agent discovery en Global Secure Access](https://learn.microsoft.com/en-us/entra/global-secure-access/concept-ai-agent-discovery)
- [Desplegar un modelo en el nuevo Foundry](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/deploy-foundry-models)
- [Chat Completions en Foundry](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/chatgpt)
- [Configurar el agente en la VM paso a paso](vm-agent-setup.md)
