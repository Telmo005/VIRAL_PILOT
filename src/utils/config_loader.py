import yaml
from pathlib import Path
from typing import Dict, Any


def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    config_file = Path(config_path)

    if not config_file.exists():
        raise FileNotFoundError(f"Arquivo de configuração não encontrado: {config_path}")

    try:
        with open(config_file, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)

        if config is None:
            raise ValueError("Arquivo de configuração vazio")

        return config

    except yaml.YAMLError as e:
        raise yaml.YAMLError(f"Erro ao ler arquivo YAML: {e}")


def get_links_file_path(config: Dict[str, Any]) -> str:
    return config.get('paths', {}).get('links_file', 'data/input/video_links.txt')