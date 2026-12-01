import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

def anonymize_email(email: str) -> str:
    """Mascara o e-mail do cliente para conformidade com a LGPD."""
    if not email or "@" not in email:
        return "***"

    usuario, dominio = email.split("@", 1)
    if not usuario:
        return f"***@{dominio}"

    prefixo = usuario[:2] if len(usuario) >= 2 else usuario[0]
    return f"{prefixo}***@{dominio}"

def transform_bronze_data(bronze_file: Path) -> tuple[list[dict], list[dict]]:
    """Lê a Camada Bronze, aplica limpeza/LGPD e separa em produtos e avaliações."""
    logger.info("Lendo dados brutos da Camada Bronze: %s", bronze_file)

    with bronze_file.open("r", encoding="utf-8") as file:
        bronze_payload = json.load(file)

    raw_products = bronze_payload.get("products", [])
    clean_products: list[dict] = []
    clean_reviews: list[dict] = []

    for item in raw_products:
        product_id = item.get("id")
        if product_id is None:
            continue

        clean_products.append({
            "produto_id": int(product_id),
            "titulo": str(item.get("title", "")).strip(),
            "categoria": str(item.get("category", "sem_categoria")).strip().lower(),
            "preco": float(item.get("price", 0.0)),
        })

        for review in item.get("reviews", []):
            raw_date = str(review.get("date", ""))
            clean_reviews.append({
                "produto_id": int(product_id),
                "nota": int(review.get("rating", 0)),
                "comentario": str(review.get("comment", "")).strip(),
                "data_avaliacao": raw_date[:10],
                "cliente_contato": anonymize_email(str(review.get("reviewerEmail", ""))),
            })

    logger.info(
        "Transformação concluída: %d produtos e %d avaliações tratadas.",
        len(clean_products),
        len(clean_reviews),
    )
    return clean_products, clean_reviews