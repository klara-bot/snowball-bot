from keep_alive import keep_alive
keep_alive()

# snowball_bot.py
import discord
from discord.ext import commands, tasks
import random
import asyncio

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ------------------------
# Player Data
# ------------------------
players = {}

def init_player(user_id):
    if user_id not in players:
        players[user_id] = {
            "hp": 20,
            "snow": 5,
            "ice_fragments": 0,
            "twigs": 0,
            "snowballs": 5,
            "accuracy": 75,
            "dodge": 10,
            "armor": 0,
            "score": 0,
            "xp": 0,
            "level": 1,
            "inventory": {"wool_gloves": False, "ice_shield": False, "snow_boots": False, "scarf": False},
            "dodge_active": False,
            "block_active": False
        }

# ------------------------
# Utility Functions
# ------------------------
def level_up(user_id):
    player = players[user_id]
    if player["xp"] >= player["level"] * 50:
        player["level"] += 1
        player["xp"] = 0
        return True
    return False

def cute_text_hit(target_name, damage):
    messages = [
        f"❄️ Boosh! A snowball hits {target_name} for {damage} damage! Someone grab the cocoa!",
        f"☃️ Splat! {target_name} got snowed on for {damage} damage! How chilly!",
        f"😂 Whoops! {target_name} took {damage} damage and slipped a little. Classic!"
    ]
    return random.choice(messages)

def cute_text_miss(target_name):
    messages = [
        f"😆 Your snowball misses {target_name} completely and flies into a nearby bush!",
        f"❄️ Missed! {target_name} laughs as the snowball harmlessly bounces off.",
        f"😂 Oof! That snowball veered off course and tickled {target_name}'s nose!"
    ]
    return random.choice(messages)

def cute_text_dodge():
    messages = [
        "💨 You duck like a ninja! Snowball whizzes past your head.",
        "😂 Oof! That snowball nearly gave you a wedgie. Nice save!",
        "❄️ Quick! You dodge behind a snowdrift just in time."
    ]
    return random.choice(messages)

# ------------------------
# Commands
# ------------------------

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}!")

# ------------------------
# Gather Snow
# ------------------------
@bot.command()
async def gather(ctx):
    init_player(ctx.author.id)
    player = players[ctx.author.id]
    snow_found = random.randint(3, 8)
    player["snow"] += snow_found
    ice_chance = random.randint(1, 100)
    msg = f"☃️ You gathered {snow_found} snow."
    if ice_chance <= 1:  # 1% chance
        player["ice_fragments"] += 1
        msg += " Lucky! You also found an Ice Fragment!"
    await ctx.send(msg)

# ------------------------
# Craft Items
# ------------------------
@bot.command()
async def craft(ctx, item_type: str, amount: int = 1):
    init_player(ctx.author.id)
    player = players[ctx.author.id]
    item_type = item_type.lower()
    crafted = 0
    msg = ""
    
    for _ in range(amount):
        if item_type == "snowball" and player["snow"] >= 1:
            player["snow"] -= 1
            player["snowballs"] += 1
            crafted += 1
        elif item_type == "iceball" and player["snow"] >= 1 and player["ice_fragments"] >= 1:
            player["snow"] -= 1
            player["ice_fragments"] -= 1
            player["snowballs"] += 1
            crafted += 1
        elif item_type == "slushball" and player["snow"] >= 2:
            player["snow"] -= 2
            player["snowballs"] += 1
            crafted += 1
        elif item_type == "powderbomb" and player["snow"] >= 3:
            player["snow"] -= 3
            player["snowballs"] += 1
            crafted += 1
        else:
            msg += f"❌ Not enough resources to craft {item_type}.\n"
    
    if crafted > 0:
        msg += f"🛠️ Crafted {crafted} {item_type}(s)! They look ready for chaos!"
    
    await ctx.send(msg)

