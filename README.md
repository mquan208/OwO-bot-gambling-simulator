# OwO Bot Gambling Simulator

A Discord bot built with `discord.py` that simulates OwO-style gambling commands (coinflip, slots, blackjack) with a local cowoncy economy stored in JSON files.

## Features

- **Coinflip** (`cf`): Bet cowoncy on heads (`h`) or tails (`t`) for a 2x payout.
- **Slots** (`s`): Weighted 3-reel slot machine with payouts up to 10x.
- **Blackjack** (`bj`): Play against the dealer using emoji reactions (`👊` to hit, `🛑` to stand). Supports resuming an in-progress game.
- **Economy & Slash Commands**: Track balances in `player_cash.json` and manage them with `/set_cash` and `/add_cash`.
- **Utilities**: `ping`, `help`, and `prefix` (admin only).

## Requirements

- Python 3.10+ (tested on Python 3.12)
- A Discord bot application with **Privileged Gateway Intents** enabled in the [Discord Developer Portal](https://discord.com/developers/applications) (the bot uses `discord.Intents.all()`, including Message Content and Server Members intents).

## Installation & Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd OwO-bot-gambling-simulator
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   Copy `.env.example` to `.env` and add your bot token:
   ```bash
   cp .env.example .env
   ```
   On Windows PowerShell:
   ```powershell
   Copy-Item .env.example .env
   ```
   Edit `.env`:
   ```env
   DISCORD_TOKEN=your_discord_bot_token_here
   ```

4. **Run the bot**
   ```bash
   python main.py
   ```

## Commands

Default prefix: `c`

### Gambling Commands

| Command | Aliases | Usage | Description |
| --- | --- | --- | --- |
| `cf` | `coinflip`, `coin`, `flip`, `f` | `ccf <bet\|all> [h\|t]` | Flip a coin (default side: heads). Win 2x your bet. |
| `s` | `slots`, `slot` | `cs [bet\|all]` | Spin the slot machine (payouts: 1x, 2x, 3x, 4x, or 10x). |
| `bj` | `blackjack`, `21` | `cbj [bet\|all]` | Play blackjack using reactions (`👊` Hit, `🛑` Stand). Re-run to resume a stalled game. |
| `cash` | `ash` | `ccash [@user]` | Check your or another user's cowoncy balance. |

### Slash Commands

| Command | Usage | Description |
| --- | --- | --- |
| `/set_cash` | `/set_cash <player> <amount>` | Set a player's cowoncy balance. |
| `/add_cash` | `/add_cash <player> <amount>` | Add cowoncy to a player's existing balance. |

### Utility Commands

| Command | Usage | Description |
| --- | --- | --- |
| `prefix` | `cprefix <new_prefix>` | Save a 1-character server prefix (Administrator only). |
| `ping` | `cping` | Show the bot's latency in ms. |
| `help` | `chelp [command]` | Show the command list or details for a specific command. |

## Data Files

These files are created automatically at runtime and ignored by Git (`.gitignore`):

- `player_cash.json` – Stores user cowoncy balances.
- `bj_progress.json` – Stores active blackjack games.
- `prefixes.json` – Stores per-server prefixes.

## Notes

- **Custom Emojis**: `main.py` references custom Discord emoji IDs for coins, slots, and playing cards. If the bot is not in the server(s) hosting those emojis, Discord will render them as raw text — replace the emoji strings with your own if self-hosting.
- **Max Bet**: Default max bet is `250,000`.
- **Dynamic Prefix**: `prefix` saves the new prefix to `prefixes.json` and updates `help` output, though `commands.Bot` in `main.py` is currently initialized with `command_prefix="c"`.
- **Security**: Never commit `.env` or share your `DISCORD_TOKEN`.
