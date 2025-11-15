import hashlib
import json
import logging
from pathlib import Path
from typing import Dict


class VideoDeduplicator:
    def __init__(self, processed_file_path: str, logger: logging.Logger):
        self.processed_file_path = Path(processed_file_path)
        self.logger = logger
        self._ensure_processed_file()

    def _ensure_processed_file(self):
        try:
            self.processed_file_path.parent.mkdir(parents=True, exist_ok=True)

            if not self.processed_file_path.exists():
                self._create_empty_processed_file()
            else:
                self._validate_processed_file()

        except Exception as e:
            self.logger.error(f"❌ Erro ao inicializar arquivo de processados: {e}")
            self._create_empty_processed_file()

    def _create_empty_processed_file(self):
        try:
            with open(self.processed_file_path, 'w', encoding='utf-8') as f:
                json.dump({}, f, indent=2)
            self.logger.info("📄 Arquivo de processados criado")
        except Exception as e:
            self.logger.error(f"💥 Erro ao criar arquivo de processados: {e}")

    def _validate_processed_file(self):
        try:
            with open(self.processed_file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()

            if not content:
                self.logger.warning("⚠️ Arquivo de processados vazio, recriando...")
                self._create_empty_processed_file()
                return

            processed_videos = json.loads(content)

            if not isinstance(processed_videos, dict):
                raise ValueError("Arquivo não é um dicionário JSON válido")

            self.logger.info(f"📊 Arquivo de processados carregado: {len(processed_videos)} vídeos")

        except json.JSONDecodeError as e:
            self.logger.error(f"❌ Arquivo de processados corrompido, recriando... Erro: {e}")
            self._create_empty_processed_file()
        except Exception as e:
            self.logger.error(f"❌ Erro ao validar arquivo de processados: {e}")
            self._create_empty_processed_file()

    def _generate_video_hash(self, video_path: Path) -> str:
        try:
            hasher = hashlib.md5()
            file_size = video_path.stat().st_size

            with open(video_path, 'rb') as f:
                chunk = f.read(16384)
                hasher.update(chunk)

            file_hash = hasher.hexdigest()
            combined_hash = f"{file_hash}_{file_size}"

            return combined_hash

        except Exception as e:
            self.logger.error(f"❌ Erro ao gerar hash para {video_path.name}: {e}")
            return str(video_path)

    def is_duplicate(self, video_path: Path) -> bool:
        try:
            video_hash = self._generate_video_hash(video_path)

            with open(self.processed_file_path, 'r', encoding='utf-8') as f:
                processed_videos = json.load(f)

            is_duplicate = video_hash in processed_videos

            if is_duplicate:
                self.logger.debug(f"⏭️ Vídeo duplicado detectado: {video_path.name}")

            return is_duplicate

        except Exception as e:
            self.logger.error(f"❌ Erro ao verificar duplicata para {video_path.name}: {e}")
            return False

    def mark_as_processed(self, video_path: Path, video_info: Dict, youtube_result: Dict):
        try:
            video_hash = self._generate_video_hash(video_path)

            with open(self.processed_file_path, 'r', encoding='utf-8') as f:
                processed_videos = json.load(f)

            processed_videos[video_hash] = {
                'filename': video_path.name,
                'title': video_info.get('title'),
                'youtube_url': youtube_result.get('video_url'),
                'youtube_id': youtube_result.get('video_id'),
                'processed_at': self._get_timestamp(),
                'file_size': video_path.stat().st_size,
                'original_path': str(video_path)
            }

            with open(self.processed_file_path, 'w', encoding='utf-8') as f:
                json.dump(processed_videos, f, indent=2, ensure_ascii=False)

            self.logger.info(f"📝 Vídeo marcado como processado: {video_path.name}")

        except Exception as e:
            self.logger.error(f"❌ Erro ao marcar vídeo como processado: {e}")

    def _get_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().isoformat()

    def get_processed_count(self) -> int:
        try:
            with open(self.processed_file_path, 'r', encoding='utf-8') as f:
                processed_videos = json.load(f)
            return len(processed_videos)
        except Exception as e:
            self.logger.error(f"❌ Erro ao contar processados: {e}")
            return 0