import discord
from discord import app_commands
from discord.ext import commands
import json
import os
import ast
import operator
import re

# Configuration
TOKEN = os.getenv("DISCORD_BOT_TOKEN")
ALLOWED_USER_IDS = [745694160002089130, 1108031578208219326]  # List for consistent ordering
DATA_FILE = os.getenv("DATA_FILE", "debt_data.json")

# Safe math operations
SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_eval_math(expr: str) -> float:
    """Safely evaluate a mathematical expression."""
    # Remove whitespace and dollar signs
    expr = expr.replace(" ", "").replace("$", "")

    # Only allow numbers, operators, parentheses, and decimal points
    if not re.match(r'^[\d\+\-\*\/\(\)\.]+$', expr):
        raise ValueError("Invalid characters in expression")

    try:
        tree = ast.parse(expr, mode='eval')
    except SyntaxError:
        raise ValueError("Invalid mathematical expression")

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return float(node.value)
            raise ValueError("Invalid value")
        elif isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type not in SAFE_OPERATORS:
                raise ValueError(f"Unsupported operator")
            left = _eval(node.left)
            right = _eval(node.right)
            return SAFE_OPERATORS[op_type](left, right)
        elif isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type not in SAFE_OPERATORS:
                raise ValueError(f"Unsupported operator")
            return SAFE_OPERATORS[op_type](_eval(node.operand))
        else:
            raise ValueError("Unsupported expression")

    result = _eval(tree)
    return round(result, 2)


class DebtTracker:
    """
    Handles debt data persistence with net balance tracking.

    Stores a single balance: positive means ALLOWED_USER_IDS[0] owes [1],
    negative means [1] owes [0].
    """

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.data = self._load()

    def _load(self) -> dict:
        """Load debt data from file."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r') as f:
                    data = json.load(f)
                    # Migrate old format if needed
                    if "debts" in data and "balance" not in data:
                        return {"balance": 0.0}
                    return data
            except (json.JSONDecodeError, IOError):
                return {"balance": 0.0}
        return {"balance": 0.0}

    def _save(self):
        """Save debt data to file."""
        with open(self.filepath, 'w') as f:
            json.dump(self.data, f, indent=2)

    def get_balance(self) -> float:
        """
        Get the current balance.
        Positive = ALLOWED_USER_IDS[0] owes [1]
        Negative = ALLOWED_USER_IDS[1] owes [0]
        """
        return self.data.get("balance", 0.0)

    def add_debt(self, user_id: int, amount: float):
        """
        Add to a user's debt. This adjusts the net balance.
        If user[0] owes more, balance increases.
        If user[1] owes more, balance decreases.
        """
        current = self.get_balance()
        if user_id == ALLOWED_USER_IDS[0]:
            # User 0 owes more -> balance increases
            new_balance = current + amount
        else:
            # User 1 owes more -> balance decreases
            new_balance = current - amount
        self.data["balance"] = round(new_balance, 2)
        self._save()

    def set_debt(self, debtor_id: int, amount: float):
        """
        Set the debt so that debtor_id owes the specified amount.
        """
        if debtor_id == ALLOWED_USER_IDS[0]:
            # User 0 owes amount to User 1
            self.data["balance"] = round(amount, 2)
        else:
            # User 1 owes amount to User 0
            self.data["balance"] = round(-amount, 2)
        self._save()

    def clear_all(self):
        """Clear all debts."""
        self.data["balance"] = 0.0
        self._save()

    def get_debt_status(self) -> tuple[int | None, int | None, float]:
        """
        Returns (debtor_id, creditor_id, amount).
        If no debt, returns (None, None, 0.0).
        """
        balance = self.get_balance()
        if balance > 0:
            # User 0 owes User 1
            return (ALLOWED_USER_IDS[0], ALLOWED_USER_IDS[1], balance)
        elif balance < 0:
            # User 1 owes User 0
            return (ALLOWED_USER_IDS[1], ALLOWED_USER_IDS[0], abs(balance))
        else:
            return (None, None, 0.0)


# Bot setup
intents = discord.Intents.default()
intents.messages = True
intents.dm_messages = True

bot = commands.Bot(command_prefix="!", intents=intents)
tracker = DebtTracker(DATA_FILE)


def is_allowed_user():
    """Check if user is allowed to use the bot."""
    async def predicate(interaction: discord.Interaction) -> bool:
        if interaction.user.id not in ALLOWED_USER_IDS:
            await interaction.response.send_message(
                "You don't have permission to use this bot.",
                ephemeral=True
            )
            return False
        return True
    return app_commands.check(predicate)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"Failed to sync commands: {e}")


@bot.tree.command(name="debt", description="View the current debt status")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@is_allowed_user()
async def view_debt(interaction: discord.Interaction):
    """Display the current debt status."""
    debtor_id, creditor_id, amount = tracker.get_debt_status()

    embed = discord.Embed(
        title="Debt Tracker",
        color=discord.Color.blue()
    )

    if amount == 0:
        embed.description = "No debts recorded. You're all square!"
        embed.color = discord.Color.green()
    else:
        embed.description = f"<@{debtor_id}> owes <@{creditor_id}> **${amount:.2f}**"
        embed.color = discord.Color.orange()

    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="owe", description="Add to your debt")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.describe(amount="Amount to add (supports math like 1.5+2.5 or 3*6)")
@is_allowed_user()
async def add_owe(interaction: discord.Interaction, amount: str):
    """Add to the caller's debt."""
    try:
        calculated_amount = safe_eval_math(amount)
    except ValueError as e:
        await interaction.response.send_message(
            f"Invalid amount: {e}. Use numbers and +, -, *, / operators.",
            ephemeral=True
        )
        return

    if calculated_amount <= 0:
        await interaction.response.send_message(
            "Amount must be positive.",
            ephemeral=True
        )
        return

    user_id = interaction.user.id

    # Get old status for display
    old_debtor, old_creditor, old_amount = tracker.get_debt_status()

    # Add the debt
    tracker.add_debt(user_id, calculated_amount)

    # Get new status
    new_debtor, new_creditor, new_amount = tracker.get_debt_status()

    embed = discord.Embed(
        title="Debt Updated",
        color=discord.Color.orange()
    )

    if amount != str(calculated_amount):
        embed.add_field(name="Calculation", value=f"`{amount}` = ${calculated_amount:.2f}", inline=False)

    embed.add_field(name="Added", value=f"${calculated_amount:.2f}", inline=True)

    # Show previous status
    if old_amount == 0:
        embed.add_field(name="Previous", value="All square", inline=True)
    else:
        embed.add_field(name="Previous", value=f"<@{old_debtor}> owed ${old_amount:.2f}", inline=True)

    # Show new status
    if new_amount == 0:
        embed.add_field(name="New Status", value="All square!", inline=True)
    else:
        embed.add_field(name="New Status", value=f"<@{new_debtor}> owes ${new_amount:.2f}", inline=True)

    embed.set_footer(text=f"Added by {interaction.user.display_name}")

    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="clear_debt", description="Clear all debts")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@is_allowed_user()
