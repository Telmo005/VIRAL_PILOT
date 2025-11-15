import os
import re

# Mensagem a usar
message = "Gostou Então segue e deixa aquele like 😎👍"

# Diretório raiz
root_dir = "./"  # ajuste conforme necessário

# Regex para identificar o padrão YYYY-MM-DD_HH-MM-SS_UTC
pattern = re.compile(r"^\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_UTC$")

# Função para limpar caracteres inválidos no Windows
def sanitize_filename(name):
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    return name

def rename_and_edit_files(root_dir):
    for dirpath, dirnames, filenames in os.walk(root_dir):
        for filename in filenames:
            name, ext = os.path.splitext(filename)
            old_path = os.path.join(dirpath, filename)

            if pattern.match(name):
                # Novo nome
                new_filename = f"{message} - {filename}"
                new_filename = sanitize_filename(new_filename)  # Limpa caracteres inválidos
                new_path = os.path.join(dirpath, new_filename)

                try:
                    os.rename(old_path, new_path)
                    print(f"Renomeado: {old_path} -> {new_path}")
                except Exception as e:
                    print(f"Erro ao renomear {old_path}: {e}")
                    continue

                # Se for TXT, escreve as duas linhas no início
                if ext.lower() == ".txt":
                    try:
                        with open(new_path, "w", encoding="utf-8") as f:
                            f.write(message + "\n")
                            f.write(message + "\n")
                        print(f"Editado conteúdo do TXT: {new_path}")
                    except Exception as e:
                        print(f"Erro ao editar {new_path}: {e}")

# Executa
rename_and_edit_files(root_dir)
