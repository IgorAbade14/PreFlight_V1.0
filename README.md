# 🛫 PreFlight CLI

Valide seu código, arquivos obrigatórios e dependências localmente antes que a pipeline no GitHub Actions quebre.

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54) ![GitHub Actions](https://img.shields.io/badge/github%20actions-%232671E5.svg?style=for-the-badge&logo=githubactions&logoColor=white) [![PreFlight Pipeline Test](https://github.com/IgorAbade14/PreFlight_V1.0/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/IgorAbade14/PreFlight_V1.0/actions/workflows/ci-cd.yml)

## 🎯 Objetivo

O PreFlight é uma ferramenta de linha de comando escrita em Python, criada com o conceito de Shift-Left Testing.

A ideia é simples: agir como um "cão de guarda" na sua máquina antes de qualquer commit ser enviado ao repositório remoto. Ele verifica a estrutura do projeto, a integridade do arquivo de dependências, a sintaxe de workflows YAML e automatiza o fluxo de Git.

Se algo estiver incorreto, a CLI interrompe o processo e evita que erros cheguem ao repositório remoto.

---

## ⚙️ Stack tecnológica

- Linguagem: Python 3.11+
- Processamento de dados e formatos: JSON, YAML
- Integração com sistema: os, sys, subprocess, datetime
- Controle de versionamento: Git e GitHub Actions
- CLI Development

---

## 🏗️ Arquitetura

O fluxo do PreFlight é dividido em etapas bem definidas:

```text
[Entrada CLI] → [Carregar regras do rules.json]
                 ↓
        [Validar arquivos obrigatórios]
                 ↓
      [Validar dependências e sintaxe YAML]
                 ↓
      [Registrar aprovação / payload]
                 ↓
      [Automação Git: add, commit e push]
                 ↓
           [Repositório remoto GitHub]
                 ↓
          [GitHub Actions Runner]
                 ↓
           [Pipeline Approved ✅]
```

---

## 🚀 Como usar

### 1. Adicione os arquivos ao seu projeto

Copie os arquivos principais para a raiz do repositório:

- main.py
- rules.json

### 2. Configure o ambiente Git.

Use o **git init** No arquivo main.py na linha **166**, defina a URL do repositório remoto ou use a variável de ambiente:

```python
remote_url = os.getenv("PREFLIGHT_REMOTE_URL", "https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git")
```

### 4. Altere e modifique o ci-cd.yml a sua maneira 

O yaml ci/cd no workflows é um criado de forma padronizada para realizar teste básico do programa, mude de acordo com o objetivo de seu programa.

### 5. Execute a CLI

No terminal, rode:

```bash
python main.py "feat: adiciona nova funcionalidade"
```

Se tudo estiver correto, a CLI gera a aprovação e faz o push automaticamente.

---

## 📋 Requisitos

Antes de usar, certifique-se de ter:

- Python 3.11+ instalado
- Git configurado globalmente com user.name e user.email
- Dependência Python instalada:

```bash
pip install pyyaml
```

ou

```bash
pip install -r requirements.txt
```

---

## 📂 Estrutura do projeto

```text
.
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── config/
├── main.py
├── rules.json
├── requirements.txt
└── README.md
```

---

## 💡 Motivação para a criação do projeto.

Em muitos fluxos de desenvolvimento, commits são enviados apenas para testar se a pipeline vai passar, algo que era bem comum eu acabar passando sempre quando eu estou nas etapas finais de desenvolvimento de projetos. Isso acabou gerando em mim, como também acontece para muitos profissionais:

- poluição no histórico de commits;
- desperdício de tempo e minutos de runners;
- falhas simples que poderiam ser evitadas localmente.

O PreFlight nasceu para levar essa validação para a máquina do desenvolvedor, de forma automatizada e defensiva, onde ela se tornar uma ferramenta de automação permanente para poder reduzir ainda mais o tempo perdido no desenvolvimento e nas operações.

---

## 🧠 Aprendizados

Durante o desenvolvimento deste projeto, foram consolidados conceitos importantes de Engenharia de Software e DevOps, como:

- cultura Shift-Left;
- automação com Python e subprocess;
- validação semântica e sintática;
- tratamento de exceções e resiliência em cenários de erro.

---

## 📜 Licença

Este projeto está sob a licença MIT. Sinta-se à vontade para clonar, adaptar e utilizar em seus próprios projetos.

---

## 🏭 Laboratório de testes

https://github.com/IgorAbade14/PreFlight-Test

---

## 👨‍💻 Desenvolvido por:

Igor Abade - DevOps

[![GitHub](https://shields.io)](https://github.com/IgorAbade14)
[![LinkedIn](https://shields.io)](https://www.linkedin.com/in/igorabade14/)



