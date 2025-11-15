import sys
import signal
from pathlib import Path
from typing import List

src_path = Path(__file__).parent
sys.path.append(str(src_path))

from utils.logger import setup_logger
from utils.config_loader import load_config
from utils.video_metadata_reader import VideoMetadataReader
from utils.video_deduplicator import VideoDeduplicator
from utils.file_manager import FileManager
from uploader.upload_manager import UploadManager
from scheduler.task_scheduler import TaskScheduler


class ViralPilot:
    def __init__(self):
        self.logger = setup_logger(__name__)
        self.config = load_config()
        self.is_running = False

        self._initialize_components()

        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _initialize_components(self):
        try:
            download_dir = self.config.get('download', {}).get('download_dir', 'data/downloaded_videos/raw')
            processed_dir = "data/downloaded_videos/processed"
            self.file_manager = FileManager(download_dir, processed_dir, self.logger)

            self.metadata_reader = VideoMetadataReader(self.logger)

            processed_videos_file = self.config.get('paths', {}).get('processed_videos',
                                                                     'data/uploaded/processed_videos.json')
            self.deduplicator = VideoDeduplicator(processed_videos_file, self.logger)

            history_file = self.config.get('paths', {}).get('uploaded_videos', 'data/uploaded/videos.json')
            credentials_config = self._load_credentials()

            self.upload_manager = UploadManager(
                credentials_config,
                self.config.get('upload', {}),
                self.logger,
                history_file
            )

            self.scheduler = TaskScheduler(self.config, self.logger)

            self.logger.info("🎯 Todos os componentes inicializados com sucesso")

        except Exception as e:
            self.logger.error(f"💥 Erro ao inicializar componentes: {e}")
            raise

    def _load_credentials(self):
        try:
            import yaml
            credentials_file = Path("config/credentials.yaml")

            if credentials_file.exists():
                with open(credentials_file, 'r', encoding='utf-8') as f:
                    return yaml.safe_load(f)
            else:
                self.logger.warning("⚠️ Arquivo credentials.yaml não encontrado")
                return {}

        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar credenciais: {e}")
            return {}

    def _signal_handler(self, signum, frame):
        self.logger.info(f"📞 Sinal {signum} recebido, finalizando...")
        self.stop()

    def _get_videos_to_process(self) -> List[Path]:
        all_video_files = self.file_manager.find_video_files()
        max_videos = self.config.get('upload', {}).get('max_videos_per_run', 1)

        videos_to_process = []
        skipped_count = 0

        for video_path in all_video_files:
            if len(videos_to_process) >= max_videos:
                break

            if not self.deduplicator.is_duplicate(video_path):
                videos_to_process.append(video_path)
            else:
                skipped_count += 1

        if skipped_count > 0:
            self.logger.info(f"⏭️  {skipped_count} vídeo(s) duplicado(s) pulados")

        return videos_to_process

    def upload_videos(self):
        self.logger.info("🚀 INICIANDO CICLO DE UPLOAD")

        if not self.upload_manager:
            self.logger.error("❌ Upload Manager não configurado")
            return

        videos_to_process = self._get_videos_to_process()
        max_videos = self.config.get('upload', {}).get('max_videos_per_run', 1)

        if not videos_to_process:
            self.logger.info("✅ Nenhum vídeo novo para processar")
            return

        self.logger.info(f"📦 Processando {len(videos_to_process)} de {max_videos} vídeo(s) permitido(s) por ciclo")

        success_count = 0
        error_count = 0

        for i, video_path in enumerate(videos_to_process, 1):
            try:
                self.logger.info(f"🎬 [{i}/{len(videos_to_process)}] Processando: {video_path.name}")

                self.logger.info("   📖 Lendo metadados...")
                video_info = self.metadata_reader.read_metadata(video_path)

                self.logger.info("   📤 Iniciando upload...")
                upload_results = self.upload_manager.upload_to_all_platforms(
                    str(video_path),
                    video_info
                )

                youtube_result = upload_results.get('youtube')

                if youtube_result and youtube_result.get('status') == 'success':
                    success_count += 1
                    self.logger.info(f"   ✅ Upload concluído: {youtube_result['video_url']}")

                    self.deduplicator.mark_as_processed(video_path, video_info, youtube_result)

                    self.file_manager.move_to_processed(video_path)
                    self.logger.info(f"   📁 Arquivos movidos para processados")

                else:
                    error_count += 1
                    error_msg = youtube_result.get('message',
                                                   'Erro desconhecido') if youtube_result else 'Nenhum resultado'
                    self.logger.error(f"   ❌ Falha no upload: {error_msg}")

            except Exception as e:
                error_count += 1
                self.logger.error(f"   💥 Erro ao processar vídeo: {e}")

        self._log_upload_summary(success_count, error_count, len(videos_to_process))

    def _log_upload_summary(self, success_count: int, error_count: int, total_processed: int):
        self.logger.info("┌" + "─" * 50 + "┐")
        self.logger.info("│📊 RESUMO DO CICLO DE UPLOAD".ljust(51) + "│")
        self.logger.info("├" + "─" * 50 + "┤")
        self.logger.info(f"│ ✅ Sucessos: {str(success_count).ljust(38)} │")
        self.logger.info(f"│ ❌ Erros: {str(error_count).ljust(39)} │")
        self.logger.info(f"│ 📁 Processados: {str(total_processed).ljust(34)} │")
        self.logger.info("└" + "─" * 50 + "┘")

    def start(self):
        self.is_running = True

        self.logger.info("┌" + "═" * 60 + "┐")
        self.logger.info("│🚀 VIRAL PILOT - SISTEMA DE UPLOAD AUTOMÁTICO".ljust(61) + "│")
        self.logger.info("│📅 Versão 1.1.0 - Modo Produção".ljust(61) + "│")
        self.logger.info("└" + "═" * 60 + "┘")

        self._show_system_info()

        self.scheduler.schedule_download_task(self.upload_videos)

        self.logger.info("🎯 Executando primeira verificação...")
        self.upload_videos()

        self.scheduler.start_scheduler()

    def stop(self):
        self.is_running = False
        self.scheduler.stop_scheduler()
        self.logger.info("👋 Viral Pilot finalizado com sucesso")

    def _show_system_info(self):
        self.logger.info("┌" + "─" * 50 + "┐")
        self.logger.info("│📊 CONFIGURAÇÃO DO SISTEMA".ljust(51) + "│")
        self.logger.info("├" + "─" * 50 + "┤")

        self.logger.info(f"│ 📁 Monitorando: {str(self.file_manager.download_dir).ljust(30)} │")
        self.logger.info(f"│ 📊 Processados: {str(self.deduplicator.get_processed_count()).ljust(32)} │")

        max_videos = self.config.get('upload', {}).get('max_videos_per_run', 1)
        self.logger.info(f"│ 🎬 Limite/ciclo: {str(max_videos).ljust(32)} │")

        if self.upload_manager:
            upload_summary = self.upload_manager.get_upload_summary()
            self.logger.info(f"│ 🌐 Uploads totais: {str(upload_summary['success_count']).ljust(30)} │")

        scheduler_status = self.scheduler.get_scheduler_status()
        status_icon = "🟢" if scheduler_status['is_running'] else "🔴"
        self.logger.info(
            f"│ {status_icon} Agendador: {('ATIVO' if scheduler_status['is_running'] else 'INATIVO').ljust(35)} │")
        self.logger.info(
            f"│ ⏰ Intervalo: {str(scheduler_status['interval_minutes']).ljust(5)} minuto(s)".ljust(44) + "│")
        self.logger.info(f"│ ⏭️  Próxima: {scheduler_status['next_run'].ljust(32)} │")

        video_files = self.file_manager.find_video_files()
        self.logger.info(f"│ 🎥 Na fila: {str(len(video_files)).ljust(36)} │")

        self.logger.info("└" + "─" * 50 + "┘")
        self.logger.info("")


def main():
    try:
        pilot = ViralPilot()
        pilot.start()

    except Exception as e:
        logger = setup_logger(__name__)
        logger.error(f"💥 ERRO FATAL: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()