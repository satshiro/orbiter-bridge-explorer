#!/usr/bin/env python3
"""
Orbiter Finance - Reverse Transaction Tracker
Trova la transazione SORGENTE partendo dall'hash di ARRIVO.

Uso: python3 orbiter_tracker.py <tx_hash_arrivo>
"""

import sys
import json
import urllib.request
import urllib.error
from datetime import datetime

API_BASE = "https://api.orbiter.finance"

def fmt_amount(amount, symbol):
    if not amount or amount == "0":
        return "---"
    try:
        return "{:.6f} {}".format(float(amount), symbol or "").strip()
    except Exception:
        return "{} {}".format(amount, symbol or "").strip()

def fmt_date(ts):
    if not ts:
        return "---"
    try:
        return datetime.fromtimestamp(int(ts)).strftime("%d/%m/%Y %H:%M:%S")
    except Exception:
        return str(ts)

def fetch(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print("Errore HTTP {}: {}".format(e.code, e.reason))
        sys.exit(1)
    except urllib.error.URLError as e:
        print("Errore di rete: {}".format(e.reason))
        sys.exit(1)

def get_receiver_from_hash(tx_hash):
    print("Passo 1: cerco info sulla tx di arrivo...")
    data = fetch("{}/transaction/{}".format(API_BASE, tx_hash))
    if data.get("status") == "success" and data.get("result"):
        r = data["result"]
        return r.get("targetAddress") or r.get("receiver")
    return None

def find_source_in_history(address, target_hash):
    print("Passo 2: cerco nella history di {}...".format(address))
    data = fetch("{}/transaction/address/{}".format(API_BASE, address))
    if data.get("status") != "success" or not data.get("result"):
        return None
    rows = data["result"].get("rows", [])
    target_hash_lower = target_hash.lower()
    for row in rows:
        if (row.get("targetId") or "").lower() == target_hash_lower:
            return row
    return None

def print_result(row, target_hash):
    print()
    print("=" * 56)
    print("  ORBITER - ORIGINE DELLA TRANSAZIONE")
    print("=" * 56)
    print("  Tx arrivo          : {}...{}".format(target_hash[:10], target_hash[-8:]))
    print("-" * 56)
    source_id = row.get("sourceId", "---")
    print("  Tx partenza        : {}".format(source_id))
    print("  Chain partenza     : {}".format(row.get("sourceChain", "---")))
    print("  Importo inviato    : {}".format(fmt_amount(row.get("sourceAmount"), row.get("sourceSymbol"))))
    print("-" * 56)
    print("  Chain arrivo       : {}".format(row.get("targetChain", "---")))
    print("  Importo ricevuto   : {}".format(fmt_amount(row.get("targetAmount"), row.get("targetSymbol"))))
    print("-" * 56)
    print("  Mittente           : {}".format(row.get("sourceAddress", "---")))
    print("  Destinatario       : {}".format(row.get("targetAddress", "---")))
    print("  Data partenza      : {}".format(fmt_date(row.get("sourceTime"))))
    print("  Data arrivo        : {}".format(fmt_date(row.get("targetTime"))))
    print("=" * 56)

    explorers = {
        "1":     "https://etherscan.io/tx/",
        "10":    "https://optimistic.etherscan.io/tx/",
        "56":    "https://bscscan.com/tx/",
        "137":   "https://polygonscan.com/tx/",
        "42161": "https://arbiscan.io/tx/",
        "43114": "https://snowtrace.io/tx/",
        "8453":  "https://basescan.org/tx/",
        "324":   "https://explorer.zksync.io/tx/",
        "59144": "https://lineascan.build/tx/",
    }
    source_chain = str(row.get("sourceChain", ""))
    base = explorers.get(source_chain)
    if base and source_id and source_id != "---":
        print()
        print("  Vedi su explorer:")
        print("  {}{}".format(base, source_id))
    print()

def main():
    if len(sys.argv) < 2:
        print()
        print("Uso: python3 orbiter_tracker.py <tx_hash_arrivo>")
        print()
        sys.exit(0)

    target_hash = sys.argv[1].strip()

    receiver = get_receiver_from_hash(target_hash)

    if not receiver:
        print("Non trovo il destinatario dall'hash. Inserisci manualmente l'indirizzo wallet del destinatario:")
        receiver = input("Indirizzo: ").strip()

    if not receiver:
        print("Indirizzo non fornito, uscita.")
        sys.exit(1)

    row = find_source_in_history(receiver, target_hash)

    if not row:
        print()
        print("Transazione non trovata nella history.")
        print("Possibili cause:")
        print("  - La tx e' piu' vecchia di 6 mesi (limite API Orbiter)")
        print("  - L'hash non e' una tx in arrivo da Orbiter")
        print()
        sys.exit(1)

    print_result(row, target_hash)

if __name__ == "__main__":
    main()
