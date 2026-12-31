# Arquitectura de AIFlow

El proyecto funciona en una máquina de desarrollo. Dos perfiles comparten una biblioteca. El administrador puede cargar información y el analista puede consultarla. Ambos pueden conversar con el modelo o elegir una especialidad.

## Contenedores

```mermaid
flowchart TD
  U["Navegador"] --> W["Next.js · 3000"]
  W -->|"/api/v1"| A["FastAPI · 8000"]
  A -->|Chat y especialistas| O["Ollama"]
  A --> R["Recuperación documental"]
  R -->|Embeddings| O
  R -->|Vectores y texto| P[("PostgreSQL + pgvector")]
  M["Prometheus"] -->|"/metrics"| A
  G["Grafana"] --> M
```

Next.js reenvía las rutas de API al servicio interno api. En un desarrollo sin Compose establece API_URL antes de compilar Next. El inicio de sesión devuelve un JWT de una hora que la interfaz mantiene en memoria. Cerrar la sesión desmonta el espacio de trabajo. Recargar la página solicita autenticación otra vez. La API no mantiene una lista de revocación.

## Flujo de una consulta documental

```mermaid
sequenceDiagram
  participant U as Usuario
  participant A as FastAPI
  participant P as pgvector
  participant O as Ollama
  U->>A: Pregunta y token
  A->>O: Vector de la pregunta
  O-->>A: 768 dimensiones
  A->>P: Distancia coseno
  P-->>A: Hasta 12 candidatos
  A->>A: Reordenación léxica
  alt Hay coincidencias
    A->>O: Pregunta y hasta 3 fragmentos
    O-->>A: Respuesta
    A-->>U: Respuesta, ID, extractos y puntuaciones
  else Sin evidencia
    A-->>U: Mensaje y lista vacía
  end
```

El chat libre usa únicamente el mensaje actual. Los especialistas eligen una instrucción de sistema entre arquitectura, seguridad defensiva e investigación. Cada solicitud se resuelve por separado. El modo documental usa el flujo anterior. La ruta rag/query permite probar la parte léxica pasando los documentos en la propia solicitud.

## Decisiones y límites

| Decisión | Consecuencia |
| --- | --- |
| Ollama local y modelos descargables | No hacen falta claves comerciales. El tiempo de respuesta y los recursos requeridos varían según el equipo. |
| Archivos PDF/TXT de hasta 5 MiB | Se extraen hasta 100 páginas y se admiten hasta 160 200 caracteres y 100 fragmentos. Los PDF escaneados requieren OCR externo. |
| Bloques de 1 800 caracteres con 200 de solapamiento | Se conserva contexto en los bordes. Al alcanzar el final del texto se detiene el recorrido para evitar un bloque redundante. |
| Embeddings en lotes de hasta 16 | Se validan dimensión, cantidad y valores antes de escribir. Un fallo del proveedor evita abrir una escritura parcial. |
| Una transacción por archivo | Una excepción de PostgreSQL revierte el conjunto. Volver a subir un archivo validado genera un identificador nuevo. La ruta JSON permite actualizar un ID conocido. |
| Distancia vectorial seguida de coseno léxico | El servidor reduce el texto enviado al modelo y puede abstenerse. Sin palabras en común puede perder sinónimos. La puntuación refleja coincidencia léxica. |
| Biblioteca única | Todo usuario autenticado puede consultar el material de los demás. Usar datos ficticios hasta implementar aislamiento y políticas de acceso por documento. |

Los extractos muestran los primeros 320 caracteres del fragmento y un ID para rastrearlo. El modelo recibe el texto del fragmento y puede generar citas incorrectas. La aplicación muestra lo recuperado independientemente de la cita que genere el modelo.

## Operación

El endpoint health comprueba que la API responde. Para verificar la base, la generación y los embeddings, ejecuta una carga y una consulta. Prometheus registra conteos y latencias HTTP por ruta normalizada. Grafana provisiona tres paneles de tráfico, latencia p95 y errores 5xx. El envío de trazas HTTP a un colector externo es opcional mediante OTEL_EXPORTER_OTLP_ENDPOINT.

El [chart de Helm](../infra/helm/README.md) y la [base Terraform](../infra/terraform/README.md) cubren parte de un despliegue en Azure. Se requiere configurar red, base, secretos y alojamiento de modelos aparte. No se despliegan automáticamente.
