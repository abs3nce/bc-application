# Demonštrácia pokročilých algoritmov pre tvorbu multiagentných koalícií
- Bakalárska práca
- Autor: Jakub Vodrážka
- Vedúci práce: doc. Ing. František Zbořil PhD.

## Návod na inštaláciu a spustenie:

Testované na `Linux Mint 22.1` a `Linux EndeavourOS Gallileo`


### Nutné balíčky:

1. `Python 3.12.3`
2. `pip 24.0`
3. `Graphviz 2.43.0`
 
### Postup inštalácie:
1. Vytvorenie virtuálneho prostredia v koreňovom adresári:
```bash
python3 -m venv .venv
```
2. Aktivácia virtuálneho prostredia:
```bash
# Windows
.venv\Scripts\activate
# Linux
source .venv/bin/activate
```
3. Inštalácia potrebných balíčkov v rámci virtuálneho prostredia:
```bash
pip install -r requirements.txt
```
4. Spustenie aplikácie:
```bash
reflex run
```
5. Rozhranie aplikácie je možné navštíviť v prehliadači na adrese
`localhost:3000`

