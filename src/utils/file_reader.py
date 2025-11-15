from pathlib import Path
from typing import List
import logging


class LinkReader:
    """
    Classe responsável por ler e validar links do Instagram de um arquivo
    """

    def __init__(self, links_file_path: str, logger: logging.Logger):
        self.links_file_path = Path(links_file_path)
        self.logger = logger

    def read_links(self) -> List[str]:
        """
        Lê e retorna todos os links válidos do arquivo

        Returns:
            List[str]: Lista de links válidos do Instagram
        """
        self.logger.info(f"Lendo links do arquivo: {self.links_file_path}")

        if not self.links_file_path.exists():
            self.logger.error(f"Arquivo de links não encontrado: {self.links_file_path}")
            return []

        try:
            with open(self.links_file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()

            self.logger.info(f"Arquivo lido com sucesso. {len(lines)} linhas encontradas")

            valid_links = []
            for line_number, line in enumerate(lines, 1):
                link = self._process_line(line.strip(), line_number)
                if link:
                    valid_links.append(link)

            self.logger.info(f"Encontrados {len(valid_links)} links válidos")
            return valid_links

        except Exception as e:
            self.logger.error(f"Erro ao ler arquivo de links: {e}")
            return []

    def _process_line(self, line: str, line_number: int) -> str:
        """
        Processa uma linha individual do arquivo

        Args:
            line: Linha do arquivo
            line_number: Número da linha para logging

        Returns:
            str: Link válido ou string vazia
        """
        # Ignorar linhas vazias
        if not line:
            return ""

        # Ignorar comentários
        if line.startswith('#'):
            self.logger.debug(f"Linha {line_number}: Comentário ignorado")
            return ""

        # Validar link do Instagram
        if self._is_valid_instagram_link(line):
            self.logger.info(f"Linha {line_number}: Link válido - {line}")
            return line
        else:
            self.logger.warning(f"Linha {line_number}: Link inválido ignorado - {line}")
            return ""

    def _is_valid_instagram_link(self, url: str) -> bool:
        """
        Valida se a URL é um link válido do Instagram

        Args:
            url: URL para validar

        Returns:
            bool: True se for um link válido do Instagram
        """
        # Verificar formato básico da URL
        if not url.startswith(('http://', 'https://')):
            return False

        if 'instagram.com' not in url:
            return False

        # Verificar se é um post/reel válido
        valid_paths = ['/p/', '/reel/', '/tv/']
        has_valid_path = any(path in url for path in valid_paths)

        # Verificar se tem um código após o path
        if has_valid_path:
            for path in valid_paths:
                if path in url:
                    parts = url.split(path)
                    if len(parts) > 1 and parts[1].strip('/'):
                        return True

        return False