# Configuración de Global Secure Access para la demo

Esta guía prepara un piloto para observar tráfico agéntico desde una VM Windows y consultarlo en Global Secure Access. La demo puede realizarse **sin licencia de Microsoft Defender for Endpoint**: el recorrido se centra en los registros de tráfico y, si la preview lo detecta, en tráfico agéntico no clasificado. Sin Defender no se pretende identificar agentes locales conocidos por tipo ni mostrar el inventario de Defender. El [README](../README.md) presenta el escenario, la [guía del agente](vm-agent-setup.md) explica la preparación de la VM y la [guía TLS](tls-inspection.md) detalla la inspección.

> **Preview:** la detección de tráfico agéntico no clasificado puede cambiar y su aparición o clasificación no están garantizadas. Los requisitos de Defender aplican a la identificación por tipo de agente local; no son un requisito para consultar los registros de tráfico de GSA. Revisar los [requisitos oficiales vigentes](https://learn.microsoft.com/en-us/entra/global-secure-access/concept-ai-agent-discovery#prerequisites).

## 1. Prerrequisitos

- Tenant de Microsoft Entra incorporado a GSA, usuario y grupo piloto, y licencias de Microsoft Entra Internet Access y Entra ID P1 o P2 para el usuario.
- Rol **Global Secure Access Administrator** para configurar GSA y al menos **Global Secure Access Log Reader** para consultar los agentes. La asignación mediante acceso condicional requiere los permisos adecuados para administrar dicha directiva.
- VM Windows 11 unida o híbrida a Microsoft Entra. Según los requisitos actuales del cliente, los dispositivos solo registrados admiten Private Access, no el perfil Internet Access. Se necesitan permisos de administrador local para instalar el cliente.
- Cliente GSA Windows **2.34.222.0 o posterior**, perfil de reenvío **Internet Access** e inspección TLS habilitados.
- **No se requiere licencia de Defender for Endpoint para este escenario de visibilidad de red.** Sin embargo, la identificación por tipo de agente local requiere Defender for Endpoint Plan 2 y los [prerrequisitos de Defender](https://learn.microsoft.com/en-us/defender-endpoint/discover-local-ai-agents#prerequisites).
- Un recurso y modelo de Foundry compatibles con el [agente local de ejemplo](vm-agent-setup.md). El agente genera actividad para la demo, pero su clasificación como tráfico agéntico no está garantizada.

Los mínimos de versión de cliente y plataforma de Defender solo son necesarios para la identificación por tipo de agente local. Utilizar datos sintéticos y no aplicar el piloto a producción.

## 2. Activar el perfil de Internet Access

1. En el [centro de administración de Microsoft Entra](https://entra.microsoft.com), crear o seleccionar un grupo con el usuario de prueba.
2. Ir a **Global Secure Access > Connect > Traffic forwarding** y habilitar el perfil **Internet Access**. Asignar el grupo piloto al perfil siguiendo la [guía de asignación](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-manage-users-groups-assignment).
3. Revisar las reglas de adquisición y bypass existentes. El perfil predeterminado adquiere tráfico web TCP 80/443 sujeto a excepciones; el tráfico Microsoft puede seguir el perfil Microsoft en lugar de Internet Access.
4. En **Global Secure Access > Connect > Client download**, descargar e instalar el [cliente para Windows](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-install-windows-client). Iniciar sesión con el usuario piloto y comprobar que el cliente está conectado.

No modificar reglas globales ni desactivar perfiles o bypasses existentes sin evaluar antes el impacto. Registrar las asignaciones y los cambios realizados.

## 3. Configurar la inspección TLS

La inspección TLS descifra y vuelve a cifrar tráfico elegible, por lo que puede exponer contenido y afectar conexiones. Aplicar la configuración únicamente al grupo piloto, conservar las exclusiones existentes y seguir la política de privacidad de la organización. No es necesario crear reglas de bypass para la demo.

Seguir la guía dedicada [Activar TLS inspection paso a paso](tls-inspection.md), que cubre certificado, política, perfil, asignación al piloto, confianza de la VM y verificación.

La asignación del perfil mediante acceso condicional puede tardar hasta una hora. No desactivar la validación TLS de ninguna aplicación para forzar la demo.

Para añadir opcionalmente protección frente a inyección de prompts al mismo perfil piloto, seguir [Configurar una prompt policy](prompt-policy.md). Esta política es independiente de la detección de agentes.

## 4. Generar y comprobar el tráfico

1. Preparar la VM y ejecutar el agente de Foundry siguiendo [Configurar el agente en la VM](vm-agent-setup.md). Anotar la hora y el FQDN del endpoint.
2. En **Global Secure Access > Monitor > Traffic logs**, buscar por usuario, hora y destino. Verificar que GSA ha adquirido el tráfico y comprobar por separado si la inspección TLS se aplica al destino concreto.
3. Si la preview de AI agent discovery está disponible, revisar **Global Secure Access > Agents > Discovered agents** para buscar tráfico agéntico no clasificado.
4. Si el destino de Foundry no aparece o no se inspecciona, revisar asignaciones, conexión del cliente y bypasses. El tráfico Microsoft puede quedar fuera de Internet Access; una respuesta correcta de Foundry no confirma su paso por GSA.

Un destino alternativo requeriría adaptar el agente y validar su ruta. No asumir que estará disponible o que generará una detección.

## 5. Investigar el tráfico y la detección opcional

1. En **Global Secure Access > Monitor > Traffic logs**, filtrar por el usuario piloto y el intervalo de la ejecución. Identificar el destino y revisar acción, bytes y transacciones disponibles.
2. Si la preview de AI agent discovery está habilitada, ir a **Global Secure Access > Agents > Discovered agents**, seleccionar el intervalo temporal y actualizar la vista.
3. Buscar tráfico agéntico no clasificado. Si aparece, abrir **Users**, **Devices** y **Destinations** para contrastar usuario, dispositivo y FQDN; seleccionar **Transactions** para consultar registros filtrados.

Sin licencia de Defender for Endpoint, no utilizar la identificación por tipo de agente local ni el inventario de agentes de Defender como resultado de esta demo. La detección en GSA puede tardar o no aparecer; que el agente funcione y sus solicitudes estén en Traffic logs no implica que la preview las clasifique como actividad agéntica.

## 6. Diagnóstico y limpieza

- **El agente no aparece como tipo conocido:** la identificación por tipo requiere licencia y prerrequisitos de Defender for Endpoint. Sin ellos, usar Traffic logs como evidencia y tratar la clasificación de tráfico agéntico no clasificado en GSA como opcional.
- **Foundry responde pero no hay tráfico en GSA:** revisar la asignación del perfil, la conexión del cliente y las reglas de bypass, en particular las del tráfico Microsoft.
- **Hay tráfico pero no hay clasificación:** comprobar que el destino es elegible y que TLS se inspecciona; la clasificación de tráfico no conocido sigue siendo experimental.

Al finalizar, retirar únicamente los objetos y asignaciones creados para la prueba: directiva de acceso condicional, perfil, política y confianza de certificado. Revisar las dependencias antes de retirar un certificado administrado o compartido; conservar las configuraciones y licencias preexistentes.

## Referencias

- [AI agent discovery en GSA](https://learn.microsoft.com/en-us/entra/global-secure-access/concept-ai-agent-discovery)
- [Perfil de Internet Access](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-manage-internet-access-profile)
- [Inspección TLS](https://learn.microsoft.com/en-us/entra/global-secure-access/tutorial-internet-access-tls-inspection)
- [Registros de tráfico](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-view-traffic-logs)
- [Activar la inspección TLS paso a paso](tls-inspection.md)
- [Configurar una prompt policy](prompt-policy.md)
- [Configurar el agente en la VM](vm-agent-setup.md)
