import logging
import time
import requests
import json
from pathlib import Path
from typing import Dict, Optional, List
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities


class AdvancedSeleniumDownloader:
    """
    Downloader avançado que captura tráfego de rede
    """

    def __init__(self, download_dir: str, logger: logging.Logger):
        self.download_dir = Path(download_dir)
        self.logger = logger
        self.driver = None
        self.video_urls = []
        self._setup_driver_with_network_capture()

    def _setup_driver_with_network_capture(self):
        """Configura Chrome para capturar tráfego de rede"""
        try:
            # Configurar capabilities para logging de performance
            caps = DesiredCapabilities.CHROME
            caps['goog:loggingPrefs'] = {'performance': 'ALL'}

            chrome_options = Options()
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--auto-open-devtools-for-tabs")  # ⬅️ Abre DevTools

            self.logger.info("🚀 Iniciando Chrome com captura de rede...")
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(
                service=service,
                options=chrome_options,
                desired_capabilities=caps
            )

            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            self.logger.info("✅ Chrome configurado com captura de rede")

        except Exception as e:
            self.logger.error(f"❌ Erro ao configurar Chrome: {e}")
            raise

    def download_video(self, url: str) -> Dict[str, str]:
        """
        Tenta baixar vídeo capturando tráfego de rede
        """
        try:
            self.logger.info(f"📥 Iniciando captura avançada: {url}")
            self.video_urls = []

            # Navegar para a URL
            self.driver.get(url)
            time.sleep(10)  # Aguardar carregamento completo

            # Estratégia 1: Tentar fazer play automático
            self._auto_play_video()
            time.sleep(5)

            # Estratégia 2: Capturar URLs da rede
            network_urls = self._capture_network_requests()

            # Estratégia 3: Extrair de video elements
            element_urls = self._extract_from_video_elements()

            # Combinar todas as URLs encontradas
            all_urls = network_urls + element_urls
            self.logger.info(f"🔍 Encontradas {len(all_urls)} URLs potencialmente de vídeo")

            # Tentar baixar cada URL
            for video_url in all_urls:
                self.logger.info(f"🎯 Tentando URL: {video_url[:100]}...")
                result = self._try_download_url(video_url, url)
                if result["status"] == "success":
                    return result

            return self._error_response("Nenhuma URL de vídeo funcionou")

        except Exception as e:
            return self._error_response(f"Erro na captura avançada: {str(e)}")

    def _auto_play_video(self):
        """Tenta fazer play automático no vídeo"""
        try:
            play_script = """
            // Tentar encontrar e dar play no vídeo
            var videos = document.querySelectorAll('video');
            console.log('🎥 Encontrados ' + videos.length + ' vídeos');

            for (var i = 0; i < videos.length; i++) {
                try {
                    videos[i].play();
                    console.log('▶️ Video ' + i + ' play iniciado');
                    // Tentar forçar buffering
                    videos[i].currentTime = 1;
                } catch(e) {
                    console.log('❌ Erro no video ' + i + ': ' + e);
                }
            }

            // Tentar clicar em botões de play
            var playButtons = document.querySelectorAll('[aria-label*="play"], [class*="play"], button');
            for (var i = 0; i < playButtons.length; i++) {
                try {
                    playButtons[i].click();
                    console.log('🔄 Clicado no botão ' + i);
                } catch(e) {}
            }

            return videos.length;
            """

            result = self.driver.execute_script(play_script)
            self.logger.info(f"▶️ Auto-play executado em {result} vídeos")

        except Exception as e:
            self.logger.error(f"Erro no auto-play: {e}")

    def _capture_network_requests(self) -> List[str]:
        """Captura requisições de rede do Chrome"""
        try:
            self.logger.info("📡 Capturando requisições de rede...")

            # Obter logs de performance
            logs = self.driver.get_log('performance')
            video_urls = []

            for log_entry in logs:
                try:
                    log_data = json.loads(log_entry['message'])
                    message = log_data.get('message', {})

                    # Verificar se é uma requisição de rede
                    if message.get('method') == 'Network.requestWillBeSent':
                        request = message.get('params', {}).get('request', {})
                        url = request.get('url', '')

                        # Filtrar URLs que parecem ser de vídeo
                        if self._is_video_url(url):
                            self.logger.info(f"🎬 URL de vídeo capturada: {url[:100]}...")
                            video_urls.append(url)

                except Exception as e:
                    continue

            self.logger.info(f"📊 Capturadas {len(video_urls)} URLs de vídeo da rede")
            return video_urls

        except Exception as e:
            self.logger.error(f"Erro na captura de rede: {e}")
            return []

    def _extract_from_video_elements(self) -> List[str]:
        """Extrai URLs de elementos de vídeo na página"""
        try:
            self.logger.info("🔍 Extraindo URLs de elementos de vídeo...")

            extract_script = """
            function extractAllVideoUrls() {
                var urls = [];

                // Estratégia 1: Video elements
                var videos = document.querySelectorAll('video');
                for (var i = 0; i < videos.length; i++) {
                    var sources = [
                        videos[i].src,
                        videos[i].currentSrc,
                        videos[i].getAttribute('src')
                    ];

                    for (var j = 0; j < sources.length; j++) {
                        if (sources[j] && sources[j].startsWith('http')) {
                            urls.push(sources[j]);
                        }
                    }

                    // Verificar source elements dentro do video
                    var sourceElements = videos[i].querySelectorAll('source');
                    for (var j = 0; j < sourceElements.length; j++) {
                        var src = sourceElements[j].src;
                        if (src && src.startsWith('http')) {
                            urls.push(src);
                        }
                    }
                }

                // Estratégia 2: Procurar em dados da página
                var scripts = document.querySelectorAll('script');
                for (var i = 0; i < scripts.length; i++) {
                    var content = scripts[i].innerHTML;
                    if (content.includes('.mp4') || content.includes('video_url')) {
                        // Extrair URLs usando regex
                        var mp4Matches = content.match(/https?:[^"']*\\.mp4[^"']*/g);
                        if (mp4Matches) {
                            urls = urls.concat(mp4Matches);
                        }
                    }
                }

                return [...new Set(urls)]; // Remover duplicatas
            }
            return extractAllVideoUrls();
            """

            urls = self.driver.execute_script(extract_script)
            self.logger.info(f"🎯 Extraídas {len(urls)} URLs de elementos")

            return urls if urls else []

        except Exception as e:
            self.logger.error(f"Erro na extração de elementos: {e}")
            return []

    def _is_video_url(self, url: str) -> bool:
        """Verifica se uma URL parece ser de vídeo"""
        video_indicators = ['.mp4', '.m3u8', 'video', 'cdn', 'fbcdn.net', 'cdninstagram']
        return any(indicator in url.lower() for indicator in video_indicators)

    def _try_download_url(self, video_url: str, original_url: str) -> Dict[str, str]:
        """Tenta baixar uma URL específica"""
        try:
            self.logger.info(f"⬇️ Tentando baixar: {video_url[:100]}...")

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': 'https://www.instagram.com/',
                'Accept': 'video/mp4,video/*,*/*',
                'Range': 'bytes=0-'
            }

            # Testar a URL
            test_response = requests.head(video_url, headers=headers, timeout=10, allow_redirects=True)

            if test_response.status_code in [200, 206]:
                # Fazer download completo
                response = requests.get(video_url, headers=headers, stream=True, timeout=60)

                if response.status_code in [200, 206]:
                    shortcode = self._extract_shortcode(original_url)
                    filename = f"instagram_{shortcode}_{int(time.time())}.mp4"
                    filepath = self.download_dir / filename

                    self.download_dir.mkdir(parents=True, exist_ok=True)

                    with open(filepath, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)

                    file_size = filepath.stat().st_size
                    self.logger.info(f"✅ Download concluído: {filename} ({file_size} bytes)")

                    return self._success_response(
                        video_path=str(filepath),
                        filename=filename,
                        description="Vídeo do Instagram (Captura Avançada)",
                        shortcode=shortcode
                    )

            return self._error_response(f"URL não acessível: {test_response.status_code}")

        except Exception as e:
            return self._error_response(f"Erro no download da URL: {str(e)}")

    def _extract_shortcode(self, url: str) -> str:
        """Extrai shortcode da URL"""
        try:
            clean_url = url.split('?')[0].rstrip('/')
            parts = clean_url.split('/')

            for part in reversed(parts):
                if part and part not in ['', 'reel', 'p', 'tv']:
                    return part
            return "unknown"
        except:
            return "unknown"

    def close(self):
        """Fecha o browser"""
        if self.driver:
            self.driver.quit()
            self.logger.info("🔚 Browser fechado")

    def _success_response(self, video_path: str, filename: str, description: str, shortcode: str) -> Dict:
        return {
            "status": "success",
            "message": "Download via Captura Avançada concluído",
            "video_path": video_path,
            "filename": filename,
            "description": description,
            "shortcode": shortcode
        }

    def _error_response(self, message: str) -> Dict:
        return {
            "status": "error",
            "message": message,
            "video_path": None,
            "filename": None,
            "description": None,
            "shortcode": None
        }