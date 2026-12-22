import json
from datetime import datetime, timezone
from pathlib import Path

AUDIT_FILE = Path(__file__).resolve().parents[1] / "data" / "audit" / "pipeline_runs.jsonl"


def registrar_execucao(registro: dict):
    AUDIT_FILE.parent.mkdir(parents=True, exist_ok=True)
    linha = {"registrado_em": datetime.now(timezone.utc).isoformat(), **registro}
    with AUDIT_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(linha, ensure_ascii=False) + "\n")