# ------------------------
# Throw Snowball
# ------------------------
@bot.command()
async def throw(ctx, target: discord.Member, snowball_type: str = "snowball"):
    init_player(ctx.author.id)
    init_player(target.id)
    player = players[ctx.author.id]
    target_player = players[target.id]

    if player["snowballs"] <= 0:
        await ctx.send("❌ You have no snowballs! Gather or craft some first.")
        return
    
    # Deduct snowball
    player["snowballs"] -= 1
    
    # Base calculations
    accuracy = player["accuracy"]
    dodge = target_player["dodge"]
    crit_chance = 5
    damage = 3
    
    if snowball_type.lower() == "iceball":
        damage = 5
        accuracy -= 10
    elif snowball_type.lower() == "slushball":
        damage = 2
        accuracy += 10
    elif snowball_type.lower() == "powderbomb":
        damage = 0
        accuracy -= 5
    
    # Hit roll
    hit_roll = random.randint(1, 100)
    if hit_roll <= (accuracy - dodge):
        crit_roll = random.randint(1, 100)
        if crit_roll <= crit_chance:
            damage *= 2
            target_player["hp"] -= damage
            player["xp"] += 10
            target_player["dodge_active"] = False
            msg = f"💥 Critical hit! {target.mention} takes {damage} damage!"
        else:
            target_player["hp"] -= damage
            player["xp"] += 5
            msg = cute_text_hit(target.mention, damage)
    else:
        msg = cute_text_miss(target.mention)
    
    # Check target HP
    if target_player["hp"] <= 0:
        msg += f"\n☠️ {target.mention} has been knocked out!"
    
    # Level up check
    if level_up(ctx.author.id):
        msg += f"\n⭐ {ctx.author.mention} leveled up! Now level {players[ctx.author.id]['level']}!"
    
    await ctx.send(msg)

# ------------------------
# Dodge
# ------------------------
@bot.command()
async def dodge(ctx):
    init_player(ctx.author.id)
    player = players[ctx.author.id]
    player["dodge_active"] = True
    player["dodge"] += 20
    await ctx.send(cute_text_dodge())

# ------------------------
# Stats
# ------------------------
@bot.command()
async def stats(ctx):
    init_player(ctx.author.id)
    player = players[ctx.author.id]
    msg = f"""📊 **{ctx.author.display_name}'s Stats**
HP: {player['hp']}
Snowballs: {player['snowballs']}
Snow: {player['snow']}
Ice Fragments: {player['ice_fragments']}
Accuracy: {player['accuracy']}%
Dodge: {player['dodge']}%
Score: {player['score']}
XP: {player['xp']}
Level: {player['level']}
"""
    await ctx.send(msg)
import time

# ------------------------
# Ambush Cooldowns
# ------------------------
ambush_cooldowns = {}  # Stores user_id: timestamp of last ambush

# ------------------------
# Ambush Command
# ------------------------
@bot.command()
async def ambush(ctx, target: discord.Member):
    init_player(ctx.author.id)
    init_player(target.id)
    player = players[ctx.author.id]
    target_player = players[target.id]

    # Cooldown check (1 hour = 3600 seconds)
    now = time.time()
    last_ambush = ambush_cooldowns.get(ctx.author.id, 0)
    if now - last_ambush < 3600:
        remaining = int(3600 - (now - last_ambush))
        minutes = remaining // 60
        seconds = remaining % 60
        await ctx.send(f"⏳ Ambush is on cooldown! Try again in {minutes}m {seconds}s.")
        return

    # Deduct one snowball for ambush
    if player["snowballs"] <= 0:
        await ctx.send("❌ You have no snowballs to ambush with! Gather or craft some first.")
        return
    player["snowballs"] -= 1

    # Ambush attack: +15% accuracy, crit chance same
    accuracy = player["accuracy"] + 15
    dodge = target_player["dodge"]
    crit_chance = 5
    damage = 3

    # Random damage type (choose a fun flavor)
    snowball_types = ["sneaky snowball", "icy sneakball", "slush sneak"]
    chosen_type = random.choice(snowball_types)

    hit_roll = random.randint(1, 100)
    if hit_roll <= (accuracy - dodge):
        crit_roll = random.randint(1, 100)
        if crit_roll <= crit_chance:
            damage *= 2
            target_player["hp"] -= damage
            player["xp"] += 10
            msg = f"💥 Sneaky critical! {ctx.author.mention} ambushes {target.mention} with a {chosen_type} for {damage} damage! Ouch!"
        else:
            target_player["hp"] -= damage
            player["xp"] += 5
            msg = f"🤫 {ctx.author.mention} ambushes {target.mention} with a {chosen_type} for {damage} damage!"
    else:
        msg = f"😂 {ctx.author.mention}'s ambush missed! {target.mention} spots the attack and laughs!"

    # Knockout check
    if target_player["hp"] <= 0:
        msg += f"\n☠️ {target.mention} has been knocked out!"

    # Update cooldown
    ambush_cooldowns[ctx.author.id] = now

    await ctx.send(msg)

