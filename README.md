# Demo de AI agent discovery con Global Secure Access

**[Abrir el artículo web de la demo](https://jorgeperona.github.io/GSA-AI-AgentDiscoverty/)**

![Un agente local conectado a un servicio de IA mediante una puerta de enlace de seguridad](assets/gsa-agent-discovery.png)

Esta demo muestra cómo investigar el tráfico de un agente de IA local mediante Microsoft Entra Global Secure Access (GSA), sin requerir una licencia de Microsoft Defender for Endpoint. El escenario utiliza una VM Windows 11 y un agente personalizado que llama a GPT-4o en Microsoft Foundry.

El objetivo es relacionar el tráfico observado con el usuario, el dispositivo, los destinos y las transacciones de red. AI agent discovery y, en particular, la detección de tráfico agéntico no clasificado están en **preview**. Sin Defender for Endpoint, esta demo no pretende mostrar la identificación de un agente local conocido por nombre ni su inventario en Defender.

## Contenido de la demo

1. Preparar un usuario y una VM Windows 11 de prueba.
2. Configurar el perfil de Internet Access y la inspección TLS para el grupo piloto.
3. Generar actividad con el [agente local de ejemplo](demo/agent.py), que envía una solicitud sintética a Foundry.
4. Investigar el tráfico en los registros de GSA y, si la preview lo clasifica, en la vista de agentes descubiertos.

## Guías

- [Configurar GSA y revisar los agentes detectados](doc/gsa.md).
- [Activar la inspección TLS paso a paso](doc/tls-inspection.md).
- [Configurar una prompt policy para el piloto](doc/prompt-policy.md).
- [Configurar y ejecutar el agente en la VM](doc/vm-agent-setup.md).
- [Descripción del escenario y referencias de Foundry](doc/foundry.md).

El artículo incluye un espacio reservado para un vídeo centrado en la configuración de GSA y la detección. La preparación de la VM y el despliegue de los agentes quedan fuera del vídeo.

## Seguridad y alcance

Usar únicamente datos sintéticos y limitar el piloto a usuarios y dispositivos de prueba. La inspección TLS puede exponer contenido y afectar conexiones, por lo que se deben revisar las exclusiones y documentar los cambios para revertirlos.

Una respuesta del modelo no demuestra por sí sola que GSA haya adquirido, inspeccionado o clasificado el tráfico. Verificar cada etapa por separado. La detección no clasificada es una capacidad en preview y su aparición no está garantizada.
