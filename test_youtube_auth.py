import sys
from pathlib import Path

src_path = Path(__file__).parent / 'src'
sys.path.append(str(src_path))

from uploader.youtube_uploader import YouTubeUploader
from utils.logger import setup_logger


def test_youtube_upload():
    """Testa o upload para YouTube com um vídeo existente"""
    logger = setup_logger('test_upload')

    print("🧪 TESTE DE UPLOAD PARA YOUTUBE")
    print("=" * 50)

    try:
        # Configurações
        credentials_config = {
            'client_secrets_file': 'config/client_secrets.json',
            'credentials_file': 'config/youtube_credentials.json',
            'scopes': ['https://www.googleapis.com/auth/youtube.upload']
        }

        upload_config = {
            'channel_id': 'UCJJzVZ20vWLjNpqL4liY_0Q',  # SEU CHANNEL ID
            'category_id': '22',
            'privacy_status': 'private',  # ⬅️ Usar 'private' para teste
            'default_language': 'pt',
            'tags': ['instagram', 'viral', 'automático', 'teste']
        }

        print("🔐 Autenticando com YouTube...")
        uploader = YouTubeUploader(credentials_config, upload_config, logger)

        if not uploader.youtube_service:
            print("❌ Falha na autenticação")
            return

        print("✅ Autenticado!")
        print(f"🎯 Canal destino: {upload_config['channel_id']}")

        # Procurar vídeos para testar
        download_dir = Path("data/downloaded_videos/raw")
        video_files = list(download_dir.rglob('*.mp4'))

        if not video_files:
            print("❌ Nenhum vídeo encontrado para teste")
            print("💡 Vamos criar um vídeo de teste...")

            # Criar um vídeo de teste simples
            test_video_path = self._create_test_video()
            video_files = [test_video_path]

        print(f"📹 Encontrados {len(video_files)} vídeo(s)")

        # Testar upload com o primeiro vídeo
        test_video = video_files[0]
        print(f"🎥 Testando upload com: {test_video.name}")

        video_info = {
            'description': '🔥 Vídeo de teste do Viral Pilot - Sistema Automático de Upload\n\n📅 Data: ' + str(
                Path(test_video).stat().st_ctime),
            'shortcode': 'TEST_' + str(int(Path(test_video).stat().st_ctime))
        }

        # Fazer upload
        print("📤 Iniciando upload para YouTube...")
        result = uploader.upload_video(str(test_video), video_info)

        if result['status'] == 'success':
            print("")
            print("🎉 UPLOAD BEM-SUCEDIDO!")
            print("=" * 40)
            print(f"   🔗 URL: {result['video_url']}")
            print(f"   📺 Canal: {result.get('channel_id', 'Canal padrão')}")
            print(f"   🎬 Título: {result['title']}")
            print(f"   🆔 Video ID: {result['video_id']}")
            print("")
            print("✅ SISTEMA DE UPLOAD FUNCIONANDO PERFEITAMENTE!")
        else:
            print(f"❌ FALHA NO UPLOAD: {result['message']}")

    except Exception as e:
        print(f"💥 Erro no teste: {e}")
        import traceback
        traceback.print_exc()


def _create_test_video(self):
    """Cria um vídeo de teste simples se não existir"""
    try:
        from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
        import numpy as np

        # Criar um vídeo simples com texto
        test_dir = Path("data/downloaded_videos/raw")
        test_dir.mkdir(parents=True, exist_ok=True)

        test_path = test_dir / "test_video_viral_pilot.mp4"

        # Criar um clip de texto
        txt_clip = TextClip("Viral Pilot Test\nUpload Automático", fontsize=70, color='white', size=(1280, 720))
        txt_clip = txt_clip.set_duration(5)  # 5 segundos
        txt_clip = txt_clip.set_fps(24)

        # Criar fundo colorido
        from moviepy.editor import ColorClip
        color_clip = ColorClip(size=(1280, 720), color=(64, 64, 255), duration=5)

        # Combinar
        video = CompositeVideoClip([color_clip, txt_clip.set_position('center')])
        video.write_videofile(str(test_path), fps=24)

        print(f"✅ Vídeo de teste criado: {test_path}")
        return test_path

    except Exception as e:
        print(f"⚠️ Não foi possível criar vídeo de teste: {e}")
        # Criar um arquivo vazio como fallback
        test_path = Path("data/downloaded_videos/raw/test_video.mp4")
        test_path.parent.mkdir(parents=True, exist_ok=True)
        test_path.touch()
        return test_path


if __name__ == "__main__":
    test_youtube_upload()