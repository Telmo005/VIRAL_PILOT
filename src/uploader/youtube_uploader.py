import os
import logging
from pathlib import Path
from typing import Dict, List, Optional
import google.auth
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google.oauth2 import service_account
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError


class YouTubeUploader:
    def __init__(self, credentials_config: Dict, upload_config: Dict, logger: logging.Logger):
        self.credentials_config = credentials_config
        self.upload_config = upload_config
        self.logger = logger
        self.credentials = None  # Vamos guardar as credenciais, não o serviço
        self.channel_id = upload_config.get('channel_id')
        self._authenticate()

    def _authenticate(self):
        """Autentica uma vez e guarda as credenciais"""
        try:
            client_secrets_file = self.credentials_config.get('client_secrets_file')
            credentials_file = self.credentials_config.get('credentials_file')
            scopes = self.credentials_config.get('scopes', ['https://www.googleapis.com/auth/youtube.upload'])

            if not Path(client_secrets_file).exists():
                raise FileNotFoundError(f"Client secrets não encontrado: {client_secrets_file}")

            creds = None

            if Path(credentials_file).exists():
                creds = Credentials.from_authorized_user_file(credentials_file, scopes)

            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file, scopes)
                    creds = flow.run_local_server(port=0)

                with open(credentials_file, 'w') as token:
                    token.write(creds.to_json())

            self.credentials = creds  # Guarda as credenciais
            self.logger.info("✅ Autenticação com YouTube bem-sucedida")
            if self.channel_id:
                self.logger.info(f"🎯 Canal destino configurado: {self.channel_id}")

        except Exception as e:
            self.logger.error(f"❌ Erro na autenticação do YouTube: {e}")
            raise

    def _get_fresh_youtube_service(self):
        """Cria um serviço YouTube fresco para cada upload"""
        try:
            # Verifica se as credenciais precisam de refresh
            if self.credentials and self.credentials.expired:
                self.credentials.refresh(Request())

            return build('youtube', 'v3', credentials=self.credentials)
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar serviço YouTube: {e}")
            raise

    def upload_video(self, video_path: str, video_info: Dict) -> Dict[str, str]:
        try:
            # Cria um serviço fresco para cada upload
            youtube_service = self._get_fresh_youtube_service()

            self.logger.info(f"📤 Iniciando upload para YouTube: {Path(video_path).name}")

            title = self._generate_title(video_info)
            description = self._generate_description(video_info)
            tags = self._generate_tags(video_info)

            body = {
                'snippet': {
                    'title': title,
                    'description': description,
                    'categoryId': self.upload_config.get('category_id', '22'),
                    'defaultLanguage': self.upload_config.get('default_language', 'pt'),
                    'tags': tags
                },
                'status': {
                    'privacyStatus': self.upload_config.get('privacy_status', 'public'),
                    'selfDeclaredMadeForKids': self.upload_config.get('self_declared_made_for_kids', False)
                }
            }

            if self.channel_id:
                body['snippet']['channelId'] = self.channel_id
                self.logger.info(f"📺 Publicando no canal: {self.channel_id}")

            media = MediaFileUpload(
                video_path,
                chunksize=1024 * 1024,
                resumable=True
            )

            self.logger.info("🔄 Fazendo upload...")
            request = youtube_service.videos().insert(
                part=','.join(body.keys()),
                body=body,
                media_body=media
            )

            response = self._execute_upload(request)

            if response:
                video_id = response['id']
                video_url = f"https://www.youtube.com/watch?v={video_id}"

                self.logger.info(f"✅ Upload concluído: {video_url}")
                if self.channel_id:
                    self.logger.info(f"🎯 Publicado no canal específico!")

                return self._success_response(
                    video_id=video_id,
                    video_url=video_url,
                    title=title,
                    channel_id=self.channel_id
                )
            else:
                return self._error_response("Falha no upload")

        except HttpError as e:
            error_details = f"Erro HTTP {e.resp.status}: {e._get_reason()}"
            self.logger.error(f"❌ {error_details}")

            # Log mais detalhado para debugging
            if e.resp.status == 400:
                self.logger.error("🔍 Detalhes do erro 400:")
                for error in e.error_details or []:
                    self.logger.error(f"   - {error.get('message', 'Unknown error')}")

            return self._error_response(error_details)

        except Exception as e:
            error_msg = f"Erro no upload para YouTube: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            return self._error_response(error_msg)

    def _execute_upload(self, request):
        """Executa o upload com tratamento de progresso"""
        try:
            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    self.logger.info(f"📊 Progresso do upload: {progress}%")

            return response
        except HttpError as e:
            self.logger.error(f"❌ Erro HTTP durante upload: {e.resp.status} - {e._get_reason()}")
            raise
        except Exception as e:
            self.logger.error(f"❌ Erro durante upload: {e}")
            raise

    # Os métodos _generate_title, _generate_description, _generate_tags,
    # _success_response e _error_response mantêm-se iguais
    def _generate_title(self, video_info: Dict) -> str:
        title = video_info.get('title') or video_info.get('description')

        if not title:
            filename = video_info.get('filename', 'Vídeo Importado')
            title = Path(filename).stem.replace('_', ' ').title()

        if len(title) > 100:
            title = title[:97] + "..."

        return title or "Vídeo Importado"

    def _generate_description(self, video_info: Dict) -> str:
        description = video_info.get('description', '')

        if not description:
            description = "Divirta-se com este vídeo! 🎬"

        credits = "\n\n#funvideos"

        max_length = 5000 - len(credits)
        if len(description) > max_length:
            description = description[:max_length - 3] + "..."

        return description + credits

    def _generate_tags(self, video_info: Dict) -> List[str]:
        default_tags = self.upload_config.get('tags', ['funvideos'])
        custom_tags = video_info.get('tags', [])
        all_tags = default_tags + custom_tags
        return all_tags[:20]

    def _success_response(self, video_id: str, video_url: str, title: str, channel_id: str = None) -> Dict:
        response = {
            "status": "success",
            "message": "Upload para YouTube concluído",
            "platform": "youtube",
            "video_id": video_id,
            "video_url": video_url,
            "title": title
        }

        if channel_id:
            response["channel_id"] = channel_id

        return response

    def _error_response(self, message: str) -> Dict:
        return {
            "status": "error",
            "message": message,
            "platform": "youtube",
            "video_id": None,
            "video_url": None,
            "title": None,
            "channel_id": self.channel_id
        }