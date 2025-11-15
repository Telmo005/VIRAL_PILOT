import logging
from pathlib import Path
from typing import Set


class ProcessedLinksManager:
    """
    Gerencia os links já processados para evitar duplicações
    """

    def __init__(self, processed_links_file: str, logger: logging.Logger):
        self.processed_links_file = Path(processed_links_file)
        self.logger = logger
        self.processed_links: Set[str] = set()
        self._load_processed_links()

    def _load_processed_links(self):
        """Carrega links já processados do arquivo"""
        try:
            self.processed_links_file.parent.mkdir(parents=True, exist_ok=True)

            if self.processed_links_file.exists():
                with open(self.processed_links_file, 'r', encoding='utf-8') as f:
                    self.processed_links = set(line.strip() for line in f if line.strip())

                self.logger.info(f"📁 {len(self.processed_links)} links processados carregados")
            else:
                self.logger.info("📁 Nenhum link processado encontrado")

        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar links processados: {e}")

    def is_processed(self, url: str) -> bool:
        """Verifica se um link já foi processado"""
        return url in self.processed_links

    def mark_as_processed(self, url: str):
        """Marca um link como processado"""
        try:
            self.processed_links.add(url)

            with open(self.processed_links_file, 'a', encoding='utf-8') as f:
                f.write(url + '\n')

            self.logger.debug(f"✅ Link marcado como processado: {url}")

        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar link processado: {e}")

    def get_processed_count(self) -> int:
        """Retorna número de links processados"""
        return len(self.processed_links)