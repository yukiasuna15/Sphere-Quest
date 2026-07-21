<div align="center">

  <img src="https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License" />
  <img src="https://img.shields.io/badge/Status-Working-brightgreen?style=for-the-badge" alt="Status" />

  # Sphere Quest - Auto BOT

  🤖 Automated Daily Check-In Bot for [Unicity SphereQuests](https://quest.unicity.network/)

  📝 **Author:** [yukiasuna15](https://github.com/yukiasuna15)

</div>

---

## 📑 Table of Contents

- [📋 Description](#-description)
- [✨ Features](#-features)
- [📦 Requirements](#-requirements)
- [🚀 Installation](#-installation)
- [📁 File Structure](#-file-structure)
- [⚙️ Configuration](#️-configuration)
  - [accounts.txt](#accountstxt)
  - [proxy.txt](#proxytxt)
- [🏃 Usage](#-usage)
- [📸 Preview](#-preview)
- [🔧 Troubleshooting](#-troubleshooting)
- [⚠️ Disclaimer](#️-disclaimer)
- [📄 License](#-license)

---

## 📋 Description

**Sphere Quest Auto BOT** is an automated Python script that performs daily check-ins on the [Unicity SphereQuests](https://quest.unicity.network/) platform. The bot uses your Sphere wallet credentials to authenticate, sign challenges, and complete daily check-in quests to earn XP points.

The bot runs multiple accounts simultaneously with anti-detection features including proxy rotation, random User-Agent switching, and randomized delays between requests.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔐 **Wallet Auth** | Supports Sphere wallet `.json` files (BIP32 key derivation + ECDSA signing) |
| 📊 **Daily Check-In** | Automatically starts quest → check-in → claim points |
| 👥 **Multi-Account** | Run multiple wallets from `accounts.txt` |
| 🔄 **Auto Loop** | Runs continuously, check-in every 24 hours with jitter |
| 🌐 **Proxy Support** | Rotate proxies per account from `proxy.txt` |
| 🎭 **Anti-Detection** | Random User-Agent, browser headers, randomized delays |
| ⏱️ **Countdown Timer** | Shows next run countdown with WIB timestamp |
| 🎨 **Colored Output** | Beautiful colorama-styled console output |
| 🔁 **Auto Retry** | Exponential backoff on failed requests |

---

## 📦 Requirements

- **Python 3.9+**
- **Sphere wallet `.json` files** (from Sphere Connect wallet export)

---

## 🚀 Installation

```bash
# 1. Clone this repository
git clone https://github.com/yukiasuna15/Sphere-Quest.git
cd Sphere-Quest

# 2. Install dependencies
pip install -r requirements.txt
```

---

## 📁 File Structure

```
Sphere-Quest/
├── bot.py              # Main script
├── requirements.txt    # Python dependencies
├── accounts.txt        # Wallet file paths (one per line)
├── proxy.txt           # Proxy list (one per line)
├── .gitignore          # Git ignore rules
├── README.md           # This file
└── wallets/            # Put your wallet .json files here
    ├── yokai.json
    ├── faker.json
    └── farda.json
```

---

## ⚙️ Configuration

### accounts.txt

Add your wallet `.json` file paths, one per line:

```
wallets/yokai.json
wallets/faker.json
wallets/farda.json
```

> ⚠️ **Security Warning:** Never commit your wallet `.json` files to a public repository. They contain your `masterPrivateKey` and `chainCode`.

### proxy.txt

Add your proxies, one per line. Supports HTTP, SOCKS4, and SOCKS5:

```
http://user:pass@127.0.0.1:8080
socks5://user:pass@127.0.0.1:1080
http://127.0.0.1:3128
```

> If you don't have proxies, the bot will run without proxy. You'll be asked at startup whether to use proxy or not.

---

## 🏃 Usage

```bash
# Run the bot
python bot.py
```

### Interactive Prompt

When you start the bot, you'll be asked:

```
1. Run With Proxy
2. Run Without Proxy
Choose [1/2] ->
```

If you choose **1 (With Proxy)**, you'll also be asked:

```
Rotate Invalid Proxy? [y/n] ->
```

- **y** = Auto-rotate to next proxy if connection fails
- **n** = Stop processing that account if proxy fails

### How It Works

1. 📂 Loads all wallet paths from `accounts.txt`
2. 🔐 For each wallet: loads `.json` → derives child key → verifies public key
3. 🌐 (Optional) Checks proxy connection
4. 🔑 Requests authentication challenge → signs with ECDSA → verifies → gets JWT
5. 📋 Fetches quest list → filters check-in quests
6. ✅ For each check-in quest: get status → start (if needed) → check-in → claim
7. 💰 Shows total points
8. ⏳ Waits for next day (with random jitter) and repeats

---

## 📸 Preview

```
[ 07/21/26 08:15:30 +07 ] | Sphere Quest Auto BOT
        yukiasuna15 <INI WATERMARK>

[ 07/21/26 08:15:31 +07 ] | Account's Total: 3
[ 07/21/26 08:15:31 +07 ] | =========================[ 1 - 3 ]=========================
[ 07/21/26 08:15:31 +07 ] | Proxy   : 127.0.0.1:8080
[ 07/21/26 08:15:32 +07 ] | Address : alpha1qy***********sem79zg
[ 07/21/26 08:15:33 +07 ] | Status  : Login Success
[ 07/21/26 08:15:34 +07 ] | Quests  : 12 Total
[ 07/21/26 08:15:35 +07 ] | Quest   : Are you active today? | NOT_STARTED
[ 07/21/26 08:15:36 +07 ] | Start   : Starting Quest...
[ 07/21/26 08:15:37 +07 ] | Check-In: Performing Check-In...
[ 07/21/26 08:15:38 +07 ] | Check-In: Success - Points: 50, Streak: 1
[ 07/21/26 08:15:39 +07 ] | Points  : 1250 Total Points
[ 07/21/26 08:15:40 +07 ] | ============================================================
[ 07/21/26 08:15:40 +07 ] | [ Wait for 23:45:20 ] Next Run: 07/22/26 08:00:00 All Accounts Have Been Processed...
```

---

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: No module named 'aiohttp'` | Run `pip install -r requirements.txt` |
| `Challenge Not Found` | Check your internet connection and proxy |
| `Verification Failed` | Your private key may be incorrect or expired |
| `Public key mismatch` | Verify the wallet `.json` file is valid |
| `Completion not found` | Bot automatically retries by starting the quest first |
| `No Accounts Loaded` | Make sure `accounts.txt` has valid paths to `.json` files |

---

## ⚠️ Disclaimer

This bot is provided for **educational purposes** only. The author is not responsible for any misuse of this tool. Use at your own risk.

> Please note: This project is **not affiliated** with Unicity or Sphere. All trademarks belong to their respective owners.

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

<div align="center">

  Made with ❤️ by [yukiasuna15](https://github.com/yukiasuna15)

</div>
