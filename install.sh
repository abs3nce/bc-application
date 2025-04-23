#!/bin/bash

set -e

python3 -m venv .venv
echo "Virtual environment '.venv' created."

source .venv/bin/activate

if [ -f requirements.txt ]; then
    pip install -r requirements.txt
    echo "Dependencies installed from requirements.txt."
else
    echo "No requirements.txt found."
fi

install_graphviz() {
    echo "Installing Graphviz system-wide..."

    if command -v apt &> /dev/null; then
        sudo apt update && sudo apt install -y graphviz
    elif command -v dnf &> /dev/null; then
        sudo dnf install -y graphviz
    elif command -v yum &> /dev/null; then
        sudo yum install -y graphviz
    elif command -v pacman &> /dev/null; then
        sudo pacman -Sy --noconfirm graphviz
    elif command -v zypper &> /dev/null; then
        sudo zypper install -y graphviz
    elif command -v brew &> /dev/null; then
        brew install graphviz
    else
        echo "Package manager not recognized. Please install Graphviz manually."
        return 1
    fi

    echo "Graphviz installed."
}

install_graphviz

echo "Dependencies successfully installed, start program by running \"source .venv/bin/activate && reflex run\" in the terminal"
