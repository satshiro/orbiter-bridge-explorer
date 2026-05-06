# Orbiter Finance Reverse Transaction Tracker

A lightweight Python CLI tool to trace the **origin** of a bridge transaction on [Orbiter Finance](https://orbiter.finance) — starting from the **arrival tx hash** and working backwards to find the source chain, amount, sender, and transaction.

No dependencies. No API key required. Just Python 3.

---

## The problem it solves

When you receive funds bridged via Orbiter, you only see the arrival transaction on the destination chain. This tool lets you answer:

- Where did these funds come from?
- Which chain were they sent from?
- What was the original transaction hash?

---

## How it works

1. Queries `GET /transaction/{hash}` to extract the recipient address
2. Queries `GET /transaction/address/{address}` to fetch the recipient's transaction history
3. Finds the entry where `targetId` matches your arrival hash
4. Extracts and displays the source transaction details + direct explorer link

---

## Requirements

- Python 3.6+
- No external libraries needed (uses stdlib only)

---

## Usage

```bash
python3 orbiter_tracker.py <arrival_tx_hash>
```

### Example

```bash
python3 orbiter_tracker.py 0x9beb40361c2d0d62455f6be5fa26642227bc031a202a7a1d55e8c30c6fcbe301
```

### Output

```
========================================================
  ORBITER - ORIGINE DELLA TRANSAZIONE
========================================================
  Tx arrivo          : 0x9beb4036...be301
--------------------------------------------------------
  Tx partenza        : 0xabc123...
  Chain partenza     : 42161 (Arbitrum)
  Importo inviato    : 0.050000 ETH
--------------------------------------------------------
  Chain arrivo       : 1 (Ethereum)
  Importo ricevuto   : 0.049800 ETH
--------------------------------------------------------
  Mittente           : 0xSenderAddress...
  Destinatario       : 0xReceiverAddress...
  Data partenza      : 12/04/2025 14:32:01
  Data arrivo        : 12/04/2025 14:35:44
========================================================

  Vedi su explorer:
  https://arbiscan.io/tx/0xabc123...
```

---

## Supported chains

| Chain ID | Network |
|----------|---------|
| 1 | Ethereum |
| 10 | Optimism |
| 56 | BNB Chain |
| 137 | Polygon |
| 42161 | Arbitrum One |
| 43114 | Avalanche |
| 8453 | Base |
| 324 | zkSync Era |
| 59144 | Linea |

---

## Limitations

- Orbiter's API only retains transaction history for the **last 6 months**
- If the recipient address cannot be resolved automatically from the hash, the script will prompt you to enter it manually

---

## API Reference

Built on top of the [Orbiter Finance REST API](https://docs.orbiter.finance/developer/rest-api/api-reference).

---

## License

MIT

