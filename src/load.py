import json
import logging
import sqlite3
from pathlib import Path

logger = logging.getLogger(__name__)

def load_to_sqlite(
    products: list[dict],
    reviews: list[dict],
    db_path: Path = Path("data/silver/ecommerce.db"),
) -> Path:
    """Carrega os dados tratados em tabelas relacionais SQL 
    (Camada Silver)."""

    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    try:
        with conn:
            conn.execute("PRAGMA foreign_keys = ON;")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS produtos (
                    produto_id INTEGER PRIMARY KEY,
                    titulo TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    preco REAL NOT NULL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS avaliacoes (
                    avaliacao_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    produto_id INTEGER NOT NULL,
                    nota INTEGER NOT NULL,
                    comentario TEXT,
                    data_avaliacao TEXT,
                    cliente_contato TEXT,
                    FOREIGN KEY (produto_id) REFERENCES produtos (produto_id)
                )
            """)

            # Limpa dados de execuções anteriores respeitando a chave estrangeira
            conn.execute("DELETE FROM avaliacoes")
            conn.execute("DELETE FROM produtos")

            conn.executemany(
                """
                INSERT INTO produtos (produto_id, titulo, categoria, preco)
                VALUES (:produto_id, :titulo, :categoria, :preco)
                """,
                products,
            )

            conn.executemany(
                """
                INSERT INTO avaliacoes (
                    produto_id, nota, comentario, data_avaliacao, cliente_contato
                )
                VALUES (
                    :produto_id, :nota, :comentario, :data_avaliacao, :cliente_contato
                )
                """,
                reviews,
            )
    finally:
        conn.close()

    logger.info("Camada Silver (SQLite) salva com sucesso em: %s", db_path)
    return db_path

def export_to_jsonl(
    products: list[dict],
    reviews: list[dict],
    output_path: Path = Path("data/gold/dataset_ia.jsonl"),
) -> Path:
    """Exporta registros enriquecidos em .jsonl para aplicações de 
    IA (Camada Gold)."""

    output_path.parent.mkdir(parents=True, exist_ok=True)

    product_map = {p["produto_id"]: p for p in products}

    with output_path.open("w", encoding="utf-8") as file:
        for review in reviews:
            product = product_map.get(review["produto_id"], {})
            ai_record = {
                "categoria": product.get("categoria"),
                "produto": product.get("titulo"),
                "nota": review["nota"],
                "comentario": review["comentario"],
                "data": review["data_avaliacao"],
                "cliente_contato": review["cliente_contato"],
            }
            file.write(json.dumps(ai_record, ensure_ascii=False) + "\n")

    logger.info("Camada Gold (.jsonl) exportada com sucesso em: %s", output_path)
    return output_path