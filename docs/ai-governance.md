# Uso y evaluación del asistente

Esta demo local se prueba con contenido sintético. Evita subir expedientes personales, datos financieros reales o archivos de terceros. Cada usuario autorizado puede recuperar texto de la misma biblioteca.

| Riesgo | Control implementado | Trabajo pendiente antes de producción |
| --- | --- | --- |
| Carga no autorizada | El servidor exige rol admin, incluso al llamar la API directamente | Identidad empresarial, aislamiento por organización y permisos por documento |
| Instrucciones incluidas en archivos | Se envían como datos separados de la instrucción del sistema | Evaluar entradas adversas, validar salidas y restringir herramientas futuras |
| Respuestas sin respaldo | Filtro léxico, abstención al no hallar coincidencias y extractos visibles | Evaluar fidelidad de las citas y precisión con un corpus representativo |
| Archivos incompletos | Validación previa y transacción por archivo | Deduplicación entre cargas, seguimiento de versiones y borrado selectivo |
| Datos persistentes | PostgreSQL y Ollama en volúmenes locales | Retención, copia de seguridad y recuperación probada |
| Dependencias | Auditoría de paquetes en CI y Trivy para las dos imágenes de aplicación | Actualizaciones periódicas y supervisión de servicios de terceros |
| Disponibilidad | Métricas HTTP, paneles y pruebas de fallos | Alertas, límites de concurrencia, cuotas y pruebas de carga |

El enrutador de especialistas cambia la instrucción inicial. No ejecuta acciones en otros sistemas. Las respuestas pueden ser incorrectas aunque se muestren fragmentos relacionados. Antes de tomar decisiones importantes contrasta el texto con la fuente y solicita revisión humana cuando proceda.

## Qué se mide

1. Recuperación léxica con cuatro consultas etiquetadas en inglés y controles de abstención en inglés y español.
2. Contratos de API, persistencia y navegación en Chromium con un modelo simulado en integración continua.
3. [Pruebas locales con Ollama](pruebas.md) para verificar el recorrido con modelos reales. Las cifras corresponden a un conjunto sintético pequeño. No representan una garantía de exactitud en otros dominios.

En una evaluación de mayor escala conviene separar la recuperación del documento correcto, la fidelidad de la respuesta, la exactitud de las citas y la tasa de abstenciones erróneas. Registra los modelos, su versión y el corpus junto con cada resultado.
