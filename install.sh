#!/bin/bash

set -e

python3 -m venv .venv
echo "Virtuálne prostredie vytvorené."

source .venv/bin/activate

if [ -f requirements.txt ]; then
    pip install -r requirements.txt
    echo "Závislosti zo súboru requirements.txt nainštalované."
else
    echo "Súbor requirements.txt obsahujúci závislosti nebol nájdený."
fi

install_graphviz() {
    echo "Installing Graphviz dependency system-wide..."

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
        echo "Správca balíčkov nebol rozpoznaný. Pre správny beh aplikácie, prosím nainštalujte balík \"Graphviz\" manuálne."
        return 1
    fi

    echo "Balíček \"Graphviz\" bol úspešne nainštalovaný."
}

install_graphviz

echo "Všetky závislosti boli úspešne nainštalované."
echo "Pre spustenie aplikácie, zavolajte príklaz \"source .venv/bin/activate && reflex run\" v termináli v koreňovom adresári projektu."
echo "Teraz je možné v preferovanom prehliadači otvoriť stránku http://localhost:3000, kde sa nachádza rozhranie aplikácie."
