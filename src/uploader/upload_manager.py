import logging
import json
from pathlib import Path
from typing import Dict, List

from .youtube_uploader import YouTubeUploader


class UploadManager:
    def __init__(self, credentials_config: Dict, upload_config: Dict, logger: logging.Logger, history_file: str):
        self.credentials_config = credentials_config
        self.upload_config = upload_config
        self.logger = logger
        self.history_file = Path(history_file)

        self.youtube_uploader = YouTubeUploader(
            credentials_config.get('youtube', {}),
            upload_config.get('youtube', {}),
            logger
        )

        self.upload_history = self._load_history()

    def _load_history(self) -> List[Dict]:
        try:
            if self.history_file.exists():
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.error(f"Erro ao carregar histórico: {e}")

        return []

    def _save_history(self):
        try:
            self.history_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.upload_history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Erro ao salvar histórico: {e}")

    def upload_to_all_platforms(self, video_path: str, video_info: Dict) -> Dict[str, Dict]:
        if not self.upload_config.get('enabled', True):
            self.logger.info("⏭️  Uploads desabilitados na configuração")
            return {}

        self.logger.info(f"🌐 Iniciando uploads para: {Path(video_path).name}")

        results = {}

        if self.upload_config.get('youtube', {}).get('enabled', True):
            self.logger.info("🎥 Upload para YouTube...")
            results["youtube"] = self.youtube_uploader.upload_video(video_path, video_info)
        else:
            self.logger.info("⏭️  YouTube desabilitado")

        upload_record = {
            "video_path": video_path,
            "video_info": {
                "description": video_info.get('description', ''),
                "filename": video_info.get('filename', '')
            },
            "results": results,
            "timestamp": self._get_timestamp()
        }

        self.upload_history.append(upload_record)
        self._save_history()

        return results

    def _get_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().isoformat()

    def get_upload_summary(self) -> Dict:
        success_count = 0
        error_count = 0

        for upload in self.upload_history:
            for platform, result in upload.get("results", {}).items():
                if result:
                    status = result.get("status", "")
                    if status == "success":
                        success_count += 1
                    elif status == "error":
                        error_count += 1

        return {
            "total_uploads": len(self.upload_history),
            "success_count": success_count,
            "error_count": error_count
        }