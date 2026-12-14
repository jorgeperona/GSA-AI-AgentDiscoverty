# Preparar y ejecutar el agente en una VM Windows

Esta guía configura el agente local personalizado de la demo en una VM Windows 11. El agente llama a un modelo de Microsoft Foundry y utiliza únicamente datos de seguridad ficticios. El script está en [`demo/agent.py`](../demo/agent.py).

Como alternativa, [`demo/agentdemo2.py`](../demo/agentdemo2.py) permite conversar con el mismo despliegue de GPT-4o desde la terminal. Este segundo script necesita tener `agent.py` en la misma carpeta.

La demo no requiere Defender for Endpoint. Sin embargo, **no se debe presentar la identificación del agente local por tipo ni el inventario de Defender como resultado**. El resultado principal son los registros de red de GSA; si AI agent discovery clasifica la actividad como tráfico agéntico no clasificado, se puede mostrar como señal experimental, no garantizada.

La descripción del escenario está en [Foundry](foundry.md); la configuración de adquisición y TLS está en [Configurar GSA](gsa.md) y [Activar TLS inspection](tls-inspection.md).

## Preparar el entorno

Desplegar una VM Windows 11 y unirla a Microsoft Entra, o utilizar una VM unida de forma híbrida, para el usuario piloto. Instalar el cliente de Global Secure Access, disponible en el centro de administración de Microsoft Entra en **Global Secure Access > Connect > Client download**.

