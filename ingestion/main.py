import json
import time
import uuid
import client
from client import fetch_markets
from audit import registrar_execucao
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()



BRONZE_DIR = Path(__file__).resolve().parents[1] / "data" / "bronze" / "coins_markets"


def main():
    batch_id = str(uuid.uuid4())
    ingested_at = datetime.now(timezone.utc).isoformat()
    inicio = time.monotonic()

    try:
        dados = fetch_markets(vs_currency="usd", per_page=250, page=1)
    except Exception as e:
        registrar_execucao({
            "batch_id": batch_id,
            "endpoint": "/coins/markets",
            "status": "erro",
            "registros": 0,
            "tentativas": client.tentativas_ultima_chamada,
            "duracao_s": round(time.monotonic() - inicio, 2),
            "erro": str(e),
        })
        raise

    envelope = {
        "batch_id": batch_id,
        "ingested_at": ingested_at,
        "endpoint": "/coins/markets",
        "registros": len(dados),
        "payload": dados,  # resposta crua da API, sem alterações
    }

    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    nome = f"{ingested_at[:19].replace(':', '-')}_{batch_id}.json"
    arquivo = BRONZE_DIR / nome
    arquivo.write_text(json.dumps(envelope, ensure_ascii=False), encoding="utf-8")

    registrar_execucao({
        "batch_id": batch_id,
        "endpoint": "/coins/markets",
        "status": "sucesso",
        "registros": len(dados),
        "tentativas": client.tentativas_ultima_chamada,
        "duracao_s": round(time.monotonic() - inicio, 2),
        "arquivo": str(arquivo),
    })

    print(f"Batch {batch_id}: {len(dados)} registros gravados em {arquivo}")


if __name__ == "__main__":
    main()