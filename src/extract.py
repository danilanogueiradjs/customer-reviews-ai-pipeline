import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)

class DummyJSONExtractor:
    """Cliente responsável por extrair dados brutos de produtos e 
    avaliações via API REST."""

    BASE_URL = "https://dummyjson.com"

    def __init__(self, timeout: int = 10) -> None:
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def fetch_products(self, limit: int = 30) -> list[dict]:
        """Busca produtos (com suas avaliações de clientes) na 
        API DummyJSON."""

        endpoint = f"{self.BASE_URL}/products"
        params = {"limit": limit}

        logger.info("Iniciando extração de até %d produtos em %s", limit, endpoint)

        try:
            response = self.session.get(
                endpoint,
                params=params,
                timeout=self.timeout,
            )
        except requests.exceptions.Timeout:
            logger.error("Tempo limite excedido (%ds) ao acessar a API.", self.timeout)
            return []
        except requests.exceptions.ConnectionError:
            logger.error("Falha de conexão. Verifique sua internet ou o endereço da API.")
            return []
        except requests.exceptions.RequestException as erro:
            logger.error("Erro inesperado na requisição: %s", erro)
            return []

        match response.status_code:
            case 200:
                payload = response.json()
                products = payload.get("products", [])
                logger.info("Extração concluída: %d produtos recebidos.", len(products))
                return products
            case 400:
                logger.error("Erro 400: parâmetros inválidos enviados para a API.")
            case 404:
                logger.error("Erro 404: endpoint não encontrado.")
            case code if code >= 500:
                logger.error("Erro %d: falha interna no servidor da API.", code)
            case _:
                logger.warning("Status HTTP inesperado: %d", response.status_code)

        return []

    def save_bronze(
        self,
        products: list[dict],
        output_dir: Path = Path("data/bronze"),
    ) -> Path:
        """Salva os dados brutos em JSON (Camada Bronze) com metadado de extração."""
        # Cria a pasta data/bronze automaticamente caso ainda não exista
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / "products_raw.json"

        bronze_payload = {
            "extracted_at_utc": datetime.now(timezone.utc).isoformat(),
            "total_products": len(products),
            "products": products,
        }

        with output_file.open("w", encoding="utf-8") as file:
            json.dump(bronze_payload, file, ensure_ascii=False, indent=2)

        logger.info("Camada Bronze salva com sucesso em: %s", output_file)
        return output_file

if __name__ == "__main__":
    extractor = DummyJSONExtractor(timeout=10)
    produtos_brutos = extractor.fetch_products(limit=30)

    if produtos_brutos:
        extractor.save_bronze(produtos_brutos)