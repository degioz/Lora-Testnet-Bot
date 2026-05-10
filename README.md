# Lora Testnet Bot 🤖

Automated daily bot for [Lora Testnet](https://testnet.lora.finance), built by **DEGIO**.

Runs every 24 hours — performs faucet claim, token approve, and open position automatically.

---

## Features

- ✅ Faucet claim automation
- ✅ Token approve automation
- ✅ Open position automation
- ✅ Multi-wallet support
- ✅ Optional proxy support
- ✅ Loops every 24 hours automatically

---

## Requirements

- Python 3.8+
- pip packages (see `requirements.txt`)

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/lora-testnet-bot.git
cd lora-testnet-bot
pip install -r requirements.txt
```

---

## Configuration

### 1. `keys.txt` — Private Keys (required)

One Ethereum private key per line:

```
0xYOUR_PRIVATE_KEY_1
0xYOUR_PRIVATE_KEY_2
```

> ⚠️ **Never share your private keys or commit `keys.txt` to GitHub.** It is already in `.gitignore`.

### 2. `proxy.txt` — Proxies (optional)

One proxy per line:

```
http://user:pass@host:port
socks5://user:pass@host:port
ip:port
```

Leave the file empty or omit it entirely to run without proxies.

---

## RPC Configuration

Before running, update the RPC URL in `bot.py`:

1. Go to [Alchemy](https://www.alchemy.com) and create a free account
2. Create a new app → select **MegaETH Testnet**
3. Copy your RPC URL
4. Open `bot.py`:

```bash
nano bot.py
```

5. Find this line and replace with your RPC URL:

```python
RPC_URL = "https://megaeth-testnet.g.alchemy.com/v2/YOUR_API_KEY"
```

6. Save: `Ctrl+O` → `Enter` → `Ctrl+X`

---

## Usage

```bash
python3 bot.py  or  python bot.py
```

The bot will:
1. Run immediately on start
2. Repeat every 24 hours automatically

---

## Running in Background

**Linux/macOS (screen):**
```bash
screen -S lora
python3 bot.py
# Detach: Ctrl+A then D
# Reattach: screen -r lora
```

**Linux (nohup):**
```bash
nohup python3 bot.py > bot.log 2>&1 &
```

---

## File Structure

```
lora-testnet-bot/
├── bot.py               # Main bot script
├── keys.txt             # Private keys (not committed)
├── proxy.txt            # Proxies (not committed, optional)
├── keys.example.txt     # Sample keys format
├── proxy.example.txt    # Sample proxy format
├── requirements.txt
└── README.md
```

---

## Disclaimer

This bot is for educational purposes only. Use at your own risk. The author is not responsible for any loss of funds or account bans. Always keep your private keys safe.

---

## License

MIT License
