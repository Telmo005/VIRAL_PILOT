import os

# Este script renomeia todos os arquivos de um diretório substituindo o texto antes do "-"
# por "😹 Só Podia Dar Nisso… 🙉" e atualiza todos os arquivos .txt, colocando na primeira linha
# "😹 Só Podia Dar Nisso… 🙉" e na segunda linha "Só Podia Dar 🙉 - Nisso Gostou Então segue e deixa aquele like 😎👍"


# Caminho do diretório onde estão os arquivos
diretorio = os.getcwd()

# Texto a inserir/renomear
novo_nome_prefixo = "Só Podia Dar Nisso… 🙉😹"
primeira_linha_txt = "Só Podia Dar Nisso… 🙉😹"
segunda_linha_txt = "😹🙉 Só Podia Dar Nisso  - Gostou Então segue e deixa aquele like 😎👍"

# 1️⃣ Renomear todos os arquivos
for filename in os.listdir(diretorio):
    if "-" in filename:
        partes = filename.split("-", 1)  # Divide apenas no primeiro "-"
        novo_nome = f"{novo_nome_prefixo} - {partes[1]}"
        os.rename(os.path.join(diretorio, filename), os.path.join(diretorio, novo_nome))

# 2️⃣ Editar arquivos .txt
for filename in os.listdir(diretorio):
    if filename.lower().endswith(".txt"):
        caminho_txt = os.path.join(diretorio, filename)

        # Lê conteúdo existente
        with open(caminho_txt, "r", encoding="utf-8") as f:
            conteudo_antigo = f.readlines()

        # Cria novo conteúdo
        novo_conteudo = [primeira_linha_txt + "\n", segunda_linha_txt + "\n"]

        # Mantém o restante do conteúdo, se houver
        if len(conteudo_antigo) > 0:
            novo_conteudo.extend(conteudo_antigo[2:])  # Começa do índice 2

        # Escreve de volta
        with open(caminho_txt, "w", encoding="utf-8") as f:
            f.writelines(novo_conteudo)

print("Renomeação e edição de .txt concluídas!")
