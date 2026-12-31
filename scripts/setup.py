"""Generate credentials once in a private local file, preserving existing settings."""

import os
import secrets
from pathlib import Path


def setup(path):
    keys = (
        "JWT_SECRET",
        "AIFLOW_ADMIN_PASSWORD",
        "AIFLOW_ANALYST_PASSWORD",
        "GRAFANA_PASSWORD",
    )
    if path.exists() or path.is_symlink():
        raise SystemExit(
            "El archivo .env ya existe. Se conservó intacto. Revisa los valores antes de iniciar."
        )
    content = "".join(
        f"{key}={secrets.token_hex(32 if key == 'JWT_SECRET' else 16)}\n"
        for key in keys
    )
    with os.fdopen(
        os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w"
    ) as out:
        out.write(content + "OLLAMA_MODEL=llama3.2\n")
    print(
        "Configuración guardada en .env. Ábrelo en privado para consultar las contraseñas."
    )


if __name__ == "__main__":
    setup(Path(__file__).resolve().parents[1] / ".env")
