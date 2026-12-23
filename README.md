# DebtBot

A simple Discord bot for tracking debt between two friends. Works directly in your DMs with each other using Discord's User-Installable Apps feature.

## Features

- **Net balance tracking** - Single running total, not separate debts
- **Transaction history** - Every transaction is recorded with timestamps
- **Use in DMs** - Works in your DM conversation with your friend
- **Math support** - Use expressions like `1.5+2.5+(3*6)` directly in commands
- **Automatic offsetting** - When you owe money, it reduces what they owe you
- **Persistent storage** - Data survives restarts and redeployments

## Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/debt` | View current debt status | `/debt` |
| `/owe` | Add to your debt (offsets theirs) | `/owe 15` or `/owe 5.5+10+(2*3)` |
| `/set_debt` | Set a user's debt to a specific amount | `/set_debt user:@friend amount:50` |
| `/clear_debt` | Reset debt to $0 | `/clear_debt` |
| `/history` | View transaction history | `/history` or `/history count:20` or `/history days:7` |

## How It Works

The bot tracks a **single net balance** between you and your friend:

| Scenario | Result |
|----------|--------|
| Mav owes $74.74, then you `/owe 1.50` | Mav now owes $73.24 |
| You owe $20, then you `/owe 5` | You now owe $25 |
| Mav owes $10, then you `/owe 15` | You now owe $5 |

- `/owe` always adds to **your** debt, which offsets theirs
- `/set_debt @user 50` sets that user to owe $50
- `/debt` shows one clean line: who owes whom

## Setup

### 1. Discord Developer Portal

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application or select your existing one
3. Go to the **Bot** tab:
   - Copy your bot token (keep it secret!)
   - Disable "Public Bot" if you want it private
4. Go to **Installation** in the left sidebar:
   - Enable **User Install** under Installation Contexts
   - Set Install Link to **Discord Provided Link**
   - Under Default Install Settings > User Install, add scope: `applications.commands`
5. Copy the install link for later

### 2. Configure Allowed Users

Edit `bot.py` and update the `ALLOWED_USER_IDS` list with your Discord user IDs:

```python
ALLOWED_USER_IDS = [123456789, 987654321]  # Replace with actual user IDs
```

To find a user ID: Enable Developer Mode in Discord settings, then right-click a user and select "Copy User ID".

### 3. Install the App

**Both you and your friend need to do this:**

1. Open the install link from step 1
2. Select **"Add to My Apps"** (not "Add to Server")
3. Authorize it

Once both users have installed the app, you can use `/debt`, `/owe`, etc. directly in your DM conversation with each other.

### 4. Local Development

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
4. Add environment variables:
   - `DISCORD_BOT_TOKEN` = your bot token
   - `DATA_FILE` = `/data/debt_data.json`
5. Create a **Volume** for persistent storage:
   - Click **+ New** → **Volume**
   - Set mount path to `/data`
   - Attach to your service
6. Deploy - Railway will automatically detect the Python app

The volume ensures your debt data and transaction history persist across deploys, restarts, and outages.

### Changing Railway settings

Build, start, restart and volume settings live in `.railway/railway.ts`. Pushing does not apply edits to that file; with an up-to-date Railway CLI (`railway upgrade`), run:

```bash
npm install --prefix .railway   # first time only
railway config plan             # preview
railway config apply            # apply to Railway
```

Keep the `data` volume in that file: it holds the debt history. Variables are managed in the Railway dashboard.

## Project Structure

```
debtbot/
├── bot.py              # Main bot code
├── requirements.txt    # Python dependencies
├── .railway/railway.ts  # Railway deployment config
├── Procfile            # Process file for deployment
├── .env.example        # Example environment variables
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## License

MIT