@bot.command()
async def rules(ctx):
    embed = discord.Embed(
        title="❄️ Discord Snowball Fight Rules 🎯",
        description="Get ready for epic snowball battles! Cute, chaotic, and hilarious action awaits!",
        color=0x1E90FF  # icy blue
    )

    embed.add_field(
        name="🧊 1. Player Stats",
        value=(
            "• **HP:** Starts at 20. Hit 0 → knocked out! ☠️\n"
            "• **Snowballs:** Ammo for attacks. ❄️\n"
            "• **Accuracy:** Base 75% chance to hit. 🎯\n"
            "• **Dodge:** Base 10%. Use `!dodge` to increase. 💨\n"
            "• **Score:** Counts your hits. ⭐\n"
            "• **Level / XP:** Gain XP from actions. 🆙"
        ),
        inline=False
    )

    embed.add_field(
        name="☃️ 2. Gather & Craft",
        value=(
            "`!gather` → 3–8 snow, 1% chance for Ice Fragment ❄️\n"
            "`!craft snowball <amount>` → Basic (3 dmg)\n"
            "`!craft iceball <amount>` → Iceball (5 dmg, harder to hit)\n"
            "`!craft slushball <amount>` → Slushball (2 dmg, easier to hit)\n"
            "`!craft powderbomb` → Powder Bomb (0 dmg, reduces target accuracy 1 turn)\n"
            "🛠️ Crafting uses resources!"
        ),
        inline=False
    )

    embed.add_field(
        name="🎯 3. Attack & Defense",
        value=(
            "`!throw @player <snowball_type>` → Hit/miss/crit! 😆\n"
            "`!dodge` → +20% dodge for next attack 💨\n"
            "`!ambush @player` → Sneaky +15% accuracy, 1-hour cooldown ⏳\n"
            "HP 0 → knocked out!"
        ),
        inline=False
    )

    embed.add_field(
        name="❄️ 4. Inventory & Stats",
        value=(
            "• Start with 5 snowballs ❄️\n"
            "• Replenish by gathering or crafting\n"
            "`!stats` → Check HP, snowballs, XP, and more"
        ),
        inline=False
    )

    embed.add_field(
        name="🌟 5. XP & Level",
        value=(
            "• Hit → +5 XP\n"
            "• Critical hit → +10 XP\n"
            "• Dodge → +2 XP\n"
            "• Miss → 0 XP\n"
            "Level up every 50 XP 🆙"
        ),
        inline=False
    )

    embed.add_field(
        name="😆 6. Fun Flavor",
        value=(
            "Expect hilarious messages for every action:\n"
            "• Hits: ❄️ Boosh! Snowball hits @player!\n"
            "• Misses: 😂 Whoops! Snowball misses!\n"
            "• Dodge: 💨 You duck like a ninja!\n"
            "• Ambush: 🤫 Sneaky attack lands perfectly!"
        ),
        inline=False
    )

    embed.set_footer(text="Have fun and enjoy the chaos! ☃️")

    await ctx.send(embed=embed)


# ------------------------
# Run Bot
# ------------------------
import os
bot.run(os.getenv("TOKEN"))
