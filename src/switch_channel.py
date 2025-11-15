import shutil
import sys
from pathlib import Path


def switch_channel(channel_name):
    """Alterna entre configurações de diferentes canais"""
    config_dir = Path("config")
    channel_dir = config_dir / channel_name

    if not channel_dir.exists():
        print(f"❌ Canal {channel_name} não encontrado")
        return False

    # Copiar arquivos do canal para a pasta principal
    for file in channel_dir.glob("*"):
        if file.is_file():
            shutil.copy2(file, config_dir / file.name)

    print(f"✅ Canal alterado para: {channel_name}")
    return True


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python switch_channel.py <nome_do_canal>")
        sys.exit(1)

    switch_channel(sys.argv[1])