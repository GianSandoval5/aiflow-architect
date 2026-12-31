# Evidencias de AIFlow Architect

**31 de diciembre de 2026** · [Código probado a528be4](https://github.com/GianSandoval5/aiflow-architect/tree/a528be4b8e49add41477db527c6578dcd654afd1) · [Ejecución completa en GitHub Actions](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52932740563) · [Volver al README](../README.md)

La verificación cubrió dos entornos. GitHub Actions ejecutó el sistema con PostgreSQL, pgvector, Chromium y un [simulador del modelo](../tests/model_stub.py). En local se probó la generación con Ollama en CPU, el backend, la web compilada y una base independiente. Las capturas de esta página corresponden a la segunda prueba.

## Integración continua

Los seis trabajos terminaron correctamente. La [versión inicial](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52917552998/job/163829624047) aprobó 10 pruebas y cubrió el 55 % de las sentencias del backend. El resultado actualizado corresponde a 271 de 287 sentencias. Esta cobertura excluye la web, las plantillas y la calidad de las respuestas.

| Registro de GitHub | Resultado observado |
| --- | --- |
| [Backend](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52932740563/job/163879291507) | 44 aprobadas, 94,43 % de cobertura, mínimo exigido del 90 %. pip-audit sin vulnerabilidades conocidas |
| [Frontend](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52932740563/job/163879291667) | Instalación con npm ci, compilación de Next.js y auditoría de npm aprobadas |
| [Infraestructura](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52932740563/job/163879291102) | Terraform fmt y validate, Helm lint y renderizado con y sin autoescalado, dos configuraciones de Compose |
| [Integración](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52932740563/job/163879596355) | API, navegador, reversión de escrituras, tráfico documental en Prometheus y tres paneles en Grafana |
| [Imagen del backend](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52932740563/job/163879596385) | Compilación y Trivy aprobados para severidades HIGH y CRITICAL |
| [Imagen del frontend](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52932740563/job/163879596473) | Compilación y Trivy aprobados con las mismas severidades |

Reportes descargables en GitHub mientras dure su retención, con inicio de sesión si se solicita.

- [backend-coverage](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52932740563/artifacts/18317285693) contiene `junit.xml` y `coverage.xml`.
- [browser-model-stub](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52932740563/artifacts/18317120951) contiene las capturas de Chromium con el simulador.

Hay un aviso de obsolescencia en el cliente de pruebas de Starlette por el uso de httpx. La suite terminó sin fallos. El trabajo de Chromium usa Ubuntu 24.04 para mantener la compatibilidad con Playwright 1.56.0. Los cambios exclusivos en Markdown y capturas no disparan otra ejecución en `main`.

## Regresiones comprobadas

| Caso | Comportamiento verificado |
| --- | --- |
| Documento de 1 800 caracteres | Produce un único fragmento y evita repetir el final |
| Consulta que solo comparte palabras como «la» o «de» | Se descartan esas coincidencias antes de decidir si hay fuentes |
| Segundo vector con dimensión incorrecta | PostgreSQL revierte también la primera fila |
| Fallo al generar el segundo lote de vectores | HTTP 503 y cero filas parciales. Tras corregir la entrada, HTTP 201 y 17 fragmentos |
| Acceso sin token o escritura como analista | La API devuelve 401 y 403 respectivamente |
| Cambio de administrador a analista | La consulta y el resultado anterior se limpian. El control de carga queda oculto |

Código de verificación en [pruebas del backend](../backend/tests), [contrato HTTP](../tests/smoke.py), [transacciones en pgvector](../tests/atomic.py) y [monitorización](../tests/monitoring.py).

## Evaluación con Ollama

Se indexaron 14 documentos sintéticos como administrador en una biblioteca vacía. Un analista ejecutó 8 preguntas del [conjunto de evaluación](../tests/evaluate.py). Se usaron `llama3.2` (ID `a80c4f17acd5`) y `nomic-embed-text` (ID `0a109f422b47`). El modelo de generación usó temperatura cero en modo documental.

| Pregunta resumida | ID recuperado sin el prefijo de ejecución | Dato observado | Cita |
| --- | --- | --- | --- |
| ¿Qué usa el equipo para publicar eventos? | colas | Kafka | [1] |
| ¿En qué ciudad está la sede de logística? | sedes | Piura | [1] |
| ¿Cuántos días se conservan los comprobantes? | archivos | 32 días | [1] |
| ¿En qué formato se envían las facturas? | facturas | XML | [1] |
| ¿Cuál es el código de seguimiento? | codigo | ZAFIRO | [1] |
| ¿A qué hora concilia Caja los saldos? | caja | 17:45 | [1] |
| ¿Cuál es la capital de Francia? | Ninguno | Sin evidencia | — |
| ¿Cómo preparar empanadas? | Ninguno | Sin evidencia | — |

Salida de la ejecución local

```text
Recall@3 6/6, expected value without common refusals 6/6, abstained 2/2, cited 6/6
```

Cada pregunta con respuesta tiene un documento relevante. El script comprueba su presencia entre los tres primeros resultados, busca el valor esperado y descarta frases comunes de rechazo. Cuenta aparte si aparece el número de la fuente esperada. La abstención se mide por una lista de fuentes vacía. El modelo no interviene en la generación de la respuesta cuando no hay coincidencias.

El mismo conjunto sirvió para ajustar las instrucciones. En una ejecución previa dos respuestas incluían el dato y a la vez afirmaban que faltaba información. El resultado final sirve como prueba de regresión. No mide exactitud general ni fidelidad semántica. Por ejemplo, la respuesta sobre XML omitió que la fuente hablaba de facturas **de proveedores**.

## Recorrido en el navegador

[Playwright](../tests/browser.py) verificó el rechazo de una clave incorrecta, el acceso de ambos roles, la carga del [manual de Nébula](examples/operaciones.txt), la respuesta con fuente, el cierre de sesión, una consulta sin evidencia y las rutas de especialista y chat. Comprobó que la página no desbordara el ancho en las capturas. La vista móvil se probó en Chromium con un área de 390 × 844 píxeles.

![Consulta sobre la hora de conciliación y texto de respaldo](img/consulta.png)

<details>
<summary>Ver la consulta en pantalla móvil</summary>

<img src="img/movil.png" width="390" alt="AIFlow en vista móvil con la fuente documental">

</details>

<details>
<summary>Ver el especialista en arquitectura</summary>

![Respuesta del especialista sobre colas de mensajes](img/especialista.png)

</details>

La [prueba directa de API con Ollama](../tests/real_model.py) comprobó también el ID del primer fragmento, la hora 18:30 y la selección de cada una de las tres especialidades. El horario de Nébula pertenece a una prueba independiente de la de Caja.

## Cómo repetir las pruebas

### Backend y navegador

En una terminal nueva, desde la raíz del repositorio, usa Python 3.12. Los comandos siguientes están preparados para macOS o Linux.

```sh
python3 -m venv backend/.venv
source backend/.venv/bin/activate
python -m pip install -r backend/requirements.txt pytest-cov playwright==1.56.0
python -m playwright install --only-shell chromium
(cd backend && python -m pytest --cov=app --cov-report=term-missing --cov-report=xml --cov-fail-under=90 --junitxml=junit.xml)
```

Para ejecutar los seis trabajos usa **Actions → AIFlow CI → Run workflow** en GitHub. El [flujo completo](../.github/workflows/ci.yml) contiene los comandos, las versiones y los pasos de limpieza. La configuración de integración usa credenciales de prueba y `!override` de Compose 2.24.4 o posterior. Úsala únicamente en un entorno desechable.

### Modelos locales

En la misma terminal y desde la raíz, prepara `.env` con [la guía de inicio](../README.md#puesta-en-marcha). Si la instancia habitual está en ejecución, detenla con `docker compose down` para liberar los puertos. Usa un nombre de proyecto nuevo por ejecución. Este ejemplo separa los volúmenes de la demo habitual.

```sh
proyecto="aiflow-eval-$(date +%s)"
docker compose -p "$proyecto" up -d --build api web
docker compose -p "$proyecto" exec ollama ollama pull llama3.2
docker compose -p "$proyecto" exec ollama ollama pull nomic-embed-text
docker compose -p "$proyecto" exec ollama ollama list
docker compose -p "$proyecto" exec -T api python - --disposable < tests/evaluate.py
docker compose -p "$proyecto" down
```

Para reproducir la captura con una biblioteca vacía, inicia otro proyecto en la misma terminal. Este bloque lee las claves hexadecimales generadas por `scripts/setup.py` sin imprimirlas y guarda las imágenes en `test-results/`.

```sh
proyecto="aiflow-browser-$(date +%s)"
docker compose -p "$proyecto" up -d --build api web
docker compose -p "$proyecto" exec ollama ollama pull llama3.2
docker compose -p "$proyecto" exec ollama ollama pull nomic-embed-text
export AIFLOW_ADMIN_PASSWORD="$(sed -n 's/^AIFLOW_ADMIN_PASSWORD=//p' .env)"
export AIFLOW_ANALYST_PASSWORD="$(sed -n 's/^AIFLOW_ANALYST_PASSWORD=//p' .env)"
REAL_MODEL=1 python tests/browser.py
python tests/real_model.py
unset AIFLOW_ADMIN_PASSWORD AIFLOW_ANALYST_PASSWORD
docker compose -p "$proyecto" down
```

La prueba de API vuelve a cargar el manual con otro ID. Para reproducirla de forma aislada, ejecútala en lugar de la prueba de navegador en una instancia limpia. Cada proyecto conserva sus volúmenes al detenerse. Si deseas borrar únicamente los datos de prueba, verifica el nombre del proyecto desechable antes de usar `docker compose -p "$proyecto" down -v`. Los identificadores de los modelos pueden cambiar al descargar nuevas versiones.
