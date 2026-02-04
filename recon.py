# =========================
# IMPORTAÇÕES
# =========================

# subprocess permite executar comandos do sistema operacional
# (como whois, dig, nmap, subfinder, amass)
import subprocess

# os é usado para interagir com o sistema de arquivos
# aqui, para criar diretórios
import os

# sys fornece acesso a funções do sistema
# usamos sys.exit() para encerrar o programa corretamente
import sys

# datetime é usado para gerar um timestamp
# isso ajuda a organizar os resultados por data/hora
from datetime import datetime


# =========================
# ENTRADA DO USUÁRIO
# =========================

# Solicita ao usuário que informe o alvo (domínio ou IP)
# input() sempre retorna uma string
target = input("Digite o domínio ou IP alvo: ").strip()

# .strip() remove espaços extras no início e no fim
# Ex: "  exemplo.com  " -> "exemplo.com"

# Verifica se o usuário não digitou nada
if not target:
    # Exibe mensagem de erro
    print("[-] Nenhum alvo informado.")
    
    # Encerra o script com código de erro (1)
    # Código diferente de 0 indica falha
    sys.exit(1)


# =========================
# CRIAÇÃO DO DIRETÓRIO DE SAÍDA
# =========================

# Gera um timestamp no formato AAAAMMDD_HHMMSS
# Exemplo: 20260103_051230
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# Define o diretório onde os resultados serão salvos
# Inclui o nome do alvo e o timestamp
output_dir = f"output/{target}_{timestamp}"

# Cria o diretório no sistema
# exist_ok=True evita erro caso o diretório já exista
os.makedirs(output_dir, exist_ok=True)


# =========================
# FUNÇÃO PARA EXECUTAR COMANDOS
# =========================

def run_command(command, output_file):
    """
    Executa um comando no sistema operacional
    e salva a saída (stdout e stderr) em um arquivo.
    
    command: lista com o comando e seus argumentos
             Ex: ["nmap", "-sn", "192.168.1.0/24"]
    
    output_file: caminho do arquivo onde o resultado será salvo
    """

    # Exibe no terminal qual comando está sendo executado
    # ' '.join(command) transforma a lista em texto legível
    print(f"[+] Executando: {' '.join(command)}")

    try:
        # Executa o comando
        result = subprocess.run(
            command,
            capture_output=True,  # captura stdout e stderr
            text=True             # converte bytes em string
        )

        # Abre (ou cria) o arquivo de saída em modo escrita
        with open(output_file, "w") as f:
            # Escreve a saída padrão do comando (stdout)
            f.write(result.stdout)

            # Se houver erros ou avisos (stderr),
            # eles também são salvos no arquivo
            if result.stderr:
                f.write("\n[STDERR]\n")
                f.write(result.stderr)

    except Exception as e:
        # Caso ocorra algum erro inesperado
        # (ex: ferramenta não instalada)
        print(f"[-] Erro ao executar comando: {e}")


# =========================
# EXECUÇÃO DAS FERRAMENTAS
# =========================

# WHOIS
# Consulta informações administrativas do domínio/IP
run_command(
    ["whois", target],
    f"{output_dir}/whois.txt"
)

# DIG
# Consulta registros DNS do alvo
# ANY tenta retornar múltiplos tipos de registros
run_command(
    ["dig", target, "ANY"],
    f"{output_dir}/dig.txt"
)

# SUBFINDER
# Enumeração passiva de subdomínios
# -d define o domínio
# -silent remove banners e mensagens extras
run_command(
    ["subfinder", "-d", target, "-silent"],
    f"{output_dir}/subfinder.txt"
)

# AMASS
# Enumeração DNS mais avançada
# -passive evita interação direta com o alvo
run_command(
    ["amass", "enum", "-passive", "-d", target],
    f"{output_dir}/amass.txt"
)

# NMAP -sn
# Descoberta de hosts ativos (ping sweep)
# Não realiza scan de portas
run_command(
    ["nmap", "-sn", target],
    f"{output_dir}/nmap_hosts.txt"
)

# NMAP -sV
# Enumeração de serviços e versões
# Envia probes para identificar software e versão
run_command(
    ["nmap", "-sV", target],
    f"{output_dir}/nmap_services.txt"
)


# =========================
# FINALIZAÇÃO
# =========================

# Mensagem indicando que o processo terminou
print("\n[✓] Reconhecimento concluído.")

# Informa ao usuário onde os arquivos foram salvos
print(f"[✓] Resultados salvos em: {output_dir}")
