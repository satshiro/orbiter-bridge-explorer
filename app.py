import os
import json
import urllib.request
import urllib.error
from flask import Flask, render_template, jsonify

app = Flask(__name__)

API_BASE = "https://api.orbiter.finance"

EXPLORERS = {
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

def fetch(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/trace/<path:tx_hash>")
def trace(tx_hash):
    tx_hash = tx_hash.strip()
    try:
        # Step 1: get receiver from hash
        data = fetch(f"{API_BASE}/transaction/{tx_hash}")
        receiver = None
        if data.get("status") == "success" and data.get("result"):
            r = data["result"]
            receiver = r.get("targetAddress") or r.get("receiver")

        if not receiver:
            return jsonify({"error": "Transazione non trovata. Controlla l'hash o inserisci manualmente l'indirizzo destinatario."}), 404

        # Step 2: search in history
        history = fetch(f"{API_BASE}/transaction/address/{receiver}")
        if history.get("status") != "success" or not history.get("result"):
            return jsonify({"error": "Nessuna history trovata per questo indirizzo."}), 404

        rows = history["result"].get("rows", [])
        found = None
        for row in rows:
            if (row.get("targetId") or "").lower() == tx_hash.lower():
                found = row
                break

        if not found:
            return jsonify({"error": "Transazione non trovata nella history. Potrebbe essere più vecchia di 6 mesi."}), 404

        source_chain = str(found.get("sourceChain", ""))
        explorer_base = EXPLORERS.get(source_chain, "")
        source_id = found.get("sourceId", "")

        return jsonify({
            "arrival_hash":    tx_hash,
            "source_id":       source_id,
            "source_chain":    source_chain,
            "source_amount":   found.get("sourceAmount"),
            "source_symbol":   found.get("sourceSymbol"),
            "target_chain":    str(found.get("targetChain", "")),
            "target_amount":   found.get("targetAmount"),
            "target_symbol":   found.get("targetSymbol"),
            "sender":          found.get("sourceAddress"),
            "receiver":        found.get("targetAddress"),
            "source_time":     found.get("sourceTime"),
            "target_time":     found.get("targetTime"),
            "explorer_url":    f"{explorer_base}{source_id}" if explorer_base and source_id else None,
        })

    except urllib.error.HTTPError as e:
        return jsonify({"error": f"Errore API Orbiter: {e.code} {e.reason}"}), 502
    except urllib.error.URLError as e:
        return jsonify({"error": f"Errore di rete: {e.reason}"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
