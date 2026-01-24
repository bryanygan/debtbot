# DebtBot

A simple Discord bot for tracking debt between two friends. Works in DMs and supports math expressions.

## Features

- **View debt** - See who owes who at a glance
- **Add to debt** - Track expenses as they happen with `/owe`
- **Math support** - Use expressions like `1.5+2.5+(3*6)` directly in commands
- **Set debt** - Override the current balance when needed
- **Clear debt** - Reset everything when you settle up
- **Persistent storage** - Data survives restarts and redeployments

## Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/debt` | View current debt status | `/debt` |
| `/owe` | Add to your debt | `/owe 15` or `/owe 5.5+10+(2*3)` |
| `/set_debt` | Set a user's debt to a specific amount | `/set_debt user:@friend amount:50` |
| `/clear_debt` | Reset all debts to $0 | `/clear_debt` |

## Setup

### 1. Discord Bot Configuration

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application or select your existing one
3. Go to the **Bot** tab:
   - Copy your bot token (keep it secret!)
   - Disable "Public Bot" if you want it private
4. Go to **OAuth2 > URL Generator**:
   - Select scopes: `bot`, `applications.commands`
   - Select permissions: `Send Messages`, `Use Slash Commands`, `Embed Links`
5. Use the generated URL to invite the bot to a server

### 2. Configure Allowed Users

Edit `bot.py` and update the `ALLOWED_USER_IDS` set with your Discord user IDs:

```python
ALLOWED_USER_IDS = {123456789, 987654321}  # Replace with actual user IDs
```

To find a user ID: Enable Developer Mode in Discord settings, then right-click a user and select "Copy User ID".

### 3. Local Development

```bash
# Clone the repo
git clone https://github.com/bryanygan/debtbot.git
cd debtbot

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Set environment variable
set DISCORD_BOT_TOKEN=your_token_here  # Windows
# export DISCORD_BOT_TOKEN=your_token_here  # macOS/Linux

# Run the bot
python bot.py
```

## Deployment (Railway)

1. Push this repository to GitHub
2. Create a new project on [Railway](https://railway.app)
3. Connect your GitHub repository
4. Add the environment variable:
   - `DISCORD_BOT_TOKEN` = your bot token
5. Deploy - Railway will automatically detect the Python app

The bot uses a JSON file for storage which persists between deployments on Railway.

## How It Works

- When you use `/owe 10`, it adds $10 to **your** debt
- The `/debt` command shows an embed with who owes who
- Math expressions are safely evaluated (no code injection possible)
- Data is stored in `debt_data.json` and auto-saved after every change

## Project Structure

```
debtbot/
├── bot.py              # Main bot code
├── requirements.txt    # Python dependencies
├── railway.json        # Railway deployment config
├── Procfile            # Process file for deployment
├── .env.example        # Example environment variables
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## License

MIT
