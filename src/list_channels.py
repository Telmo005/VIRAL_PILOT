#!/usr/bin/env python3
"""
Script para listar todos os canais disponíveis na conta autenticada
"""

import sys
from pathlib import Path

# Adicionar src ao path para imports
src_path = Path(__file__).parent / "src"
sys.path.append(str(src_path))

from utils.logger import setup_logger
from uploader.youtube_uploader import YouTubeUploader


def main():
    logger = setup_logger(__name__)

    try:
        # Carregar configurações
        from utils.config_loader import load_config
        config = load_config()

        credentials_config = {}
        try:
            import yaml
            credentials_file = Path("config/credentials.yaml")
            if credentials_file.exists():
                with open(credentials_file, 'r', encoding='utf-8') as f:
                    credentials_config = yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Erro ao carregar credenciais: {e}")
            return

        # Criar uploader
        uploader = YouTubeUploader(
            credentials_config.get('youtube', {}),
            config.get('upload', {}).get('youtube', {}),
            logger
        )

        # Obter canais disponíveis
        logger.info("🔍 Buscando canais disponíveis...")
        channels = uploader.get_available_channels()

        if not channels:
            logger.error("❌ Nenhum canal encontrado ou erro de autenticação")
            return

        logger.info("┌" + "─" * 70 + "┐")
        logger.info("│🎯 CANAIS DISPONÍVEIS NA SUA CONTA".ljust(71) + "│")
        logger.info("├" + "─" * 70 + "┤")

        for i, channel in enumerate(channels, 1):
            logger.info(f"│ {i}. {channel['title']}".ljust(71) + "│")
            logger.info(f"│    ID: {channel['id']}".ljust(71) + "│")
            if channel['description']:
                desc = channel['description'][:60] + "..." if len(channel['description']) > 60 else channel[
                    'description']
                logger.info(f"│    Desc: {desc}".ljust(71) + "│")
            logger.info("│" + " " * 70 + "│")

        logger.info("└" + "─" * 70 + "┘")

        logger.info("💡 DICA: Copie o ID do canal desejado e cole no config.yaml")

    except Exception as e:
        logger.error(f"💥 Erro: {e}")


if __name__ == "__main__":
    main()