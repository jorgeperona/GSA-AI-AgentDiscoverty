# Activar TLS inspection para la demo

Esta guía activa la inspección TLS de Global Secure Access (GSA) para un grupo piloto y verifica la confianza del certificado en una VM Windows 11. Se puede seguir sin licencia de Microsoft Defender for Endpoint; la licencia no es requisito para inspeccionar tráfico de Internet Access.

La inspección TLS descifra y vuelve a cifrar tráfico elegible y puede exponer contenido. Se debe limitar a un entorno de prueba, conservar las exclusiones y revisar la política de privacidad de la organización. El [artículo web](https://jorgeperona.github.io/GSA-AI-AgentDiscoverty/#preparacion) resume la preparación del entorno. Para el contexto y la verificación de tráfico, consultar [Configurar GSA](gsa.md) y [Configurar el agente en la VM](vm-agent-setup.md).

## Prerrequisitos

- Tenant incorporado a GSA y licencia aplicable de Microsoft Entra Internet Access para los usuarios piloto.
- Rol de administrador de Global Secure Access para administrar certificados, políticas y perfiles.
- Permisos adecuados para crear una directiva de acceso condicional.
- Grupo de prueba con un usuario y VM Windows 11 unida o híbrida a Microsoft Entra.
- Cliente GSA conectado y perfil de Internet Access habilitado para el grupo, tal como se explica en [Configurar GSA](gsa.md#2-activar-el-perfil-de-internet-access).

## 1. Crear y activar el certificado raíz

1. Iniciar sesión en el [centro de administración de Microsoft Entra](https://entra.microsoft.com) con el rol de administrador de GSA.
2. Ir a **Global Secure Access > Secure > TLS inspection policies > TLS inspection settings**.
3. Seleccionar **Create certificate** y después **Microsoft-managed**.
4. Crear el certificado. En el menú de acciones del certificado, elegir **Enable** y confirmar que su estado sea **Active**.
5. En el menú de acciones del mismo certificado, descargar el certificado raíz y custodiarlo como material de confianza del piloto. No compartirlo fuera del entorno.

Si el tenant ya tiene un certificado de inspección, verificar su estado y uso antes de crear otro. No deshabilitar, sustituir ni eliminar certificados compartidos.

## 2. Crear la política de inspección

1. En **Global Secure Access > Secure > TLS inspection policies**, seleccionar **Create policy**.
2. Asignar un nombre identificable para la demo, por ejemplo `Demo-GSA-TLS-Pilot`.
3. Seleccionar la acción predeterminada **Inspect**.
4. Seleccionar **Next** y, en **Rules**, elegir **Add rule**.
5. Crear una regla para el servicio Foundry con acción **Inspect** y destino **FQDN** `*.services.ai.azure.com` (el comodín solicitado para `services.ai.azure.com`). Si el portal no acepta el comodín, utilizar el FQDN exacto del recurso Foundry, sin `https://` ni rutas.
6. Guardar la regla, seleccionar **Next** y finalizar con **Submit**.

Según la documentación de Microsoft, GSA añade dos reglas de bypass por defecto al crear la política: una para destinos incompatibles y otra para categorías sensibles. Se pueden consultar después de crearla en **Edit > Rules**. Además de la regla de Foundry, no es necesario añadir otras reglas para la demo. Si los bypasses no aparecen en el portal, revisar el alcance de la inspección antes de activar la política.

Con **Default action: Inspect**, el tráfico elegible ya se inspecciona por defecto, salvo las exclusiones aplicables; la regla de Foundry hace explícito el destino de la demo y no garantiza que prevalezca sobre un bypass. Limitar el piloto a usuarios y dispositivos de prueba y evitar el acceso a contenido sensible: la inspección puede exponerlo. No modificar exclusiones compartidas para forzar la demo.

Una política TLS no determina qué tráfico se adquiere: si el destino de Foundry queda excluido del perfil Internet Access o usa una ruta privada, no se inspeccionará mediante ese perfil.

## 3. Enlazar la política a un perfil de seguridad

1. Ir a **Global Secure Access > Secure > Security profiles**.
2. Crear un perfil nuevo con un nombre que identifique el piloto.
3. En las políticas vinculadas, seleccionar **Existing TLS inspection policies** y agregar la política creada en el paso anterior.
4. Crear el perfil y confirmar que la política TLS aparece vinculada.

## 4. Asignar el perfil solo al grupo piloto

1. Ir a **Entra ID > Conditional Access** y crear una directiva nueva.
2. En **Users or agents**, seleccionar exclusivamente el grupo piloto y excluir las cuentas de emergencia según la práctica de la organización.
3. En **Target resources**, seleccionar **All internet resources with Global Secure Access**.
4. En **Session**, seleccionar **Use Global Secure Access security profile** y elegir el perfil de seguridad piloto.
5. Revisar el ámbito y el impacto de la directiva, establecer **Enable policy** en **On** solo cuando se haya validado, y crearla.

La directiva puede tardar hasta una hora en surtir efecto. Evitar asignarla a todos los usuarios del tenant para esta demostración.

## 5. Confiar en la raíz y comprobar la inspección

1. Copiar el certificado raíz descargado a la VM piloto mediante un canal aprobado.
2. En Windows, abrir **Manage user certificates** para el usuario piloto.
3. Importar la raíz en **Trusted Root Certification Authorities > Certificates** y confirmar que la importación corresponde a la VM y al usuario de prueba.
4. Con el cliente GSA conectado, abrir un sitio HTTPS **no Microsoft** que no esté excluido por bypass.
5. En el navegador, consultar los detalles del certificado TLS y confirmar que la cadena está firmada por el certificado intermediario de Microsoft Global Secure Access.
6. Ejecutar el agente de la [guía de VM](vm-agent-setup.md). Confirmar que Python puede establecer la conexión HTTPS al modelo sin errores de confianza. La confianza del navegador no siempre prueba la confianza de todas las aplicaciones.
7. En **Global Secure Access > Monitor > Traffic logs**, buscar el usuario, el FQDN y el intervalo de prueba. Comprobar la adquisición del tráfico por separado de la inspección TLS. Para tráfico adquirido, revisar los campos TLS disponibles: **TlsAction** (`Intercepted` o `Bypassed`), **TlsStatus** y **TlsPolicyName**. Una conexión satisfactoria no demuestra por sí sola que se haya inspeccionado.

El tráfico Microsoft puede usar un perfil distinto y no aparecer como tráfico de Internet Access. El anclaje de certificados, mTLS y destinos excluidos también pueden impedir la inspección. No desactivar la validación de certificados para forzar una conexión.

## 6. Reversión del piloto

1. Deshabilitar o retirar la directiva de acceso condicional creada para el grupo piloto.
2. Desasignar el perfil de seguridad del piloto y retirar la política TLS del perfil piloto creado para la demo.
3. Quitar el certificado raíz de la VM piloto solo si fue instalado exclusivamente para esta prueba.
4. Eliminar el perfil, la política y el certificado solo si se crearon para el piloto, no tienen dependencias y no son compartidos.
5. Mantener intactas las directivas, perfiles, exclusiones y certificados preexistentes.

## Referencias oficiales

- [Tutorial de TLS inspection para Global Secure Access](https://learn.microsoft.com/en-us/entra/global-secure-access/tutorial-internet-access-tls-inspection)
- [Configurar políticas y reglas de TLS inspection](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-transport-layer-security)
- [Conceptos de TLS inspection](https://learn.microsoft.com/en-us/entra/global-secure-access/concept-transport-layer-security)
- [Perfil de Internet Access](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-manage-internet-access-profile)
- [Registros de tráfico de GSA](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-view-traffic-logs)