async def clear_debt(interaction: discord.Interaction):
    """Clear all debts."""
    tracker.clear_all()

    embed = discord.Embed(
        title="Debts Cleared",
        description="All debts have been reset. You're all square!",
        color=discord.Color.green()
    )
    embed.set_footer(text=f"Cleared by {interaction.user.display_name}")

    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="set_debt", description="Set a user's debt to a specific amount")
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.describe(
    user="The user who owes money",
    amount="The amount they owe (supports math expressions)"
)
@is_allowed_user()
async def set_debt(interaction: discord.Interaction, user: discord.User, amount: str):
    """Set a specific user's debt."""
    if user.id not in ALLOWED_USER_IDS:
        await interaction.response.send_message(
            "You can only set debt for authorized users.",
            ephemeral=True
        )
        return

    try:
        calculated_amount = safe_eval_math(amount)
    except ValueError as e:
        await interaction.response.send_message(
            f"Invalid amount: {e}. Use numbers and +, -, *, / operators.",
            ephemeral=True
        )
        return

    # Get old status
    old_debtor, old_creditor, old_amount = tracker.get_debt_status()

    # Set the new debt
    tracker.set_debt(user.id, calculated_amount)

    # Get new status
    new_debtor, new_creditor, new_amount = tracker.get_debt_status()

    embed = discord.Embed(
        title="Debt Set",
        color=discord.Color.purple()
    )

    if amount != str(calculated_amount):
        embed.add_field(name="Calculation", value=f"`{amount}` = ${calculated_amount:.2f}", inline=False)

    # Show previous status
    if old_amount == 0:
        embed.add_field(name="Previous", value="All square", inline=True)
    else:
        embed.add_field(name="Previous", value=f"<@{old_debtor}> owed ${old_amount:.2f}", inline=True)

    # Show new status
    if new_amount == 0:
        embed.add_field(name="New Status", value="All square!", inline=True)
    else:
        embed.add_field(name="New Status", value=f"<@{new_debtor}> owes ${new_amount:.2f}", inline=True)

    embed.set_footer(text=f"Set by {interaction.user.display_name}")

    await interaction.response.send_message(embed=embed)


@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    """Handle command errors."""
    if isinstance(error, app_commands.CheckFailure):
        # Already handled in the check
        return

    await interaction.response.send_message(
        f"An error occurred: {error}",
        ephemeral=True
    )


if __name__ == "__main__":
    if not TOKEN:
        print("Error: DISCORD_BOT_TOKEN environment variable not set")
        exit(1)

    bot.run(TOKEN)
