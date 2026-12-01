import logging

from src.extract import DummyJSONExtractor
from src.load import export_to_jsonl, load_to_sqlite
from src.transform import transform_bronze_data

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)

def run_pipeline() -> None:
    """Orquestra o fluxo completo ETL: Bronze -> Silver -> Gold."""
    logger.info("Iniciando pipeline ETL de avaliações de clientes...")

    # 1. Extract (Camada Bronze)
    extractor = DummyJSONExtractor(timeout=10)
    raw_products = extractor.fetch_products(limit=30)

    if not raw_products:
        logger.error("Nenhum dado retornado pela API. Pipeline encerrado.")
        return

    bronze_file = extractor.save_bronze(raw_products)

    # 2. Transform (Limpeza + LGPD)
    clean_products, clean_reviews = transform_bronze_data(bronze_file)

    # 3. Load (Camada Silver em SQL + Camada Gold em .jsonl)
    load_to_sqlite(clean_products, clean_reviews)
    export_to_jsonl(clean_products, clean_reviews)

    logger.info("Pipeline finalizado com sucesso!")

if __name__ == "__main__":
    run_pipeline()