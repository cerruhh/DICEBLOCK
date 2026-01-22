from discord import app_commands
import discord
import random
import logging
import coloader
import pathlib

# Set logging level

coloader.check_for_config()
logging.basicConfig(level=logging.INFO)

LOG_DIR = pathlib.Path("logs")
LOG_DIR.mkdir(exist_ok=True)

# get the info
token = coloader.get_discord_token()
guild_id = coloader.get_discord_guild_id()

MY_GUILD = discord.Object(id=guild_id)  # replace with your guild id

class MyClient(discord.Client):
    # noinspection PyShadowingNames
    def __init__(self, *, intents: discord.Intents):
        super().__init__(intents=intents)
        # A CommandTree is a special type that holds all the application command
        # state required to make it work. This is a separate class because it
        # allows all the extra state to be opt-in.
        # Whenever you want to work with application commands, your tree is used
        # to store and work with them.
        # Note: When using commands.Bot instead of discord.Client, the bot will
        # maintain its own tree instead.
        self.tree = app_commands.CommandTree(self)

    # In this basic example, we just synchronize the app commands to one guild.
    # Instead of specifying a guild to every command, we copy over our global commands instead.
    # By doing so, we don't have to wait up to an hour until they are shown to the end-user.
    async def setup_hook(self):
        # This copies the global commands over to your guild.
        self.tree.copy_global_to(guild=MY_GUILD)
        await self.tree.sync(guild=MY_GUILD)

intents = discord.Intents.default()
client = MyClient(intents=intents)

@client.event
async def on_ready():
    print(f'Logged in as {client.user} (ID: {client.user.id})')
    print('------')

@client.tree.command(name="roll")
async def roll_cmd(interaction: discord.Interaction, sides: int = 20) -> None:
    if sides == 0:
        await interaction.response.send_message(
            "And thus a black hole appeared and rolled a 0."
        )
        return

    roll_result = random.randint(1, sides)

    embed = discord.Embed(
        title="Dice Roll Result",
        description=f"Rolling a D{sides}.",
        color=discord.Color.purple()
    )

    embed.add_field(
        name="Natural Roll",
        value=f"nat{roll_result}",
        inline=False
    )

    await interaction.response.send_message(embed=embed)


@client.tree.command(name="roll-big")
async def big_roll(interaction: discord.Interaction, dice: int = 2, sides: int = 20):
    if dice == 0:
        await interaction.response.send_message(
            "I threw no dice, yet nothing happened. What a shame."
        )
        return

    if sides == 0:
        await interaction.response.send_message(
            "I threw a dice without sides."
        )
        return

    roll_results: list[int] = [
        random.randint(1, sides) for _ in range(dice)
    ]

    total = sum(roll_results)

    embed = discord.Embed(
        title="Dice Roll Result",
        description=f"Rolling {dice}d{sides}.",
        color=discord.Color.purple()
    )

    embed.add_field(
        name="Natural Rolls",
        value=", ".join(f"nat{roll}" for roll in roll_results),
        inline=False
    )

    embed.add_field(
        name="Total",
        value=str(total),
        inline=False
    )

    await interaction.response.send_message(embed=embed)


@client.tree.command(name="roll-force")
async def force_roll(
    interaction: discord.Interaction,
    dice: int = 2,
    sides: int = 20,
    advantage_roll: bool = True
):
    if dice == 0:
        await interaction.response.send_message(
            "I threw no dice, yet nothing happened. What a shame."
        )
        return

    if sides == 0:
        await interaction.response.send_message(
            "You force dice without sides, yet your hands remain empty"
        )
        return

    roll_results: list[int] = [
        random.randint(1, sides) for _ in range(dice)
    ]

    vantage_roll = max(roll_results) if advantage_roll else min(roll_results)
    vantage_type = "Advantage" if advantage_roll else "Disadvantage"

    embed = discord.Embed(
        title="Forced Roll Result",
        description=f"Rolling {dice}d{sides} with {vantage_type.lower()}.",
        color=discord.Color.purple()
    )

    embed.add_field(
        name="Natural Rolls",
        value=", ".join(f"nat{roll}" for roll in roll_results),
        inline=False
    )

    embed.add_field(
        name=f"{vantage_type} Roll",
        value=str(vantage_roll),
        inline=False
    )

    await interaction.response.send_message(embed=embed)

def check_is_modifier(mod:str) -> bool:
    if mod.startswith("+") or mod.startswith("-"):
        return True
    else:
        return False

@client.tree.command(name="roll-mod-big")
async def mod_roll(interaction: discord.Interaction, dice: int = 2, sides: int = 20, modifier: str = "+1"):
    if dice == 0:
        await interaction.response.send_message("I threw no dice, yet nothing happened. What a shame.")
        return

    if sides == 0:
        await interaction.response.send_message("You modified the dice without sides... nothing happened.")
        return

    roll_results: list[int] = []
    for _ in range(dice):
        roll_results.append(random.randint(1, sides))

    is_positive = not modifier.startswith("-")

    try:
        int(modifier[1:]) if modifier[:1] in "+-" else int(modifier)
    except ValueError:
        await interaction.response.send_message("Invalid modifier")
        return

    mod_num = int(modifier[1:]) if modifier[:1] in "+-" else int(modifier)

    modified_roll_results = [
        i + mod_num if is_positive else i - mod_num
        for i in roll_results
    ]

    embed = discord.Embed(
        title="Modified Dice Roll",
        description=f"Rolling {dice}d{sides} with a modifier of {modifier} per die.",
        color=discord.Color.purple()
    )

    embed.add_field(
        name="Natural Rolls",
        value=", ".join(f"nat{roll}" for roll in roll_results),
        inline=False
    )

    embed.add_field(
        name="Modified Rolls",
        value=", ".join(str(roll) for roll in modified_roll_results),
        inline=False
    )

    embed.add_field(
        name="Final Total",
        value=str(sum(modified_roll_results)),
        inline=False
    )

    await interaction.response.send_message(embed=embed)


@client.tree.command(name="roll-mod")
async def mod_roll_single(interaction: discord.Interaction, sides: int = 20, modifier: str = "+1"):
    if sides == 0:
        await interaction.response.send_message("Black hole.")
        return



    roll_result = random.randint(1, sides)
    is_positive = not modifier.startswith("-")
    print(is_positive)

    try:
        int(modifier[1:]) if modifier[:1] in "+-" else int(modifier)
    except ValueError:
        await interaction.response.send_message("Invalid modifier")
        return

    mod_num = int(modifier[1:]) if modifier[:1] in "+-" else int(modifier)

    mod_roll_result = roll_result + mod_num if is_positive else roll_result - mod_num

    embed = discord.Embed(
        title="Modified Dice Roll",
        color=discord.Color.purple()
    )

    embed.add_field(name="Die", value=f"D{sides}", inline=True)
    embed.add_field(name="Natural Roll", value=str(roll_result), inline=True)
    embed.add_field(name="Modifier", value=modifier, inline=True)
    embed.add_field(name="Final Result", value=str(mod_roll_result), inline=False)

    await interaction.response.send_message(embed=embed)


client.run(token=token)