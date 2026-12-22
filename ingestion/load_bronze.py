import json
import os
from pathlib import Path

from dotenv import load_dotenv
from databricks import sql

load_dotenv()

BRONZE_DIR = Path(__file__).resolve().parents[1] / "data" / "bronze" / "coins_markets"
TABELA = "workspace.bronze.coins_markets"


def conectar():
    return sql.connect(
        server_hostname=os.environ["DATABRICKS_HOST"],
        http_path=os.environ["DATABRICKS_HTTP_PATH"],
        access_token=os.environ["DATABRICKS_TOKEN"],
    )


def preparar_tabela(cursor):
    cursor.execute("CREATE SCHEMA IF NOT EXISTS workspace.bronze")
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABELA} (
            batch_id STRING,
            ingested_at TIMESTAMP,
            endpoint STRING,
            registros INT,
            payload STRING
        ) USING DELTA
    """)


def batch_ja_carregado(cursor, batch_id):
    cursor.execute(
        f"SELECT 1 FROM {TABELA} WHERE batch_id = :batch_id LIMIT 1",
        {"batch_id": batch_id},
    )
    return cursor.fetchone() is not None


def carregar_arquivo(cursor, arquivo):
    envelope = json.loads(arquivo.read_text(encoding="utf-8"))

    if batch_ja_carregado(cursor, envelope["batch_id"]):
        print(f"Pulado (já carregado): {arquivo.name}")
        return

    cursor.execute(
        f"""
        INSERT INTO {TABELA}
        VALUES (:batch_id, CAST(:ingested_at AS TIMESTAMP), :endpoint, :registros, :payload)
        """,
        {
            "batch_id": envelope["batch_id"],
            "ingested_at": envelope["ingested_at"],
            "endpoint": envelope["endpoint"],
            "registros": envelope["registros"],
            "payload": json.dumps(envelope["payload"], ensure_ascii=False),
        },
    )
    print(f"Carregado: {arquivo.name}")


def main():
    arquivos = sorted(BRONZE_DIR.glob("*.json"))
    if not arquivos:
        print("Nenhum arquivo na bronze local.")
        return

    with conectar() as conn, conn.cursor() as cursor:
        preparar_tabela(cursor)
        for arquivo in arquivos:
            carregar_arquivo(cursor, arquivo)


if __name__ == "__main__":
    main()