import instaloader
import logging
from pathlib import Path
from typing import Dict, Optional
import time


class InstagramDownloader:
    """
    Classe responsável por fazer download de vídeos do Instagram
    Versão simplificada - apenas vídeo e descrição
    """

    def __init__(self, download_dir: str, logger: logging.Logger):
        self.download_dir = Path(download_dir)
        self.logger = logger
        self.loader = None
        self._setup_downloader()

    def _setup_downloader(self):
        """Configura o Instaloader de forma mínima"""
        try:
            # Criar diretório de download
            self.download_dir.mkdir(parents=True, exist_ok=True)

            # Configuração mínima do Instaloader
            self.loader = instaloader.Instaloader(
                dirname_pattern=str(self.download_dir),
                filename_pattern="{date_utc:%Y-%m-%d_%H-%M-%S_UTC}",
                download_videos=True,
                download_pictures=False,
                download_video_thumbnails=False,
                download_comments=False,
                save_metadata=False,  # Não salvar metadata extra
                compress_json=False
            )

            self.logger.info(f"📁 Downloader configurado: {self.download_dir}")

        except Exception as e:
            self.logger.error(f"❌ Erro ao configurar downloader: {e}")
            raise

    def download_video(self, url: str) -> Dict[str, str]:
        """
        Faz download de um vídeo do Instagram
        Retorna apenas informações essenciais
        """
        try:
            self.logger.info(f"📥 Baixando: {url}")

            # Extrair shortcode
            shortcode = self._extract_shortcode(url)
            if not shortcode:
                return self._error_response("URL inválida")

            # Buscar post
            post = instaloader.Post.from_shortcode(self.loader.context, shortcode)

            if not post.is_video:
                return self._error_response("O post não é um vídeo")

            # Extrair apenas descrição
            description = post.caption or "Sem descrição"
            title = description.split('\n')[0][:50] + "..." if len(description) > 50 else description

            self.logger.info(f"🎥 Vídeo: {title}")

            # Fazer download
            self.loader.download_post(post, target=shortcode)
            time.sleep(1)

            # Encontrar arquivo
            video_file = self._find_downloaded_video()
            if not video_file:
                return self._error_response("Arquivo de vídeo não encontrado")

            return self._success_response(
                video_path=str(video_file),
                filename=video_file.name,
                description=description,
                shortcode=shortcode
            )

        except Exception as e:
            error_msg = f"Erro no download: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            return self._error_response(error_msg)

    def _extract_shortcode(self, url: str) -> Optional[str]:
        """Extrai shortcode da URL"""
        try:
            clean_url = url.split('?')[0].rstrip('/')
            parts = clean_url.split('/')

            for part in reversed(parts):
                if part and part not in ['', 'reel', 'p', 'tv']:
                    return part
            return None

        except Exception:
            return None

    def _find_downloaded_video(self) -> Optional[Path]:
        """Encontra o arquivo de vídeo mais recente"""
        try:
            video_files = list(self.download_dir.rglob('*.mp4'))
            if video_files:
                video_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
                return video_files[0]
            return None
        except Exception:
            return None

    def _success_response(self, video_path: str, filename: str, description: str, shortcode: str) -> Dict:
        """Resposta de sucesso simplificada"""
        return {
            "status": "success",
            "message": "Download concluído",
            "video_path": video_path,
            "filename": filename,
            "description": description,
            "shortcode": shortcode
        }

    def _error_response(self, message: str) -> Dict:
        """Resposta de erro simplificada"""
        return {
            "status": "error",
            "message": message,
            "video_path": None,
            "filename": None,
            "description": None,
            "shortcode": None
        }