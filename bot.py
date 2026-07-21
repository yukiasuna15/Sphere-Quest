from aiohttp import (
    ClientResponseError,
    ClientSession,
    ClientTimeout,
    BasicAuth
)
from aiohttp_socks import ProxyConnector
from coincurve import PrivateKey
from datetime import datetime, timedelta, timezone
from colorama import *
from urllib.parse import quote
import asyncio
import random
import json
import hmac
import hashlib
import pytz
import sys
import re
import os

wib = pytz.timezone('Asia/Jakarta')

API_BASE_URL = "https://quest-api.unicity.network"
SIGN_MESSAGE_PREFIX = "Sphere Signed Message:\n"
CURVE_ORDER = int(
    "0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141", 16
)


class SphereQuest:
    def __init__(self) -> None:
        self.API_URL = API_BASE_URL

        self.USE_PROXY = False
        self.ROTATE_PROXY = False

        self.proxies = []
        self.proxy_index = 0
        self.account_proxies = {}
        self.accounts = {}

        self.USER_AGENTS = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36 Edg/129.0.0.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 OPR/117.0.0.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:133.0) Gecko/20100101 Firefox/133.0",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1",
            "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
            "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
        ]

    def clear_terminal(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def log(self, message):
        print(
            f"{Fore.CYAN + Style.BRIGHT}[ {datetime.now().astimezone(wib).strftime('%x %X %Z')} ]{Style.RESET_ALL}"
            f"{Fore.WHITE + Style.BRIGHT} | {Style.RESET_ALL}{message}",
            flush=True
        )

    def welcome(self):
        print(
            f"""
        {Fore.GREEN + Style.BRIGHT}Sphere Quest {Fore.BLUE + Style.BRIGHT}Auto BOT
            """
            f"""
        {Fore.GREEN + Style.BRIGHT}yukiasuna15 {Fore.YELLOW + Style.BRIGHT}<INI WATERMARK>
            """
        )

    def format_seconds(self, seconds):
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{int(hours):02}:{int(minutes):02}:{int(seconds):02}"

    def load_accounts(self):
        filename = "accounts.txt"
        try:
            with open(filename, 'r') as file:
                accounts = [line.strip() for line in file if line.strip() and not line.strip().startswith('#')]
            return accounts
        except Exception as e:
            print(f"{Fore.RED + Style.BRIGHT}Failed To Load Accounts: {e}{Style.RESET_ALL}")
            return None

    def load_proxies(self):
        filename = "proxy.txt"
        try:
            if not os.path.exists(filename):
                self.log(f"{Fore.RED + Style.BRIGHT}File {filename} Not Found.{Style.RESET_ALL}")
                return
            with open(filename, 'r') as f:
                self.proxies = [line.strip() for line in f.read().splitlines() if line.strip() and not line.strip().startswith('#')]

            if not self.proxies:
                self.log(f"{Fore.RED + Style.BRIGHT}No Proxies Found.{Style.RESET_ALL}")
                return

            self.log(
                f"{Fore.GREEN + Style.BRIGHT}Proxies Total  : {Style.RESET_ALL}"
                f"{Fore.WHITE + Style.BRIGHT}{len(self.proxies)}{Style.RESET_ALL}"
            )

        except Exception as e:
            self.log(f"{Fore.RED + Style.BRIGHT}Failed To Load Proxies: {e}{Style.RESET_ALL}")
            self.proxies = []

    def check_proxy_schemes(self, proxies):
        schemes = ["http://", "https://", "socks4://", "socks5://"]
        if any(proxies.startswith(scheme) for scheme in schemes):
            return proxies
        return f"http://{proxies}"

    def get_next_proxy_for_account(self, account):
        if account not in self.account_proxies:
            if not self.proxies:
                return None
            proxy = self.check_proxy_schemes(self.proxies[self.proxy_index])
            self.account_proxies[account] = proxy
            self.proxy_index = (self.proxy_index + 1) % len(self.proxies)
        return self.account_proxies[account]

    def rotate_proxy_for_account(self, account):
        if not self.proxies:
            return None
        proxy = self.check_proxy_schemes(self.proxies[self.proxy_index])
        self.account_proxies[account] = proxy
        self.proxy_index = (self.proxy_index + 1) % len(self.proxies)
        return proxy

    def build_proxy_config(self, proxy=None):
        if not proxy:
            return None, None, None

        if proxy.startswith("socks"):
            connector = ProxyConnector.from_url(proxy)
            return connector, None, None

        elif proxy.startswith("http"):
            match = re.match(r"http://(.*?):(.*?)@(.*)", proxy)
            if match:
                username, password, host_port = match.groups()
                clean_url = f"http://{host_port}"
                auth = BasicAuth(username, password)
                return None, clean_url, auth
            else:
                return None, proxy, None

        raise Exception("Unsupported Proxy Type.")

    def display_proxy(self, proxy_url=None):
        if not proxy_url:
            return "No Proxy"

        proxy_url = re.sub(r"^(http|https|socks4|socks5)://", "", proxy_url)

        if "@" in proxy_url:
            proxy_url = proxy_url.split("@", 1)[1]

        return proxy_url

    def initialize_headers(self, address: str):
        headers = {
            "Accept": "application/json, text/plain, */*",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "en-US,en;q=0.9",
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Origin": "https://quest.unicity.network",
            "Pragma": "no-cache",
            "Referer": "https://quest.unicity.network/",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
            "User-Agent": self.accounts[address]["user_agent"]
        }

        return headers.copy()

    # ── Sphere Wallet Key Derivation ──────────────────────────────────────

    def derive_child_key(self, parent_priv_key_hex: str, parent_chain_code_hex: str, index: int) -> tuple:
        """Derive a BIP32 child key from parent private key and chain code."""
        is_hardened = index >= 0x80000000

        if is_hardened:
            index_bytes = index.to_bytes(4, "big")
            data = bytes.fromhex("00" + parent_priv_key_hex) + index_bytes
        else:
            parent_priv = PrivateKey(bytes.fromhex(parent_priv_key_hex))
            compressed_pubkey = parent_priv.public_key.format(True)
            index_bytes = index.to_bytes(4, "big")
            data = compressed_pubkey + index_bytes

        chain_code_bytes = bytes.fromhex(parent_chain_code_hex)
        hmac_result = hmac.new(chain_code_bytes, data, hashlib.sha512).digest()

        il_int = int.from_bytes(hmac_result[:32], "big")
        new_chain_code = hmac_result[32:]

        parent_key_int = int(parent_priv_key_hex, 16)
        child_key_int = (il_int + parent_key_int) % CURVE_ORDER

        if child_key_int == 0:
            raise ValueError("Invalid key: child key is zero")

        child_priv_key = child_key_int.to_bytes(32, "big").hex()
        return child_priv_key, new_chain_code.hex()

    def derive_key_at_path(self, master_priv_key: str, master_chain_code: str, path: str) -> tuple:
        """Derive key at a full BIP44 path like m/44'/0'/0'/0/0."""
        parts = path.replace("m/", "").split("/")
        current_key = master_priv_key
        current_chain_code = master_chain_code

        for part in parts:
            is_hardened = part.endswith("'") or part.endswith("h")
            index_str = part.replace("'", "").replace("h", "")
            index = int(index_str, 10)
            if is_hardened:
                index += 0x80000000
            current_key, current_chain_code = self.derive_child_key(
                current_key, current_chain_code, index
            )

        return current_key, current_chain_code

    # ── Sphere Wallet Message Signing ─────────────────────────────────────

    def varint_encode(self, n: int) -> bytes:
        """Encode an integer as Bitcoin-style compact varint."""
        if n < 253:
            return bytes([n])
        elif n < 0x10000:
            return bytes([253, n & 0xFF, (n >> 8) & 0xFF])
        elif n < 0x100000000:
            return bytes([254, n & 0xFF, (n >> 8) & 0xFF, (n >> 16) & 0xFF, (n >> 24) & 0xFF])
        else:
            return bytes([255]) + n.to_bytes(8, "little")

    def hash_sign_message(self, message: str) -> bytes:
        """Hash a message for signing using Sphere's double-SHA256 scheme."""
        prefix = SIGN_MESSAGE_PREFIX.encode("utf-8")
        msg_bytes = message.encode("utf-8")
        prefix_len = self.varint_encode(len(prefix))
        msg_len = self.varint_encode(len(msg_bytes))
        full = prefix_len + prefix + msg_len + msg_bytes
        h1 = hashlib.sha256(full).digest()
        return hashlib.sha256(h1).digest()

    def sign_sphere_message(self, private_key_hex: str, message: str) -> str:
        """
        Sign a message using Sphere's signMessage format.
        Returns a 130-character hex string: v(2) + r(64) + s(64).
        """
        msg_hash = self.hash_sign_message(message)
        priv = PrivateKey(bytes.fromhex(private_key_hex))
        sig_data = priv.sign_recoverable(msg_hash, hasher=None)
        recid = sig_data[64]
        sig_bytes = sig_data[:64]
        v = 31 + recid
        r_hex = sig_bytes[:32].hex()
        s_hex = sig_bytes[32:].hex()
        return f"{v:02x}{r_hex}{s_hex}"

    # ── Wallet Loading ────────────────────────────────────────────────────

    def load_wallet(self, wallet_path: str):
        """Load wallet data from a .json file. Returns (wallet_data, address, child_priv_key)."""
        try:
            wallet_path = os.path.expanduser(wallet_path)
            with open(wallet_path, 'r') as f:
                wallet_data = json.load(f)

            wallet = wallet_data.get("wallet", wallet_data)
            if "masterPrivateKey" not in wallet:
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}Wallet  :{Style.RESET_ALL}"
                    f"{Fore.RED+Style.BRIGHT} Not a valid wallet file {Style.RESET_ALL}"
                )
                return None

            master_priv_key = wallet["masterPrivateKey"]
            master_chain_code = wallet["chainCode"]
            address_entry = wallet["addresses"][0]
            address = address_entry["address"]
            expected_pubkey = address_entry["publicKey"]
            derivation_path = address_entry["path"]

            child_priv_key, _ = self.derive_key_at_path(
                master_priv_key, master_chain_code, derivation_path
            )

            child_priv = PrivateKey(bytes.fromhex(child_priv_key))
            actual_pubkey = child_priv.public_key.format(True).hex()

            if actual_pubkey.lower() != expected_pubkey.lower():
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}Wallet  :{Style.RESET_ALL}"
                    f"{Fore.RED+Style.BRIGHT} Public key mismatch {Style.RESET_ALL}"
                )
                return None

            return wallet_data, address, child_priv_key

        except json.JSONDecodeError:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Wallet  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} Invalid JSON {Style.RESET_ALL}"
            )
            return None
        except Exception as e:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Wallet  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
            )
            return None

    def mask_account(self, account):
        try:
            mask_account = account[:8] + '*' * 8 + account[-6:]
            return mask_account
        except Exception as e:
            return None

    def print_question(self):
        while True:
            try:
                print(f"{Fore.WHITE + Style.BRIGHT}1. Run With Proxy{Style.RESET_ALL}")
                print(f"{Fore.WHITE + Style.BRIGHT}2. Run Without Proxy{Style.RESET_ALL}")
                proxy_choice = int(input(f"{Fore.BLUE + Style.BRIGHT}Choose [1/2] -> {Style.RESET_ALL}").strip())

                if proxy_choice in [1, 2]:
                    proxy_type = (
                        "With" if proxy_choice == 1 else
                        "Without"
                    )
                    print(f"{Fore.GREEN + Style.BRIGHT}Run {proxy_type} Proxy Selected.{Style.RESET_ALL}")
                    self.USE_PROXY = True if proxy_choice == 1 else False
                    break
                else:
                    print(f"{Fore.RED + Style.BRIGHT}Please enter either 1 or 2.{Style.RESET_ALL}")
            except ValueError:
                print(f"{Fore.RED + Style.BRIGHT}Invalid input. Enter a number (1 or 2).{Style.RESET_ALL}")

        if self.USE_PROXY:
            while True:
                rotate_proxy = input(f"{Fore.BLUE + Style.BRIGHT}Rotate Invalid Proxy? [y/n] -> {Style.RESET_ALL}").strip()
                if rotate_proxy in ["y", "n"]:
                    self.ROTATE_PROXY = True if rotate_proxy == "y" else False
                    break
                else:
                    print(f"{Fore.RED + Style.BRIGHT}Invalid input. Enter 'y' or 'n'.{Style.RESET_ALL}")

    async def ensure_ok(self, response):
        if response.status >= 400:
            error_text = await response.text()
            raise Exception(f"HTTP {response.status}: {error_text}")

    async def check_connection(self, proxy_url=None):
        url = "https://api.ipify.org?format=json"

        connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
        try:
            async with ClientSession(connector=connector, timeout=ClientTimeout(total=30)) as session:
                async with session.get(url=url, proxy=proxy, proxy_auth=proxy_auth) as response:
                    await self.ensure_ok(response)
                    return True
        except (Exception, ClientResponseError) as e:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Status  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} Connection Not 200 OK {Style.RESET_ALL}"
                f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
            )

        return None

    # ── Authentication ────────────────────────────────────────────────────

    async def auth_challenge(self, address: str, pubkey: str, proxy_url=None, retries=5):
        url = (
            f"{self.API_URL}/api/auth/challenge"
            f"?address={quote(address)}"
            f"&pubkey={quote(pubkey)}"
            f"&domain=quest.unicity.network"
        )

        for attempt in range(retries):
            connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
            try:
                headers = self.initialize_headers(address)
                headers["User-Agent"] = random.choice(self.USER_AGENTS)

                async with ClientSession(connector=connector, timeout=ClientTimeout(total=60)) as session:
                    async with session.get(
                        url=url, headers=headers, proxy=proxy, proxy_auth=proxy_auth
                    ) as response:
                        await self.ensure_ok(response)
                        result = await response.json()
                        return result
            except (Exception, ClientResponseError) as e:
                if attempt < retries - 1:
                    await asyncio.sleep(5)
                    continue
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}Auth    :{Style.RESET_ALL}"
                    f"{Fore.RED+Style.BRIGHT} Failed to Get Challenge {Style.RESET_ALL}"
                    f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                    f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
                )

        return None

    async def auth_verify(self, address: str, payload: dict, proxy_url=None, retries=5):
        url = f"{self.API_URL}/api/auth/verify"

        for attempt in range(retries):
            connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
            try:
                headers = self.initialize_headers(address)
                headers["Content-Type"] = "application/json"
                headers["User-Agent"] = random.choice(self.USER_AGENTS)

                async with ClientSession(connector=connector, timeout=ClientTimeout(total=60)) as session:
                    async with session.post(
                        url=url, headers=headers, json=payload, proxy=proxy, proxy_auth=proxy_auth
                    ) as response:
                        result = await response.json()

                        if response.status >= 400:
                            self.log(
                                f"{Fore.CYAN+Style.BRIGHT}Auth    :{Style.RESET_ALL}"
                                f"{Fore.RED+Style.BRIGHT} Verification Failed {Style.RESET_ALL}"
                                f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                                f"{Fore.YELLOW+Style.BRIGHT} {result.get('error', response.status)} {Style.RESET_ALL}"
                            )
                            return None

                        return result
            except (Exception, ClientResponseError) as e:
                if attempt < retries - 1:
                    await asyncio.sleep(5)
                    continue
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}Auth    :{Style.RESET_ALL}"
                    f"{Fore.RED+Style.BRIGHT} Failed to Verify {Style.RESET_ALL}"
                    f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                    f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
                )

        return None

    # ── Quest API ─────────────────────────────────────────────────────────

    async def get_quests(self, address: str, jwt: str, proxy_url=None, retries=5):
        url = f"{self.API_URL}/api/quests"

        for attempt in range(retries):
            connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
            try:
                headers = self.initialize_headers(address)
                headers["Authorization"] = f"Bearer {jwt}"
                headers["User-Agent"] = random.choice(self.USER_AGENTS)

                async with ClientSession(connector=connector, timeout=ClientTimeout(total=60)) as session:
                    async with session.get(
                        url=url, headers=headers, proxy=proxy, proxy_auth=proxy_auth
                    ) as response:
                        await self.ensure_ok(response)
                        return await response.json()
            except (Exception, ClientResponseError) as e:
                if attempt < retries - 1:
                    await asyncio.sleep(3)
                    continue
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}Quest   :{Style.RESET_ALL}"
                    f"{Fore.RED+Style.BRIGHT} Failed to Fetch Quests {Style.RESET_ALL}"
                    f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                    f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
                )

        return None

    async def get_quest_status(self, address: str, jwt: str, quest_id: str, proxy_url=None, retries=5):
        url = f"{self.API_URL}/api/quests/{quest_id}/status"

        for attempt in range(retries):
            connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
            try:
                headers = self.initialize_headers(address)
                headers["Authorization"] = f"Bearer {jwt}"
                headers["User-Agent"] = random.choice(self.USER_AGENTS)

                async with ClientSession(connector=connector, timeout=ClientTimeout(total=60)) as session:
                    async with session.get(
                        url=url, headers=headers, proxy=proxy, proxy_auth=proxy_auth
                    ) as response:
                        if response.status == 404:
                            return {"status": "NOT_STARTED"}
                        await self.ensure_ok(response)
                        return await response.json()
            except (Exception, ClientResponseError) as e:
                if attempt < retries - 1:
                    await asyncio.sleep(3)
                    continue
                return {"status": "UNKNOWN", "error": str(e)}

        return {"status": "UNKNOWN", "error": "Max retries exceeded"}

    async def start_quest(self, address: str, jwt: str, quest_id: str, proxy_url=None, retries=5):
        url = f"{self.API_URL}/api/quests/{quest_id}/start"

        for attempt in range(retries):
            connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
            try:
                headers = self.initialize_headers(address)
                headers["Authorization"] = f"Bearer {jwt}"
                headers["Content-Type"] = "application/json"
                headers["User-Agent"] = random.choice(self.USER_AGENTS)

                async with ClientSession(connector=connector, timeout=ClientTimeout(total=60)) as session:
                    async with session.post(
                        url=url, headers=headers, json={"questId": quest_id}, proxy=proxy, proxy_auth=proxy_auth
                    ) as response:
                        if response.status == 200:
                            return await response.json()
                        elif response.status == 400:
                            return {"status": "already_started"}
                        else:
                            error_text = await response.text()
                            raise Exception(f"HTTP {response.status}: {error_text}")
            except (Exception, ClientResponseError) as e:
                if attempt < retries - 1:
                    await asyncio.sleep(3)
                    continue
                raise e

        return None

    async def checkin_quest(self, address: str, jwt: str, quest_id: str, proxy_url=None, retries=5):
        url = f"{self.API_URL}/api/quests/{quest_id}/checkin"

        for attempt in range(retries):
            connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
            try:
                headers = self.initialize_headers(address)
                headers["Authorization"] = f"Bearer {jwt}"
                headers["User-Agent"] = random.choice(self.USER_AGENTS)

                async with ClientSession(connector=connector, timeout=ClientTimeout(total=60)) as session:
                    async with session.post(
                        url=url, headers=headers, proxy=proxy, proxy_auth=proxy_auth
                    ) as response:
                        if response.status == 200:
                            return await response.json()
                        elif response.status == 404:
                            raise Exception("Completion not found - need to start quest first")
                        else:
                            error_text = await response.text()
                            raise Exception(f"HTTP {response.status}: {error_text}")
            except (Exception, ClientResponseError) as e:
                if attempt < retries - 1:
                    await asyncio.sleep(3)
                    continue
                raise e

        return None

    async def claim_quest(self, address: str, jwt: str, quest_id: str, proxy_url=None, retries=5):
        url = f"{self.API_URL}/api/quests/{quest_id}/claim"

        for attempt in range(retries):
            connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
            try:
                headers = self.initialize_headers(address)
                headers["Authorization"] = f"Bearer {jwt}"
                headers["User-Agent"] = random.choice(self.USER_AGENTS)

                async with ClientSession(connector=connector, timeout=ClientTimeout(total=60)) as session:
                    async with session.post(
                        url=url, headers=headers, proxy=proxy, proxy_auth=proxy_auth
                    ) as response:
                        await self.ensure_ok(response)
                        return await response.json()
            except (Exception, ClientResponseError) as e:
                if attempt < retries - 1:
                    await asyncio.sleep(3)
                    continue
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}Claim   :{Style.RESET_ALL}"
                    f"{Fore.RED+Style.BRIGHT} Failed {Style.RESET_ALL}"
                    f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                    f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
                )

        return None

    async def get_my_points(self, address: str, jwt: str, proxy_url=None, retries=5):
        url = f"{self.API_URL}/api/points"

        for attempt in range(retries):
            connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
            try:
                headers = self.initialize_headers(address)
                headers["Authorization"] = f"Bearer {jwt}"
                headers["User-Agent"] = random.choice(self.USER_AGENTS)

                async with ClientSession(connector=connector, timeout=ClientTimeout(total=60)) as session:
                    async with session.get(
                        url=url, headers=headers, proxy=proxy, proxy_auth=proxy_auth
                    ) as response:
                        await self.ensure_ok(response)
                        return await response.json()
            except (Exception, ClientResponseError) as e:
                if attempt < retries - 1:
                    await asyncio.sleep(3)
                    continue
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}Points  :{Style.RESET_ALL}"
                    f"{Fore.RED+Style.BRIGHT} Failed to Fetch Points {Style.RESET_ALL}"
                    f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                    f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
                )

        return None

    # ── Quest Identification ──────────────────────────────────────────────

    def is_checkin_quest(self, quest: dict) -> bool:
        """Check if a quest is a daily check-in quest."""
        quest_type = quest.get("questType", "").lower()
        platform = quest.get("platform", "").lower()
        action = quest.get("action", "").lower()
        category = ""
        if quest.get("category"):
            category = quest.get("category").get("name", "").lower()
        title = quest.get("title", "").lower()
        description = quest.get("description", "").lower()

        keywords = ["checkin", "check-in", "check_in", "daily_checkin", "active"]
        search_text = f"{quest_type} {platform} {action} {category} {title} {description}"
        return any(kw in search_text for kw in keywords)

    # ── Process Single Account ────────────────────────────────────────────

    async def process_checkin_quest(self, address: str, jwt: str, quest: dict, proxy_url=None):
        """Process a single check-in quest."""
        quest_id = quest.get("_id", quest.get("id", "unknown"))
        quest_title = quest.get("title", quest.get("name", "Unnamed Quest"))

        # Get status
        status = await self.get_quest_status(address, jwt, quest_id, proxy_url)
        current_status = status.get("status", "UNKNOWN")

        self.log(
            f"{Fore.CYAN+Style.BRIGHT}Quest   :{Style.RESET_ALL}"
            f"{Fore.WHITE+Style.BRIGHT} {quest_title} {Style.RESET_ALL}"
            f"{Fore.MAGENTA+Style.BRIGHT}|{Style.RESET_ALL}"
            f"{Fore.YELLOW+Style.BRIGHT} {current_status} {Style.RESET_ALL}"
        )

        # Already awarded
        if current_status == "AWARDED":
            points = status.get("pointsAwarded", "N/A")
            streak = status.get("streak", "N/A")
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Status  :{Style.RESET_ALL}"
                f"{Fore.YELLOW+Style.BRIGHT} Already Checked In {Style.RESET_ALL}"
                f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} Points: {points}, Streak: {streak} {Style.RESET_ALL}"
            )
            return "already_completed"

        # Cooldown
        if current_status == "COOLDOWN":
            cooldown = status.get("cooldownHours", "unknown")
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Status  :{Style.RESET_ALL}"
                f"{Fore.YELLOW+Style.BRIGHT} On Cooldown ({cooldown}h) {Style.RESET_ALL}"
            )
            return "cooldown"

        # Pending verification
        if current_status in ("PENDING", "PENDING_REVIEW"):
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Status  :{Style.RESET_ALL}"
                f"{Fore.YELLOW+Style.BRIGHT} Pending Verification {Style.RESET_ALL}"
            )
            return "pending_verification"

        # Verified - claim points
        if current_status == "VERIFIED":
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Claim   :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} Claiming Points... {Style.RESET_ALL}"
            )
            claim_resp = await self.claim_quest(address, jwt, quest_id, proxy_url)
            if claim_resp:
                points = claim_resp.get("pointsAwarded", "N/A")
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}Claim   :{Style.RESET_ALL}"
                    f"{Fore.GREEN+Style.BRIGHT} Success - {points} Points {Style.RESET_ALL}"
                )
                return "claimed"
            return "error"

        # Rejected
        if current_status == "REJECTED":
            reason = status.get("failReason", "Unknown")
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Status  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} Rejected - {reason} {Style.RESET_ALL}"
            )
            return "rejected"

        # Not started / started - need to start first
        if current_status in ("NOT_STARTED", "STARTED"):
            # Start quest
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Start   :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} Starting Quest... {Style.RESET_ALL}"
            )
            start_resp = await self.start_quest(address, jwt, quest_id, proxy_url)
            if not start_resp and not isinstance(start_resp, dict):
                return "error"

            # Check-in
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Check-In:{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} Performing Check-In... {Style.RESET_ALL}"
            )
            try:
                checkin_resp = await self.checkin_quest(address, jwt, quest_id, proxy_url)
                points = checkin_resp.get("pointsAwarded", "N/A")
                streak = checkin_resp.get("streak", "N/A")
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}Check-In:{Style.RESET_ALL}"
                    f"{Fore.GREEN+Style.BRIGHT} Success {Style.RESET_ALL}"
                    f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                    f"{Fore.WHITE+Style.BRIGHT} Points: {points}, Streak: {streak} {Style.RESET_ALL}"
                )
                return "success"
            except Exception as e:
                if "Completion not found" in str(e):
                    # Need to start first
                    self.log(
                        f"{Fore.CYAN+Style.BRIGHT}Start   :{Style.RESET_ALL}"
                        f"{Fore.WHITE+Style.BRIGHT} Starting First... {Style.RESET_ALL}"
                    )
                    try:
                        await self.start_quest(address, jwt, quest_id, proxy_url)
                        checkin_resp = await self.checkin_quest(address, jwt, quest_id, proxy_url)
                        points = checkin_resp.get("pointsAwarded", "N/A")
                        streak = checkin_resp.get("streak", "N/A")
                        self.log(
                            f"{Fore.CYAN+Style.BRIGHT}Check-In:{Style.RESET_ALL}"
                            f"{Fore.GREEN+Style.BRIGHT} Success {Style.RESET_ALL}"
                            f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                            f"{Fore.WHITE+Style.BRIGHT} Points: {points}, Streak: {streak} {Style.RESET_ALL}"
                        )
                        return "success"
                    except Exception as e2:
                        self.log(
                            f"{Fore.CYAN+Style.BRIGHT}Check-In:{Style.RESET_ALL}"
                            f"{Fore.RED+Style.BRIGHT} Failed {Style.RESET_ALL}"
                            f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                            f"{Fore.YELLOW+Style.BRIGHT} {str(e2)} {Style.RESET_ALL}"
                        )
                        return "error"
                else:
                    self.log(
                        f"{Fore.CYAN+Style.BRIGHT}Check-In:{Style.RESET_ALL}"
                        f"{Fore.RED+Style.BRIGHT} Failed {Style.RESET_ALL}"
                        f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                        f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
                    )
                    return "error"

        return current_status

    async def process_account(self, wallet_path: str, proxy_url=None):
        """Process a single account: login, check-in, show points."""
        # Load wallet
        wallet_data = self.load_wallet(wallet_path)
        if not wallet_data:
            return

        wallet_raw, address, child_priv_key = wallet_data

        # Register address in accounts dict before any API call
        if address not in self.accounts:
            self.accounts[address] = {
                "user_agent": random.choice(self.USER_AGENTS)
            }

        self.log(
            f"{Fore.CYAN+Style.BRIGHT}Address :{Style.RESET_ALL}"
            f"{Fore.WHITE+Style.BRIGHT} {self.mask_account(address)} {Style.RESET_ALL}"
        )

        # Check connection
        is_valid = await self.process_check_connection(address, proxy_url)
        if not is_valid:
            return

        if self.USE_PROXY:
            proxy_url = self.get_next_proxy_for_account(address)

        # Get pubkey from child key
        child_priv = PrivateKey(bytes.fromhex(child_priv_key))
        pubkey = child_priv.public_key.format(True).hex()

        # Get challenge
        challenge_data = await self.auth_challenge(address, pubkey, proxy_url)
        if not challenge_data:
            return

        nonce = challenge_data.get("nonce")
        challenge = challenge_data.get("challenge")

        if not nonce or not challenge:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Auth    :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} Challenge Not Found {Style.RESET_ALL}"
            )
            return

        # Sign challenge
        signature = self.sign_sphere_message(child_priv_key, challenge)

        # Verify
        verify_payload = {"signature": signature, "nonce": nonce}
        verify_result = await self.auth_verify(address, verify_payload, proxy_url)
        if not verify_result:
            return

        jwt_token = verify_result.get("jwt")
        if not jwt_token:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Auth    :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} JWT Not Found {Style.RESET_ALL}"
            )
            return

        self.log(
            f"{Fore.CYAN+Style.BRIGHT}Status  :{Style.RESET_ALL}"
            f"{Fore.GREEN+Style.BRIGHT} Login Success {Style.RESET_ALL}"
        )

        # Get quests
        quests = await self.get_quests(address, jwt_token, proxy_url)
        if not quests:
            return

        self.log(
            f"{Fore.CYAN+Style.BRIGHT}Quests  :{Style.RESET_ALL}"
            f"{Fore.WHITE+Style.BRIGHT} {len(quests)} Total {Style.RESET_ALL}"
        )

        # Filter check-in quests
        checkin_quests = [q for q in quests if self.is_checkin_quest(q)]
        if not checkin_quests:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Check-In:{Style.RESET_ALL}"
                f"{Fore.YELLOW+Style.BRIGHT} No Check-In Quests Found {Style.RESET_ALL}"
            )
            return

        # Process each check-in quest
        results = []
        for quest in checkin_quests:
            result = await self.process_checkin_quest(address, jwt_token, quest, proxy_url)
            results.append(result)

        # Get total points
        points_data = await self.get_my_points(address, jwt_token, proxy_url)
        if points_data:
            total_points = points_data.get("totalPoints", "N/A")
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Points  :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} {total_points} Total Points {Style.RESET_ALL}"
            )

    async def process_check_connection(self, address: str, proxy_url=None):
        while True:
            if self.USE_PROXY:
                proxy_url = self.get_next_proxy_for_account(address)

            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Proxy   :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} {self.display_proxy(proxy_url)} {Style.RESET_ALL}"
            )

            is_valid = await self.check_connection(proxy_url)
            if is_valid:
                return True

            if self.ROTATE_PROXY:
                proxy_url = self.rotate_proxy_for_account(address)
                await asyncio.sleep(1)
                continue

            return False

    async def main(self):
        try:
            accounts = self.load_accounts()
            if not accounts:
                print(f"{Fore.RED+Style.BRIGHT}No Accounts Loaded.{Style.RESET_ALL}")
                return

            self.print_question()

            while True:
                self.clear_terminal()
                self.welcome()
                self.log(
                    f"{Fore.GREEN + Style.BRIGHT}Account's Total: {Style.RESET_ALL}"
                    f"{Fore.WHITE + Style.BRIGHT}{len(accounts)}{Style.RESET_ALL}"
                )

                if self.USE_PROXY:
                    self.load_proxies()

                separator = "=" * 25
                for idx, wallet_path in enumerate(accounts, start=1):
                    self.log(
                        f"{Fore.CYAN + Style.BRIGHT}{separator}[{Style.RESET_ALL}"
                        f"{Fore.WHITE + Style.BRIGHT} {idx} {Style.RESET_ALL}"
                        f"{Fore.CYAN + Style.BRIGHT}-{Style.RESET_ALL}"
                        f"{Fore.WHITE + Style.BRIGHT} {len(accounts)} {Style.RESET_ALL}"
                        f"{Fore.CYAN + Style.BRIGHT}]{separator}{Style.RESET_ALL}"
                    )

                    if self.USE_PROXY:
                        proxy_url = self.get_next_proxy_for_account(wallet_path)
                    else:
                        proxy_url = None

                    await self.process_account(wallet_path, proxy_url)
                    await asyncio.sleep(random.uniform(2.0, 3.0))

                self.log(f"{Fore.CYAN + Style.BRIGHT}={Style.RESET_ALL}" * 60)

                # Get next run time with jitter
                now = datetime.now(timezone.utc)
                today_target = now.replace(hour=0, minute=1, second=0, microsecond=0)
                if today_target <= now:
                    today_target += timedelta(days=1)

                # Add jitter (0-1800 seconds)
                jitter = random.randint(0, 1800)
                next_run = today_target + timedelta(seconds=jitter)

                while True:
                    now = datetime.now(timezone.utc)
                    remaining = (next_run - now).total_seconds()

                    if remaining <= 0:
                        break

                    formatted_time = self.format_seconds(remaining)

                    print(
                        f"{Fore.CYAN+Style.BRIGHT}[ Wait for{Style.RESET_ALL}"
                        f"{Fore.WHITE+Style.BRIGHT} {formatted_time} {Style.RESET_ALL}"
                        f"{Fore.CYAN+Style.BRIGHT}]{Style.RESET_ALL}"
                        f"{Fore.WHITE+Style.BRIGHT} Next Run: {datetime.now().astimezone(wib).strftime('%x %X')} {Style.RESET_ALL}"
                        f"{Fore.BLUE+Style.BRIGHT} All Accounts Have Been Processed...{Style.RESET_ALL}",
                        end="\r",
                        flush=True
                    )
                    await asyncio.sleep(1)

        except Exception as e:
            self.log(f"{Fore.RED+Style.BRIGHT}Error: {e}{Style.RESET_ALL}")
            raise e
        except asyncio.CancelledError:
            raise


if __name__ == "__main__":
    try:
        bot = SphereQuest()
        asyncio.run(bot.main())
    except KeyboardInterrupt:
        print(
            f"{Fore.CYAN + Style.BRIGHT}[ {datetime.now().astimezone(wib).strftime('%x %X %Z')} ]{Style.RESET_ALL}"
            f"{Fore.WHITE + Style.BRIGHT} | {Style.RESET_ALL}"
            f"{Fore.RED + Style.BRIGHT}[ EXIT ] Sphere Quest - BOT{Style.RESET_ALL}                                       "
        )
    finally:
        sys.exit(0)
