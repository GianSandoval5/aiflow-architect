"""Optional live evaluation. Requires a fresh, isolated AIFlow instance with real models."""

import argparse
import os
from uuid import uuid4

import httpx

corpus = {
    "caja": "Caja concilia los saldos en Trujillo a las 17:45.",
    "colas": "El equipo de plataforma usa Kafka para publicar eventos.",
    "archivos": "Los comprobantes se conservan 32 días.",
    "pagos": "Tesorería administra los reembolsos los jueves.",
    "cierres": "Contabilidad exporta el informe de cierre en CSV.",
    "idiomas": "El portal está traducido al portugués.",
    "facturas": "Las facturas de proveedores se envían como XML.",
    "alertas": "Las alertas de disponibilidad llegan a Soporte.",
    "codigo": "El código de seguimiento de la prueba es ZAFIRO.",
    "sedes": "La sede de logística se encuentra en Piura.",
    "objetos": "Los adjuntos se almacenan en un depósito de objetos.",
    "reportes": "El reporte de conciliación agrupa registros por fecha.",
    "taller": "El taller de capacitación se realiza en Lima.",
    "motores": "El motor de consulta utiliza PostgreSQL y pgvector.",
}
cases = [
    ("¿Qué usa el equipo para publicar eventos?", "colas", "kafka"),
    ("¿En qué ciudad se ubica la sede de logística?", "sedes", "piura"),
    ("¿Cuántos días se conservan los comprobantes?", "archivos", "32"),
    ("¿En qué formato se envían las facturas?", "facturas", "xml"),
    ("¿Cuál es el código de seguimiento?", "codigo", "zafiro"),
    ("¿A qué hora concilia Caja los saldos?", "caja", "17:45"),
    ("¿Cuál es la capital de Francia?", None, None),
    ("¿Cómo preparar empanadas?", None, None),
]
args = argparse.ArgumentParser()
args.add_argument(
    "--disposable",
    required=True,
    action="store_true",
    help="Confirm that this is an isolated local test stack",
)
args.parse_args()
prefix = "eval-" + str(uuid4()) + "-"
hits, direct, abstained, cited = 0, 0, 0, 0
with httpx.Client(
    base_url="http://127.0.0.1:8000/api/v1/", timeout=150, trust_env=False
) as api:

    def send(path, data):
        res = api.post(path, json=data)
        res.raise_for_status()
        return res.json()

    for user in ("admin", "analyst"):
        token = send(
            "auth/login",
            {
                "username": user,
                "password": os.environ[f"AIFLOW_{user.upper()}_PASSWORD"],
            },
        )
        assert not token["simulation"]
        api.headers["Authorization"] = "Bearer " + token["access_token"]
        if user == "admin":
            for key, content in corpus.items():
                send("documents", {"id": prefix + key, "text": content})
    for q, expected, value in cases:
        data = send("knowledge/query", {"prompt": q})
        ids = [s["id"].removeprefix(prefix) for s in data["sources"]]
        answer = data["answer"]
        print(q, ids, answer)
        if expected is None:
            abstained += int(not ids)
        else:
            hits += int(expected in ids)
            cited += int(expected in ids and f"[{ids.index(expected) + 1}]" in answer)
            direct += int(
                value in answer.casefold()
                and not any(
                    phrase in answer.casefold()
                    for phrase in [
                        "no puedo",
                        "no hay",
                        "falta evidencia",
                        "no se puede",
                        "no se especifica",
                        "no está disponible",
                        "no está en las fuentes",
                        "no se menciona",
                        "insuficiente",
                    ]
                )
            )
print(
    f"Recall@3 {hits}/6, expected value without common refusals {direct}/6, abstained {abstained}/2, cited {cited}/6"
)
assert hits == direct == 6 and abstained == 2
