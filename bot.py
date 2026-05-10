import time
import random
import requests
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from datetime import datetime, timedelta

# ==========================================
# CONFIGURATION & CONSTANTS
# ==========================================

RPC_URL = "https://megaeth-testnet.g.alchemy.com/v2/ap2K7Ym7gZj5YWPwfaD_C1w0zdKfBQHS"
CHAIN_ID = 6343

FAUCET_CONTRACT = "0x816672419221448a6f0952e4043d577cafe78f38"
APPROVE_CONTRACT = "0xf92b4e57f89a3aebc63f7e0fd9c676ec67b4ae7e"
RENT_CONTRACT = "0xeff810eabfe99925ac41f03c71f50b7b1da7ec23"

FAUCET_DATA = "0x1249c58b"
APPROVE_DATA = "0x6ad3ca7d000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000040000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000000010000000000000000000000007e3a0a730baf8da7f6bce4b8862d1766633aac6d000000000000000000000000000000000000000000000000000000000000006000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000010000000000000000000000007e3a0a730baf8da7f6bce4b8862d1766633aac6d000000000000000000000000000000000000000000000000000000000000006000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
RENT_DATA = "0x3012b05c000000000000000000000000000000000000000000000000000000174876e8000000000000000000000000000000000000000000000000000000000000000000"

# ==========================================
# PROXY PARSER
# Supported formats:
#   ip:port
#   ip:port:user:pass
#   user:pass@ip:port
#   http://ip:port
#   http://user:pass@ip:port
#   socks5://ip:port
#   socks5://user:pass@ip:port
#   https://ip:port
#   https://user:pass@ip:port
# ==========================================

def parse_proxy(raw: str):
    raw = raw.strip()
    if not raw:
        return None

    if raw.startswith(("http://", "https://", "socks5://", "socks4://")):
        proxy_url = raw
        return {
            "http": proxy_url,
            "https": proxy_url,
        }

    parts = raw.split(":")
    if len(parts) == 2:
        ip, port = parts
        proxy_url = f"http://{ip}:{port}"
    elif len(parts) == 4:
        try:
            int(parts[1])
            ip, port, user, password = parts
            proxy_url = f"http://{user}:{password}@{ip}:{port}"
        except ValueError:
            user, password, ip, port = parts
            proxy_url = f"http://{user}:{password}@{ip}:{port}"
    elif "@" in raw:
        proxy_url = f"http://{raw}"
    else:
        proxy_url = f"http://{raw}"

    return {
        "http": proxy_url,
        "https": proxy_url,
    }


def load_proxies(filepath="proxy.txt"):
    try:
        with open(filepath, "r") as f:
            lines = [l.strip() for l in f if l.strip()]
        proxies = [parse_proxy(l) for l in lines]
        proxies = [p for p in proxies if p]
        print(f" [PROXY] Loaded {len(proxies)} proxies from {filepath}")
        return proxies
    except FileNotFoundError:
        print(f" [PROXY] '{filepath}' not found — running WITHOUT proxy (direct connection)")
        return []


def build_web3(proxy_dict=None):
    if proxy_dict:
        session = requests.Session()
        session.proxies.update(proxy_dict)
        provider = Web3.HTTPProvider(RPC_URL, session=session)
    else:
        provider = Web3.HTTPProvider(RPC_URL)

    w3 = Web3(provider)
    w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
    return w3


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def send_transaction(w3, private_key, wallet_address, contract_address, data_hex, task_name):
    print(f"   [+] Executing {task_name}...")
    try:
        to_addr = w3.to_checksum_address(contract_address)
        nonce = w3.eth.get_transaction_count(wallet_address)
        txn = {
            "chainId": CHAIN_ID,
            "to": to_addr,
            "data": data_hex,
            "gas": 3000000,
            "maxFeePerGas": w3.to_wei("2", "gwei"),
            "maxPriorityFeePerGas": w3.to_wei("1", "gwei"),
            "nonce": nonce,
        }

        signed_txn = w3.eth.account.sign_transaction(txn, private_key=private_key)

        try:
            tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
        except AttributeError:
            tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)

        print(f"      => Waiting for confirmation (Tx: {w3.to_hex(tx_hash)[:20]}...)")
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

        if receipt.status == 1:
            print(f"      [SUCCESS] {task_name} Completed!")
        else:
            print(f"      [FAILED]  {task_name} Reverted by network.")

    except Exception as e:
        print(f"      [ERROR]   {task_name} Failed: {e}")


# ==========================================
# MAIN EXECUTION LOOP
# ==========================================

def run_all_accounts(proxies):
    print("=" * 60)
    print(f"  Lora Testnet By DEGIO | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    try:
        with open("keys.txt", "r") as f:
            private_keys = [l.strip() for l in f if l.strip()]
    except FileNotFoundError:
        print("[ERROR] 'keys.txt' file not found. Please create keys.txt with one private key per line.")
        return False

    total_accounts = len(private_keys)
    total_proxies = len(proxies)
    print(f" Accounts : {total_accounts}")
    print(f" Proxies  : {total_proxies if total_proxies else 'None (direct connection)'}\n")

    test_proxy = proxies[0] if proxies else None
    w3_test = build_web3(test_proxy)
    if not w3_test.is_connected():
        print("[ERROR] Cannot connect to MegaETH Testnet. Check RPC or proxy.")
        return False

    for index, pk in enumerate(private_keys, start=1):
        proxy = proxies[(index - 1) % total_proxies] if total_proxies else None
        proxy_display = list(proxy.values())[0] if proxy else "direct"

        try:
            w3 = build_web3(proxy)
            account = w3.eth.account.from_key(pk)
            wallet_address = account.address

            print(f"[{index}/{total_accounts}] Wallet: {wallet_address}")
            print(f"           Proxy : {proxy_display}")

            send_transaction(w3, pk, wallet_address, FAUCET_CONTRACT, FAUCET_DATA, "Faucet Claim")
            time.sleep(10)

            send_transaction(w3, pk, wallet_address, APPROVE_CONTRACT, APPROVE_DATA, "Token Approve")
            time.sleep(3)

            send_transaction(w3, pk, wallet_address, RENT_CONTRACT, RENT_DATA, "Open Position (0.0000001)")

            if index < total_accounts:
                delay = random.randint(20, 35)
                print(f"\n   Waiting {delay}s before next account...\n")
                time.sleep(delay)

        except Exception as e:
            print(f"[ERROR] Critical error on account {index}: {e}\n")

    print("\n All accounts processed!")
    print("=" * 60)
    return True


if __name__ == "__main__":
    proxies = load_proxies("proxy.txt")

    while True:
        success = run_all_accounts(proxies)
        if not success:
            print("Stopping due to critical error.")
            break

        next_run = datetime.now() + timedelta(hours=24)
        print(f"\n[SLEEP] Done. Next run at: {next_run.strftime('%Y-%m-%d %H:%M:%S')}")
        time.sleep(86400)
