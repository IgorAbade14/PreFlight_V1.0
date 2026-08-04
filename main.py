# =========================================================
# 📥 BLOCO 1: IMPORTS & DEFINIÇÃO DE CAMINHOS NATIVOS
# =========================================================
import json
import os
import subprocess
import sys
from datetime import datetime
import yaml


# =========================================================
# ⚙️ BLOCO 2: CARREGAMENTO DE REGRAS (rules.json)
# =========================================================
def carregar_regras(diretorio_base: str) -> dict:
    print("  └─ ⚙️ [1/4] Carregando regras do rules.json...")

    try:
        with open(os.path.join(diretorio_base, "rules.json"), "r", encoding="utf-8") as f:
            regras = json.load(f)
        print("     ✅ Regras carregadas com sucesso!")
        return regras
    except (FileNotFoundError, json.JSONDecodeError):
        print("     🚨 Erro: O arquivo rules.json não foi encontrado ou está corrompido.")
        raise SystemExit(1) from None


# =========================================================
# 📂 BLOCO 3: VALIDAÇÃO DE ARQUIVOS OBRIGATÓRIOS
# =========================================================
def validar_arquivos(regras: dict, diretorio_base: str) -> None:
    print("  └─ 📂 [2/4] Verificando arquivos obrigatórios...")

    for arquivo in regras.get("arquivos_obrigatorios", []):
        caminho_arquivo = os.path.join(diretorio_base, arquivo)
        if not os.path.isfile(caminho_arquivo):
            print(f"     🚨 Erro: O arquivo obrigatório '{arquivo}' não foi encontrado.")
            raise SystemExit(1)

    print("     ✅ Todos os arquivos obrigatórios foram encontrados!")

def validar_requirements(diretorio_base: str) -> None:
    caminho_req = os.path.join(diretorio_base, "requirements.txt")
    if os.path.exists(caminho_req):
        print("  └─ 📦 Validando integridade do requirements.txt...")
        try:
            # Roda uma simulação (dry-run) do pip para checar se os pacotes existem no PyPI
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "--dry-run", "-r", caminho_req],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True
            )
            print("     ✅ Todas as dependências do requirements.txt são válidas!")
        except subprocess.CalledProcessError as err:
            print(f"     🚨 Erro: Dependência inválida ou não encontrada no requirements.txt:\n{err.stderr}")
            raise SystemExit(1)


# =========================================================
# 🔍 BLOCO 4: VALIDAÇÃO DE SINTAXE DOS WORKFLOWS YAML
# =========================================================
def validar_yaml(regras: dict, diretorio_base: str) -> None:
    print("  └─ 🔍 [3/4] Validando sintaxe dos workflows YAML...")

    if regras.get("validar_sintaxe_yaml"):
        pasta_workflows = os.path.join(diretorio_base, ".github", "workflows")

        if os.path.isdir(pasta_workflows):
            for arquivo in os.listdir(pasta_workflows):
                if arquivo.endswith(".yml") or arquivo.endswith(".yaml"):
                    caminho_yaml = os.path.join(pasta_workflows, arquivo)
                    try:
                        with open(caminho_yaml, "r", encoding="utf-8") as f:
                            yaml.safe_load(f)
                    except yaml.YAMLError as err:
                        print(f"     🚨 Erro de sintaxe no arquivo YAML '{arquivo}':\n{err}")
                        raise SystemExit(1) from None
            print("     ✅ Todos os arquivos YAML estão com a sintaxe perfeita!")
        else:
            print("     ⚠️ Pasta .github/workflows não encontrada, pulando validação YAML.")
    else:
        print("     ℹ️ Validação YAML desativada no rules.json.")


# =========================================================
# 📝 BLOCO 5: REGISTRO DE LOG E PAYLOAD DE APROVAÇÃO
# =========================================================
def executar_validacoes(diretorio_base: str) -> dict:
    regras = carregar_regras(diretorio_base)
    validar_arquivos(regras, diretorio_base)
    validar_requirements(diretorio_base)
    validar_yaml(regras, diretorio_base)

    print("  └─ 📝 [4/4] Gerando registro de aprovação...")

    agora = datetime.now()
    timestamp = agora.strftime("%Y_%m_%d_%H%M")

    payload = {
        "timestamp": timestamp,
        "projeto": regras.get("nome_projeto", "Desconhecido"),
        "arquivos_obrigatorios": regras.get("arquivos_obrigatorios", []),
        "validar_sintaxe_yaml": regras.get("validar_sintaxe_yaml", False),
        "status": "APROVADO",
    }

    print(f"\n✅ [PreFlight] TODAS AS VALIDAÇÕES PASSARAM ÀS {timestamp}!")
    return payload


# =========================================================
# 🚀 BLOCO 6: AUTOMAÇÃO DE GIT (subprocess)
# =========================================================
def executar_git(diretorio_base: str, mensagem_commit: str) -> None:
    print("\n✈️ [PreFlight] Tudo aprovado! Verificando ambiente Git...")

    try:
        subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=diretorio_base,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        print("⚠️ O diretório não está sob controle do Git. Pulando automação Git.")
        return

    status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=diretorio_base,
        check=True,
        capture_output=True,
        text=True,
    )

    if not status.stdout.strip():
        print("ℹ️ Nenhuma alteração pendente para commit. Pulando automação Git.")
        return

    try:
        subprocess.run(["git", "add", "-A"], cwd=diretorio_base, check=True)
    except subprocess.CalledProcessError:
        print("⚠️ Falha ao preparar alterações no Git.")
        return

    try:
        subprocess.run(
            ["git", "commit", "-m", mensagem_commit],
            cwd=diretorio_base,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        output = exc.stdout or ""
        if "user.name" in output or "user.email" in output:
            print("⚠️ Configure user.name e user.email do Git para criar commits localmente.")
        else:
            print("⚠️ Falha ao criar commit local.")
        return

    remote_url = os.getenv("PREFLIGHT_REMOTE_URL", "https://github.com/IgorAbade14/PreFlight_V1.0.git")

    try:
        remote_atual = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=diretorio_base,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

        if remote_atual != remote_url:
            subprocess.run(
                ["git", "remote", "set-url", "origin", remote_url],
                cwd=diretorio_base,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            print(f"✅ Remote 'origin' atualizado para: {remote_url}")
        else:
            print("✅ Remote 'origin' já está configurado.")
    except subprocess.CalledProcessError:
        subprocess.run(
            ["git", "remote", "add", "origin", remote_url],
            cwd=diretorio_base,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"✅ Remote 'origin' adicionado com a URL: {remote_url}")

    branch = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=diretorio_base,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()

    target_ref = branch if branch else "HEAD"

    try:
        subprocess.run(["git", "push", "-u", "origin", target_ref], cwd=diretorio_base, check=True)
        print("\n🎉 PUSH REALIZADO COM SUCESSO! Código validado e publicado!")
    except subprocess.CalledProcessError:
        print("⚠️ Falha ao enviar o push para o remoto. Verifique a conexão e as credenciais.")


# =========================================================
# ▶️ BLOCO 7: PONTO DE ENTRADA
# =========================================================
def main() -> None:
    print("🛫 [PreFlight] Iniciando validações pré-flight...")
    diretorio_base = os.path.dirname(os.path.abspath(__file__))
    mensagem_commit = sys.argv[1] if len(sys.argv) > 1 else "chore: automacao via PreFlight CLI"

    executar_validacoes(diretorio_base)
    executar_git(diretorio_base, mensagem_commit)


if __name__ == "__main__":
    main()
