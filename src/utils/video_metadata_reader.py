import logging
from pathlib import Path
from typing import Dict, Optional


class VideoMetadataReader:
    def __init__(self, logger: logging.Logger):
        self.logger = logger

    def read_metadata(self, video_path: Path) -> Dict[str, Optional[str]]:
        try:
            txt_path = video_path.with_suffix('.txt')

            if not txt_path.exists():
                self.logger.warning(f"📄 Arquivo de metadados não encontrado: {txt_path.name}")
                return self._get_default_metadata(video_path)

            with open(txt_path, 'r', encoding='utf-8') as f:
                lines = [line.strip() for line in f.readlines() if line.strip()]

            title = lines[0] if len(lines) > 0 else None
            if not title:
                self.logger.warning(f"⚠️  Título vazio no arquivo: {txt_path.name}")
                title = None

            description = lines[1] if len(lines) > 1 else None
            if not description:
                self.logger.warning(f"⚠️  Descrição vazia no arquivo: {txt_path.name}")
                description = 'Divirta-se com este vídeo! 🎬'

            additional_content = lines[2:] if len(lines) > 2 else []

            self.logger.info(f"📖 Metadados lidos de {txt_path.name}:")
            self.logger.info(f"   🏷️  Título: {title}")
            self.logger.info(f"   📝 Descrição: {description[:80]}{'...' if len(description) > 80 else ''}")

            return {
                'title': title,
                'description': description,
                'filename': video_path.name,
                'additional_content': additional_content
            }

        except Exception as e:
            self.logger.error(f"❌ Erro ao ler metadados de {video_path.name}: {e}")
            return self._get_default_metadata(video_path)

    def _get_default_metadata(self, video_path: Path) -> Dict[str, Optional[str]]:
        default_title = Path(video_path.name).stem.replace('_', ' ').title()
        default_description = 'Divirta-se com este vídeo! 🎬'

        self.logger.info(f"📝 Usando metadados padrão para: {video_path.name}")
        self.logger.info(f"   🏷️  Título: {default_title}")
        self.logger.info(f"   📝 Descrição: {default_description}")

        return {
            'title': default_title,
            'description': default_description,
            'filename': video_path.name,
            'additional_content': []
        }