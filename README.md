# AI agent discovery con Global Secure Access

Artículo web y agente local de demostración para explorar AI agent discovery en Microsoft Entra Global Secure Access.

## Ver el artículo

Abre `index.html` en el navegador o ejecuta en la raíz:

```bash
python3 -m http.server 8000
```

Visita `http://localhost:8000/`. El sitio es estático y no requiere compilación.
El selector de la cabecera permite elegir entre tema claro y oscuro; inicialmente utiliza la preferencia del sistema y recuerda la elección en el navegador.

## Publicar en GitHub Pages

1. Integra los archivos en la rama que quieras publicar.
2. En **Settings > Pages**, selecciona **Deploy from a branch** y elige esa rama y la carpeta **/(root)**.
3. Guarda los cambios y espera a que GitHub muestre la dirección publicada. También puedes usar un flujo de publicación de Pages ya existente.

La publicación y la configuración del repositorio son acciones independientes de estos archivos. El espacio de vídeo en `index.html` es un marcador: sustitúyelo por el enlace o reproductor cuando hayas grabado y publicado el vídeo.

## Agente de prueba

El agente está en [`demo/agent.py`](demo/agent.py) y solo necesita Python 3.10 o posterior. El artículo contiene la preparación de Foundry, las instrucciones para Windows, el guion, las limitaciones y la limpieza. Usa exclusivamente datos sintéticos.

Para ejecutar las pruebas locales:

```bash
python3 -m unittest discover -s tests -v
```

La ejecución de las pruebas no valida los servicios de Azure ni confirma que GSA detecte el agente.
