import schedule
import time
import logging
from typing import Dict, Any, Callable
from datetime import datetime, timedelta


class TaskScheduler:
    def __init__(self, config: Dict[str, Any], logger: logging.Logger):
        self.config = config
        self.logger = logger
        self.scheduler_config = config.get('scheduler', {})
        self.is_running = False
        self.scheduled_function = None

    def schedule_download_task(self, upload_function: Callable):
        self.scheduled_function = upload_function

        interval_minutes = self.scheduler_config.get('interval_minutes', 1)
        start_time = self.scheduler_config.get('start_time', "00:00")
        end_time = self.scheduler_config.get('end_time', "23:59")

        self.logger.info("⏰ Configurando agendador de uploads...")

        schedule.every(interval_minutes).minutes.do(
            self._safe_execute,
            upload_function
        )

        self.logger.info(f"   📅 Verificação a cada: {interval_minutes} minuto(s)")
        self.logger.info(f"   🕘 Horário de operação: {start_time} - {end_time}")

        next_run = self._get_next_run_datetime()
        if next_run:
            next_run_str = next_run.strftime("%H:%M:%S")
            self.logger.info(f"   ⏭️  Próxima execução: {next_run_str}")

        self.logger.info("✅ Agendamento configurado com sucesso")

    def _safe_execute(self, upload_function: Callable):
        if not self._is_within_operating_hours():
            self.logger.debug("⏸️ Fora do horário de operação")
            return

        try:
            current_time = datetime.now().strftime("%H:%M:%S")
            self.logger.info(f"🔄 Executando verificação agendada ({current_time})...")

            upload_function()

            next_run = self._get_next_run_datetime()
            if next_run:
                next_run_str = next_run.strftime("%H:%M:%S")
                self.logger.info(f"✅ Verificação concluída - Próxima: {next_run_str}")
            else:
                self.logger.info("✅ Verificação concluída")

        except Exception as e:
            self.logger.error(f"❌ Erro na verificação agendada: {e}")

            next_run = self._get_next_run_datetime()
            if next_run:
                next_run_str = next_run.strftime("%H:%M:%S")
                self.logger.info(f"⏭️  Próxima tentativa: {next_run_str}")

    def _get_next_run_datetime(self) -> datetime:
        try:
            jobs = schedule.get_jobs()
            if jobs:
                return jobs[0].next_run
            return None
        except Exception:
            return None

    def _is_within_operating_hours(self) -> bool:
        try:
            start_time = self.scheduler_config.get('start_time', "00:00")
            end_time = self.scheduler_config.get('end_time', "23:59")

            now = datetime.now().time()
            start = datetime.strptime(start_time, "%H:%M").time()
            end = datetime.strptime(end_time, "%H:%M").time()

            if start <= end:
                return start <= now <= end
            else:
                return now >= start or now <= end

        except Exception as e:
            self.logger.error(f"Erro ao verificar horário de operação: {e}")
            return True

    def start_scheduler(self):
        self.is_running = True
        self.logger.info("🚀 Agendador iniciado - Monitoramento ativo")
        self.logger.info("📍 Pressione Ctrl+C para parar")

        try:
            while self.is_running:
                schedule.run_pending()
                time.sleep(30)

        except KeyboardInterrupt:
            self.logger.info("⏹️ Agendador interrompido pelo usuário")
        except Exception as e:
            self.logger.error(f"💥 Erro no agendador: {e}")
        finally:
            self.stop_scheduler()

    def stop_scheduler(self):
        self.is_running = False
        schedule.clear()
        self.logger.info("🛑 Agendador parado")

    def get_next_run(self) -> str:
        try:
            next_run = self._get_next_run_datetime()
            if next_run:
                return next_run.strftime("%H:%M:%S")
            return "Nenhuma tarefa agendada"
        except Exception as e:
            self.logger.debug(f"Erro ao obter próxima execução: {e}")
            return "Indisponível"

    def get_scheduler_status(self) -> Dict[str, Any]:
        return {
            "is_running": self.is_running,
            "next_run": self.get_next_run(),
            "pending_jobs": len(schedule.get_jobs()),
            "operating_hours": {
                "start": self.scheduler_config.get('start_time', "00:00"),
                "end": self.scheduler_config.get('end_time', "23:59")
            },
            "interval_minutes": self.scheduler_config.get('interval_minutes', 1)
        }