#!/usr/bin/env bash

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "===================================="
echo " Toolkit - Inicialização Linux"
echo "===================================="
echo ""
echo "Verificando dependências obrigatórias..."
echo ""

if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "Erro: este inicializador é apenas para Linux."
    exit 1
fi

if ! command -v apt-get >/dev/null 2>&1; then
    echo "Erro: este instalador inicial usa apt/apt-get."
    echo "Distribuições sem apt ainda não são suportadas nesta versão."
    exit 1
fi

DEPS=(
    python3
    python3-venv
    python3-pip
    git
    xdg-utils
    curl
    iproute2
    dnsutils
    procps
)

MISSING=()
for dep in "${DEPS[@]}"; do
    if ! command -v "$dep" >/dev/null 2>&1; then
        MISSING+=("$dep")
    fi
done

if [ ${#MISSING[@]} -eq 0 ]; then
    echo "Todas as dependências do sistema já estão instaladas."
else
    echo "Dependências faltando: ${MISSING[*]}"
    echo ""
    echo "Permissão sudo pode ser solicitada para instalar dependências do sistema."
    sudo -v

    echo ""
    echo "Atualizando lista de pacotes..."
    sudo apt-get update

    echo ""
    echo "Instalando dependências obrigatórias do sistema..."
    sudo apt-get install -y "${MISSING[@]}"
fi

echo ""
echo "Dependências do sistema verificadas."
echo ""

if [ ! -f "setup/linux/setup_linux.py" ]; then
    echo "Erro: setup/linux/setup_linux.py não encontrado."
    exit 1
fi

echo "Executando setup interno do Toolkit..."
python3 setup/linux/setup_linux.py

echo ""
echo "===================================="
echo " Dependências instaladas."
echo " Você está rodando o Toolkit local."
echo "===================================="
echo ""

if [ ! -f "core/launcher/start_linux.py" ]; then
    echo "Erro: core/launcher/start_linux.py não encontrado."
    exit 1
fi

echo "Iniciando Toolkit local..."
python3 core/launcher/start_linux.py
