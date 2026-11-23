### Compatibilidad del contrato de la API

La versión de la API se ha actualizado de `1.0.0` a `1.1.0`, manteniendo los endpoints públicos existentes.

Se ha añadido el campo `served_at` para indicar cuándo se ha generado la respuesta, sin eliminar los campos anteriores.

También se ha incorporado un contrato de salida tipado que evita exponer información interna como `raw_score`.

Los errores se devuelven con una estructura uniforme, utilizando `error.code` y `request_id`.

La documentación OpenAPI describe los endpoints, las validaciones, las respuestas de error y los ejemplos de petición.

Eliminar o renombrar campos públicos, cambiar sus tipos o modificar las rutas existentes podría romper la compatibilidad con clientes anteriores.

Estos cambios incompatibles requerirían una nueva versión mayor de la API, siguiendo el versionado semántico.