Instalar también [Python para Windows](https://www.python.org/downloads/windows/), [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli) y [Claude Desktop](https://claude.com/download). GitHub Copilot CLI y Claude Desktop complementan el escenario; no son necesarios para ejecutar los scripts Python. [GitHub CLI](https://cli.github.com/) es una herramienta distinta que puede utilizarse para obtener el repositorio.

## Prerrequisitos

- VM Windows 11 unida o híbrida a Microsoft Entra, conectada al tenant y al usuario piloto.
- Cliente GSA instalado y conectado con el perfil Internet Access aplicado, si la VM se usará para recopilar registros.
- Python 3.10 o posterior. El script utiliza solo la biblioteca estándar y no necesita instalar paquetes Python.
- Acceso al repositorio desde la VM, o una copia aprobada que contenga `demo/agent.py`.
- Recurso Azure OpenAI accesible desde la VM, modelo **GPT-4o** desplegado, endpoint y clave de prueba.
- Cuota disponible y autorización para utilizar el despliegue. Comprobar el coste estimado según la configuración del recurso.

## 1. Preparar Windows y obtener el código

1. Iniciar sesión en la VM con el usuario de prueba.
2. Abrir PowerShell y verificar Python:

   ```powershell
   py -3 --version
   ```

   Debe informar Python 3.10 o posterior.

3. Obtener una copia del repositorio mediante un método autenticado aprobado. Si Git y GitHub CLI ya están instalados y autenticados:

   ```powershell
   gh repo clone jorgeperona/GSA-AI-AgentDiscoverty
   cd GSA-AI-AgentDiscoverty
   ```

   Si se usa otra copia, navegar a su raíz. Comprobar que `demo\agent.py` existe:

   ```powershell
   Test-Path .\demo\agent.py
   ```

## 2. Preparar el modelo de Foundry

1. Crear o seleccionar un recurso Azure OpenAI y desplegar **GPT-4o** en el nuevo Microsoft Foundry. La guía de [Foundry](foundry.md#preparar-el-modelo) contiene los pasos. No es necesario crear un agente en Foundry: el script se ejecuta localmente en la VM.
2. Obtener el endpoint del recurso y el nombre exacto del despliegue. El endpoint puede usar `*.services.ai.azure.com` o `*.openai.azure.com`; se acepta la raíz o la URL `/openai/v1/responses` mostrada en Foundry, sin parámetros.
3. Obtener una clave de prueba conforme a las normas de la organización. No guardarla en el repositorio, historial de comandos, capturas ni vídeo.
4. Confirmar que la configuración de red de Foundry permite la conexión desde la VM. El acceso privado o el bypass del tráfico Microsoft pueden impedir que el tráfico pase por el perfil Internet Access de GSA.

## 3. Comprobar GSA antes de ejecutar

1. Confirmar que el cliente GSA está conectado con el usuario piloto.
2. Confirmar que el perfil Internet Access y la política TLS están aplicados. Para configurar la inspección y confiar en el certificado raíz, seguir [Activar TLS inspection](tls-inspection.md).
3. En PowerShell, iniciar una comprobación contra el endpoint de servicio sin incluir claves en la URL:

   ```powershell
   Test-NetConnection NOMBRE.services.ai.azure.com -Port 443
   ```

   Esta comprobación solo verifica conectividad TCP; no demuestra que TLS se inspeccione ni que GSA clasifique el tráfico. La evidencia de GSA se valida en Traffic logs después de ejecutar el agente.

## 4. Ejecutar el agente de demostración

En PowerShell, desde la raíz del repositorio, definir la configuración y ejecutar el script. El prompt seguro evita que la clave aparezca al escribirla:

```powershell
$env:AZURE_OPENAI_ENDPOINT = "https://NOMBRE.services.ai.azure.com/openai/v1/responses"
$env:AZURE_OPENAI_DEPLOYMENT = "NOMBRE_DEL_DESPLIEGUE"
$clave = Read-Host "Clave temporal de Foundry" -AsSecureString
$env:AZURE_OPENAI_API_KEY = [System.Net.NetworkCredential]::new("", $clave).Password
try {
    py -3 .\demo\agent.py
} finally {
    Remove-Item Env:AZURE_OPENAI_API_KEY -ErrorAction SilentlyContinue
    Remove-Variable clave -ErrorAction SilentlyContinue
}
```

La solicitud del agente pide al modelo analizar una señal sintética, invoca una función local que devuelve datos ficticios y solicita al modelo un resumen en español. La salida puede variar según el modelo. No se consultan sistemas reales ni se ejecutan acciones externas.

Para usar el chat interactivo, sustituir `py -3 .\demo\agent.py` por `py -3 .\demo\agentdemo2.py` en el bloque anterior. Se usan el mismo endpoint, clave y nombre de despliegue. Escribir preguntas en la terminal y `salir` para terminar; la conversación se conserva en memoria durante la sesión y se envía al modelo en los turnos posteriores. Usar solo datos ficticios. La herramienta opcional devuelve señales simuladas, no alertas reales de GSA. Cada turno puede generar solicitudes y costes.

El endpoint es un ejemplo: sustituirlo por el que muestra Foundry. Aunque termine en `/responses`, el script utiliza el mismo recurso con la ruta `/openai/v1/chat/completions`. Para `Test-NetConnection`, usar solo el nombre del servidor, sin `https://` ni rutas.

El agente realiza solicitudes HTTPS al endpoint de Foundry. Si la VM inspecciona TLS y Python devuelve un error de certificado, comprobar la confianza del certificado con el administrador de la VM y la [guía TLS](tls-inspection.md). **No desactivar la validación TLS ni instalar certificados de fuentes no aprobadas.**

## 5. Verificar el resultado y la evidencia

1. Registrar el usuario piloto, nombre de VM, FQDN y hora de ejecución; no registrar claves ni contenido sensible.
2. En **Global Secure Access > Monitor > Traffic logs**, buscar ese usuario, FQDN e intervalo. Revisar si la conexión se adquirió y el resultado de la transacción.
3. Comprobar por separado si la inspección TLS se aplicó al destino. Foundry puede responder aunque su conexión haya seguido otra ruta.
4. Si AI agent discovery está disponible, revisar **Global Secure Access > Agents > Discovered agents** por actividad no clasificada. Es posible que no aparezca ninguna señal, aunque la llamada sea satisfactoria y los Traffic logs muestren la conexión.

La actividad del modelo, el tráfico visible y una clasificación de agente son resultados distintos. Sin licencia y prerrequisitos de Defender for Endpoint, no se puede utilizar el inventario de Defender ni la identificación local por tipo de agente como evidencia de esta demo.

## 6. Limpieza y errores frecuentes

- La clave se elimina del entorno al terminar el script. Si la terminal se cerró antes de completar el bloque, cerrar la sesión de PowerShell y rotar la clave si pudo quedar expuesta.
- Eliminar únicamente recursos y despliegues de Foundry creados para la prueba cuando ya no se necesiten.
- **HTTP 401/403:** revisar la clave, permisos y restricciones de red.
- **Error de modelo:** comprobar el nombre del despliegue y que el modelo admite Chat Completions con llamadas a funciones.
- **Error TLS/conexión:** comprobar DNS, conectividad, confianza de certificados y configuración TLS; no omitir validaciones.
- **Foundry responde pero no hay registro de GSA:** revisar cliente, asignación del perfil, bypass de tráfico Microsoft y FQDN en Traffic logs.

## Referencias

- [Descripción y referencias del agente Foundry](foundry.md)
- [Configuración de GSA y registros de tráfico](gsa.md)
- [Activar TLS inspection](tls-inspection.md)
- [Chat Completions en Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/chatgpt)
- [Instalar GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/install-copilot-cli)
