# AIFlow Architect

[![AIFlow CI](https://github.com/GianSandoval5/aiflow-architect/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/GianSandoval5/aiflow-architect/actions/workflows/ci.yml)

**Asistente documental en español con modelos locales.** Sube un PDF o TXT, haz una pregunta y contrasta la respuesta con los fragmentos que recuperó el sistema. También puedes conversar con Llama o elegir un especialista en arquitectura, seguridad o investigación.

[Pruebas y resultados](docs/pruebas.md) · [Arquitectura](docs/architecture.md) · [Uso y riesgos](docs/ai-governance.md) · [Vista móvil](docs/img/movil.png) · [Especialistas](docs/img/especialista.png)

## Demo de conciliación de pagos

**¿A qué hora se concilian los pagos de Nébula?** El [manual ficticio](docs/examples/operaciones.txt) indica las **18:30, hora de Lima**. La captura muestra la consulta con Ollama, la respuesta y el fragmento que permite comprobar el horario.

![Consulta documental de Nébula con la respuesta y la fuente recuperada](docs/img/consulta.png)

## Resultados verificados

| Comprobación | Resultado | Evidencia |
| --- | --- | --- |
| Backend con pytest | De 10 a **44 pruebas aprobadas**. Cobertura de sentencias del 55 % al **94,43 %** | [Antes](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52917552998/job/163829624047) · [Después](https://github.com/GianSandoval5/aiflow-architect/actions/runs/52932740563/job/163879291507) |
| Recuperación con Ollama y pgvector | Fuente esperada en 6 de 6 consultas. Dos consultas ajenas al material quedaron sin fuentes | [14 documentos y 8 preguntas](docs/pruebas.md#evaluación-con-ollama) |
| Fallos durante la carga | Cero filas parciales al fallar el segundo lote. Se guardaron 17 fragmentos al reintentar | [Prueba de transacción](tests/atomic.py) |
| Interfaz en Chromium | Acceso, carga, consulta, fuentes, cierre de sesión y permisos en dos tamaños de pantalla | [Capturas y flujo](docs/pruebas.md#recorrido-en-el-navegador) |

GitHub Actions usa un simulador determinista para comprobar la integración. La evaluación de respuestas se hizo por separado con modelos locales y ejemplos sintéticos. El conjunto es pequeño y se utilizó para ajustar las instrucciones del modelo.

## Puesta en marcha

Necesitas Git, Python 3 y Docker con Compose v2. Reserva espacio para las imágenes y los modelos. Las descargas de los dos modelos sumaron aproximadamente 2,3 GB en esta prueba.

**Terminal nueva, desde tu carpeta de proyectos**

```sh
git clone https://github.com/GianSandoval5/aiflow-architect.git
cd aiflow-architect
python3 scripts/setup.py
```

El script genera credenciales aleatorias y conserva cualquier `.env` existente. Si actualizas una instalación anterior, revisa [la plantilla](.env.example). Configura `GRAFANA_PASSWORD`, un `JWT_SECRET` de al menos 32 caracteres y contraseñas distintas para las dos cuentas. Mantén el archivo en privado.

**Misma terminal, en la raíz del repositorio**

```sh
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2
docker compose exec ollama ollama pull nomic-embed-text
```

1. Abre [AIFlow](http://localhost:3000) e ingresa como `admin` con el valor de `AIFLOW_ADMIN_PASSWORD` de tu `.env`.
2. En **Documentos**, carga [operaciones.txt](docs/examples/operaciones.txt). Espera la confirmación de que se indexó un fragmento.
3. Pregunta «¿A qué hora se concilian los pagos de Nébula? Responde en formato de 24 horas». Compara la hora con el extracto.
4. Cierra la sesión e ingresa como `analyst` con `AIFLOW_ANALYST_PASSWORD`. Puedes consultar la biblioteca. Solo `admin` puede cargar documentos.
5. Con ese único archivo, pregunta «¿Cuál es la capital de Francia?» en **Documentos**. El resultado esperado es «No encontré evidencia relevante en los documentos».

Para detener los servicios usa `docker compose down`. Para volver a iniciar las imágenes ya construidas, ejecuta `docker compose up -d --no-build` desde la raíz. La opción `down -v` elimina los volúmenes de la base y de los modelos.

## Cómo funciona

```mermaid
flowchart TD
  UI["Next.js · React · TypeScript"] --> API["FastAPI · JWT y roles"]
  API --> D["Carga de PDF o TXT"]
  API --> Q["Consulta documental"]
  D --> E["Embeddings con nomic-embed-text"]
  E --> DB[("PostgreSQL · pgvector")]
  Q --> DB
  DB --> R["Hasta 12 candidatos y selección léxica"]
  R -->|Hasta 3 fragmentos| L["Ollama · Llama 3.2"]
  R -->|Sin coincidencias| N["Respuesta sin fuentes"]
  API --> C["Chat y especialistas"]
  C --> L
```

El flujo de recuperación aumentada (RAG) combina similitud vectorial con coincidencia de palabras. Los fragmentos muestran un identificador, un extracto y una puntuación léxica. La puntuación mide coincidencia de términos, no la probabilidad de que la respuesta sea correcta. Los especialistas usan instrucciones diferentes y no ejecutan acciones externas.

## Servicios y API

| Servicio local | Para qué sirve |
| --- | --- |
| [Aplicación](http://localhost:3000) | Chat, documentos y especialistas |
| [Swagger](http://localhost:8000/docs) | Esquemas y solicitudes interactivas |
| [Estado de la API](http://localhost:8000/health) | Confirma que el proceso responde. Comprueba los modelos con la demo |
| [Métricas](http://localhost:8000/metrics) y [Prometheus](http://localhost:9090) | Tráfico y tiempos por ruta HTTP |
| [Grafana](http://localhost:3001/d/aiflow-api) | Tráfico, latencia p95 y errores 5xx. Usuario `admin` y clave `GRAFANA_PASSWORD` |

Las rutas siguientes usan `POST` bajo `/api/v1`. Después del inicio de sesión, envía el token en `Authorization: Bearer <token>`.

| Ruta | Acceso | Función |
| --- | --- | --- |
| `/auth/login` | Público | Entrega un JWT con una hora de vigencia |
| `/documents` y `/documents/upload` | Admin | Indexar texto con ID o cargar un archivo de hasta 5 MiB |
| `/knowledge/query` | Ambos roles | Consultar la biblioteca persistente |
| `/rag/query` | Ambos roles | Consultar textos incluidos en la solicitud |
| `/chat` y `/agents/run` | Ambos roles | Conversar o seleccionar una especialidad |

## Operación y alcance

[GitHub Actions](.github/workflows/ci.yml) comprueba el backend, compila la web, audita dependencias, escanea las dos imágenes con Trivy y valida la infraestructura. La [publicación en GHCR](.github/workflows/publish.yml) se inicia manualmente.

La demo comparte una biblioteca entre usuarios. Utiliza material ficticio y mantén los servicios en local. Quedan pendientes el aislamiento por organización, el OCR para documentos escaneados y una evaluación con datos independientes. Las plantillas de [Terraform para Azure](infra/terraform/README.md) y [Helm para Kubernetes](infra/helm/README.md) se validaron sin desplegar recursos.

## Autor

**Gian Sandoval** · Software Architect

[GitHub](https://github.com/GianSandoval5) · [LinkedIn](https://www.linkedin.com/in/giansandoval/) · [Web](https://giansandoval.com)
