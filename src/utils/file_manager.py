import logging
from pathlib import Path
from typing import List


class FileManager:
    def __init__(self, download_dir: str, processed_dir: str, logger: logging.Logger):
        self.download_dir = Path(download_dir)
        self.processed_dir = Path(processed_dir)
        self.logger = logger
        self._ensure_directories()

    def _ensure_directories(self):
        try:
            self.download_dir.mkdir(parents=True, exist_ok=True)
            self.processed_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar diretórios: {e}")

    def find_video_files(self) -> List[Path]:
        try:
            video_extensions = ['*.mp4', '*.avi', '*.mov', '*.mkv', '*.wmv']
            video_files = []

            for extension in video_extensions:
                video_files.extend(self.download_dir.rglob(extension))

            self.logger.info(f"Encontrados {len(video_files)} arquivos de vídeo")
            return sorted(video_files)

        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar arquivos de vídeo: {e}")
            return []

    def move_to_processed(self, video_path: Path):
        try:
            new_video_path = self.processed_dir / video_path.name
            video_path.rename(new_video_path)
            self.logger.debug(f"Vídeo movido: {new_video_path}")

            associated_files = [
                video_path.with_suffix('.txt'),
                video_path.with_suffix('.srt'),
                video_path.with_suffix('.jpg'),
                video_path.with_suffix('.png'),
            ]

            for associated_file in associated_files:
                if associated_file.exists():
                    new_associated_path = self.processed_dir / associated_file.name
                    associated_file.rename(new_associated_path)
                    self.logger.debug(f"Arquivo associado movido: {new_associated_path}")

            self.logger.info(f"Arquivos movidos para processados: {video_path.name}")

        except Exception as e:
            self.logger.error(f"❌ Erro ao mover arquivos para processados: {e}")