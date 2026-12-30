import discord
import random
from discord.ext import commands
import json
import datetime
import asyncio
import itertools
import os
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')
if not TOKEN:
    raise ValueError("DISCORD_TOKEN environment variable is not set.")

try:
    with open('prefixes.json', 'r') as f:
        prefixes = json.load(f)
except FileNotFoundError:
    prefixes = {}
except json.JSONDecodeError:
    prefixes = {}

def get_prefix(client, message):
    prefix = prefixes.get(str(message.guild.id), 'c')
    if prefix.isalpha() and len(prefix) == 1:
        return [prefix.lower(), prefix.upper()]
    return prefix

def save_prefix(guild_id, new_prefix):
    prefixes[str(guild_id)] = new_prefix
    with open('prefixes.json', 'w') as f:
        json.dump(prefixes, f, indent=4)

intents = discord.Intents.all()
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="c", intents=intents, help_command=None)

def load_player_cash(filename='player_cash.json'):
    try:
        with open(filename, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        return {}
def save_player_cash(player_cash, filename='player_cash.json'):
    with open(filename, 'w') as file:
        json.dump(player_cash, file, indent=4)
        

def contains_alpha_or_symbol(string):
    return any(char.isalpha() and char != '-' for char in string)

player_cash = load_player_cash()

max_bet = 250000

# coinflip ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
        
@bot.command(name="cf",aliases=["coinflip" , "coin" , "flip", "f"])
async def cf(ctx, bet_amount: str = None, side: str = None):
    global player_cash
    
    user_id = str(ctx.author.id)
    
    if bet_amount == None:
         await ctx.send(f"**🚫 | {ctx.author.display_name}**, Invalid arguments!!")
        
    elif bet_amount == "all":
        if user_id not in player_cash or player_cash[user_id] == 0:
            await ctx.send(f"🚫**| {ctx.author.display_name}**, You don't have enough cowoncy! (/set_cash)")
            return
        elif player_cash[user_id] >= max_bet:
            bet_amount = max_bet
        else:
            bet_amount = player_cash[user_id]
        # else:
        #     bet_amount = player_cash[user_id]
            
    elif contains_alpha_or_symbol(bet_amount):
        bet_amount = 1
    elif int(bet_amount) < 0:
        await ctx.send(f"🚫**| {ctx.author.display_name}**, Do you understand how cowoncy works..??")
        return
    elif int(bet_amount) >= max_bet:
        bet_amount = max_bet
    else:
        bet_amount = int(bet_amount)
        
    if side is None:
        side = "h"
    else:
        side = side.lower()
        if side != "t":
            side = "h"
        else:
            side = "t" 
    
    if user_id not in player_cash:
            await ctx.send(f"🚫**| {ctx.author.display_name}**, You don't have enough cowoncy! (/set_cash)")
            return
    
    if player_cash[user_id] < int(bet_amount):
        await ctx.send(f"🚫**| {ctx.author.display_name}**, You don't have enough cowoncy! (/set_cash)")
        return

    player_cash[user_id] -= bet_amount
    save_player_cash(player_cash)
    
    formatted_bet_amount = "{:,}".format(int(bet_amount))
    
    if side == "h":
        message = await ctx.send(f'''**{ctx.author.display_name}** spent <:owo:1236688337587404821> **{formatted_bet_amount}** and chose **heads**
The coin spins... <a:coin_flip:1239171332638511125>''')
    else:
        message = await ctx.send(f'''**{ctx.author.display_name}** spent <:owo:1236688337587404821> **{formatted_bet_amount}** and chose **tails**
The coin spins... <a:coin_flip:1239171332638511125>''')
    
    result = random.choices(['h', 't'],weights=[0.5,0.5],k = 1)[0]
    await discord.utils.sleep_until(ctx.message.created_at + datetime.timedelta(seconds = 3))
    
    if result == side:
        winnings = bet_amount * 2
        player_cash[user_id] += winnings
        save_player_cash(player_cash)
        winnings = "{:,}".format(winnings)
        if side == "h":
            await message.edit(content = f'''**{ctx.author.display_name}** spent <:owo:1236688337587404821> **{formatted_bet_amount}** and chose **heads**
The coin spins... <:coin_head:1239170790394695741> and you won <:owo:1236688337587404821> **{winnings}**!!''')
        else:
            await message.edit(content = f'''**{ctx.author.display_name}** spent <:owo:1236688337587404821> **{formatted_bet_amount}** and chose **tails**
The coin spins... <:coin_tail:1239171070129471519> and you won <:owo:1236688337587404821> **{winnings}**!!''')
    else:
        if side == "h":
            await message.edit(content = f'''**{ctx.author.display_name}** spent <:owo:1236688337587404821> **{formatted_bet_amount}** and chose **heads**
The coin spins... <:coin_tail:1239171070129471519> and you lost it all:c''')
        else:
            await message.edit(content = f'''**{ctx.author.display_name}** spent <:owo:1236688337587404821> **{formatted_bet_amount}** and chose **tails**
The coin spins...  <:coin_head:1239170790394695741> and you lost it all:c''')

# cash ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
        
@bot.command(name="cash",aliases=["ash"])
async def cash(ctx, user:discord.User = None):
    if user == None:
        player_cash = load_player_cash()
        user_id = str(ctx.author.id)
        if user_id not in player_cash:
            await ctx.send("You don't have any cowoncy!")
        else:
            formatted_player_cash = "{:,}".format(player_cash[user_id])
            await ctx.send(f'<:owo:1236688337587404821>** | {ctx.author.display_name}**, you currently have **__{formatted_player_cash}__** **cowoncy!**')
    else:
        player_cash = load_player_cash()
        user_id = str(user.id)
        if user_id not in player_cash:
            await ctx.send(f"<:owo:1236688337587404821>** | {user.display_name}** currently have **__0__** **cowoncy!**")
        else:
            formatted_player_cash = "{:,}".format(player_cash[user_id])
            await ctx.send(f'<:owo:1236688337587404821>** | {user.display_name}** currently have **__{formatted_player_cash}__** **cowoncy!**')

# slots ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
            
@bot.command(name="s",aliases=["slots","slot"])
async def s(ctx,bet_amount:str = None):
    global player_cash
    
    user_id = str(ctx.author.id)
    slot = ["<:slot_eggplant:1239638248817430529>","<:slot_heart:1239950742786277526>","<:slot_cherry:1239638479332179980>","<:slot_cowoncy:1239950514356224020>","<:slot_o:1239949449866776598>","<:slot_w:1239950197472100514>"]
    slot_rolling = "<a:slot_rolling:1239951319511470111>"
    combination = list(itertools.product(slot, repeat=3))
    valid_combination = [comb for comb in combination 
    if comb[0] != slot[5] and comb[2] != slot[5] and comb[1] != slot[4]]
    
    weights = {
        (slot[0], slot[0], slot[0]): 0.2,   # eggplant 20% chance
        (slot[1], slot[1], slot[1]): 0.15,   # heart 15% chance
        (slot[2], slot[2], slot[2]): 0.05,   # cherry 5% chance
        (slot[3], slot[3], slot[3]): 0.025,  # cowoncy 2.5% chance
        (slot[4], slot[5], slot[4]): 0.01    # OwO 1% chance
    }
    non_winning_weight = 1 # 56.5% lose chance

    scaling_factor = 1000

    weighted_list = []
    for comb, weight in weights.items():
        count = int(weight * scaling_factor)
        weighted_list.extend([comb] * count)

    total_non_winning_count = int(non_winning_weight * scaling_factor)

    non_winning_combinations = [
        comb for comb in valid_combination if tuple(comb) not in weights
    ]
    if non_winning_combinations:
        non_winning_repeats = total_non_winning_count // len(non_winning_combinations)
    else:
        non_winning_repeats = 0

    for comb in non_winning_combinations:
        weighted_list.extend([comb] * non_winning_repeats)

    while len(weighted_list) < scaling_factor:
        weighted_list.append(random.choice(non_winning_combinations))

    reel = random.choice(weighted_list)
    
    if bet_amount == None:
        bet_amount = 1
        
    elif bet_amount == "all":
        if user_id not in player_cash or player_cash[user_id] == 0:
            await ctx.send(f"🚫**| {ctx.author.display_name}**, You don't have enough cowoncy! (/set_cash)")
            return
        elif player_cash[user_id] >= max_bet:
            bet_amount = max_bet
        else:
            bet_amount = player_cash[user_id]
        # else:
        #     bet_amount = player_cash[user_id]
            
    elif contains_alpha_or_symbol(bet_amount):
        bet_amount = 1
    elif int(bet_amount) < 0:
        await ctx.send(f"🚫**| {ctx.author.display_name}**, that... thats not how it works.")
        return
    elif int(bet_amount) >= max_bet:
        bet_amount = max_bet
    else:
        bet_amount = int(bet_amount)
    
    if user_id not in player_cash:
            await ctx.send(f"🚫**| {ctx.author.display_name}**, You don't have enough cowoncy! (/set_cash)")
            return
    
    if player_cash[user_id] < int(bet_amount):
        await ctx.send(f"🚫**| {ctx.author.display_name}**, You don't have enough cowoncy! (/set_cash)")
        return

    player_cash[user_id] -= bet_amount
    save_player_cash(player_cash)
    
    if len(set(reel)) == 1 and reel[0] == slot[0]:
        winnings = bet_amount
        player_cash[user_id] += winnings
        save_player_cash(player_cash)
        winnings = "{:,}".format(winnings)
    elif len(set(reel)) == 1 and reel[0] == slot[1]:
        winnings = bet_amount * 2
        player_cash[user_id] += winnings
        save_player_cash(player_cash)
        winnings = "{:,}".format(winnings)
    elif len(set(reel)) == 1 and reel[0] == slot[2]:
        winnings = bet_amount * 3
        player_cash[user_id] += winnings
        save_player_cash(player_cash)
        winnings = "{:,}".format(winnings)
    elif len(set(reel)) == 1 and reel[0] == slot[3]:
        winnings = bet_amount * 4
        player_cash[user_id] += winnings
        save_player_cash(player_cash)
        winnings = "{:,}".format(winnings)
    elif reel[0] == slot[4] and reel[1] == slot[5] and reel[2] == slot[4]:
        winnings = bet_amount * 10
        player_cash[user_id] += winnings
        save_player_cash(player_cash)
        winnings = "{:,}".format(winnings)
    else:
        winnings = 0
    
    formatted_bet_amount = "{:,}".format(int(bet_amount))
    
    message = await ctx.send(f"""**  `___SLOTS___`**
` ` {slot_rolling} {slot_rolling} {slot_rolling}` ` {ctx.author.display_name} bet <:owo:1236688337587404821> {formatted_bet_amount}
  `|         |`
  `|         |`""")
    
    await asyncio.sleep(1)
    
    await message.edit(content = f"""**  `___SLOTS___`**
` ` {reel[0]} {slot_rolling} {slot_rolling}` ` {ctx.author.display_name} bet <:owo:1236688337587404821> {formatted_bet_amount}
  `|         |`
  `|         |`""")
    
    await asyncio.sleep(1)
    
    await message.edit(content = f"""**  `___SLOTS___`**
` ` {reel[0]} {slot_rolling} {reel[2]}` ` {ctx.author.display_name} bet <:owo:1236688337587404821> {formatted_bet_amount}
  `|         |`
  `|         |`""")
    
    await asyncio.sleep(1)
    
    if winnings != 0:
        await message.edit(content = f"""**  `___SLOTS___`**
` ` {reel[0]} {reel[1]} {reel[2]}` ` {ctx.author.display_name} bet <:owo:1236688337587404821> {formatted_bet_amount}
  `|         |` and won <:owo:1236688337587404821> {winnings}
  `|         |`""")
    else:
        await message.edit(content = f"""**  `___SLOTS___`**
` ` {reel[0]} {reel[1]} {reel[2]}` ` {ctx.author.display_name} bet <:owo:1236688337587404821> {formatted_bet_amount}
  `|         |`  and won nothing... :c
  `|         |`""")
        
# blackjack ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
        
static_cards = [
    ":as:", ":ah:", ":ac:", "<:ad:1281841671042240532>",
    "<:ks:1281841707511713813>", ":kh:", ":kc:", "<:kd:1281568798054285343>",
    ":qs:", ":qh:", ":qc:", ":qd:",
    ":js:", ":jh:", ":jc:", ":jd:",
    ":10s:", "<:10h:1281841649181397033>", "<:10c:1281568775891845131>", "<:10d:1281841632420827136>",
    ":9s:", ":9h:", ":9c:", ":9d:",
    ":8s:", ":8h:", ":8c:", ":8d:",
    ":7s:", ":7h:", ":7c:", ":7d:",
    ":6s:", ":6h:", ":6c:", ":6d:",
    ":5s:", "<:5h:1281568742613975102>", "<:5c:1281841530406961222>", ":5d:",
    ":4s:", ":4h:", ":4c:", "<:4d:1281568723227906048>",
    "<:3s:1281841475268902913>", ":3h:", ":3c:", "<:3d:1281841453680562247>",
    ":2s:", ":2h:", "<:2c:1281841423943204865>", "<:2d:1281568689770205297>"
]

gif_cards = [
    ":asf:", "<a:ahf:1282174023203160095>", ":acf:", "<a:adf:1282174007222997052>",
    "<a:ksf:1282174065628680294>", ":khf:", ":kcf:", "<a:kdf:1282174050948616222>",
    ":qsf:", ":qhf:", ":qcf:", ":qdf:",
    ":jsf:", ":jhf:", ":jcf:", ":jdf:",
    ":10sf:", "<a:10hf:1282173961421197393>", "<a:10cf:1282173916084961311>", "<a:10df:1282173932580896808>",
    ":9sf:", ":9hf:", ":9cf:", ":9df:",
    ":8sf:", ":8hf:", ":8cf:", ":8df:",
    ":7sf:", ":7hf:", ":7cf:", ":7df:",
    ":6sf:", ":6hf:", "<a:6cf:1282173898623815746>", ":6df:",
    "<a:5sf:1282173885877456960>", ":5hf:", "<a:5cf:1282173855422480485>", ":5df:",
    ":4sf:", ":4hf:", ":4cf:", "<a:4df:1282173838700056678>",
    "<a:3sf:1282173798354911343>", ":3hf:", ":3cf:", "<a:3df:1282173782206709861>",
    ":2sf:", ":2hf:", "<a:2cf:1282173749923287163>", "<a:2df:1282173766738251898>"
]

def count_sublists(lst):
    return sum(1 for item in lst if isinstance(item, list))


def calculate_score(hand):
    score = 0
    ace_count = 0
    

    if count_sublists(hand) >= 2:
        for card in hand:
            card_value = card[0]
            if card_value.startswith("<a"):
                card_value = card_value.replace("<a","")  
            elif card_value.startswith("<"):
                card_value = card_value.replace("<","")
                
            
            if len(card_value) <= 1:
                break
            
            if card_value.startswith((':j', ':q', ':k', ':10')):
                score += 10
            elif card_value.startswith(':a'): 
                ace_count += 1
                score += 11  
            else:  
                score += int(card_value[1]) 
    else:
        card_value = hand[0]
        
        if card_value.startswith("<a"):
            card_value = card_value.replace("<a","")  
        elif card_value.startswith("<"):
            card_value = card_value.replace("<","")
        
        if card_value.startswith((':j', ':q', ':k', ':10')): 
            score += 10
        elif card_value.startswith(':a'):  
            ace_count += 1
            score += 11  
        else:  
            score += int(card_value[1])  

    while score > 21 and ace_count > 0:
        score -= 10
        ace_count -= 1

    has_ace = ace_count > 0  
    return score, has_ace


def draw_card(deck, used_cards):
    while True:
        card_index = random.randint(0, 51)
        if card_index not in used_cards:
            used_cards.add(card_index)
            card = deck[card_index]
            return card, card_index

def staticization(hand):
    
    static_hand = []
    
    if count_sublists(hand) >= 2:
        for card in hand:
            card_index = int(card[1])
            static_card = static_cards[card_index]
            static_hand.append([static_card,card_index])
    else:
        card_index = int(hand[1])
        static_card = static_cards[card_index]
        static_hand.append([static_card,card_index])
    
    return static_hand
    

async def resume_game(ctx, game_data):
    
    player_hand = staticization(game_data["player_hand"])
    dealer_hand = staticization(game_data["dealer_hand"][0]) + [game_data["dealer_hand"][1]]
    
    player_score, player_has_ace = calculate_score(player_hand)
    dealer_visible_score, _ = calculate_score(dealer_hand[0])
    
    player_display_score = f"[{player_score}]"
    if player_has_ace:
        player_display_score += "*"
    
    embed = discord.Embed(color=0x7dbbeb)
    embed.set_author(name=f"{ctx.author.name}, you bet {"{:,}".format(game_data["bet_amount"])} to play blackjack", icon_url=ctx.author.display_avatar.url)
    dealer_display = f"{dealer_hand[0][0]} <:cardback:1281207630668369920>" 
    embed.add_field(name=f"Dealer `[{dealer_visible_score}+?]`", value=dealer_display)
    embed.add_field(name=f"{ctx.author.name} `{player_display_score}`", value=" ".join([card[0] for card in player_hand]))
    embed.set_footer(text="🎲 ~ resuming previous game")

    msg = await ctx.send(embed=embed)
    await msg.add_reaction("👊")
    await msg.add_reaction("🛑")
    
    game_data["player_hand"] = player_hand
    game_data["dealer_hand"] = dealer_hand

    game_data["msg_id"] = msg.id
    with open('bj_progress.json', 'w') as file:
        json.dump({str(ctx.author.id): game_data}, file)

@bot.command(name="bj", aliases=["blackjack", "21"])
async def bj(ctx, bet_amount: str = None):
    global player_cash
    
    user_id = str(ctx.author.id)
    
    # Bet
    if bet_amount is None:
        bet_amount = 1
        
    elif bet_amount == "all":
        if user_id not in player_cash or player_cash[user_id] == 0:
            await ctx.send(f"🚫**| {ctx.author.display_name}**, You don't have enough cowoncy! (/set_cash)")
            return
        elif player_cash[user_id] >= max_bet:
            bet_amount = max_bet
        else:
            bet_amount = player_cash[user_id]
            
    elif contains_alpha_or_symbol(bet_amount):
        bet_amount = 1
    elif int(bet_amount) < 0:
        await ctx.send(f"🚫**| {ctx.author.display_name}**, that... thats not how it works.")
        return
    elif int(bet_amount) >= max_bet:
        bet_amount = max_bet
    else:
        bet_amount = int(bet_amount)
    
    if user_id not in player_cash:
        await ctx.send(f"🚫**| {ctx.author.display_name}**, You don't have enough cowoncy! (/set_cash)")
        return
    
    if player_cash[user_id] < int(bet_amount):
        await ctx.send(f"🚫**| {ctx.author.display_name}**, You don't have enough cowoncy! (/set_cash)")
        return

    player_cash[user_id] -= bet_amount
    save_player_cash(player_cash)
    
    
    try:
        with open('bj_progress.json', 'r') as file:
            game_data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        game_data = {}

    if str(user_id) in game_data:
        await resume_game(ctx, game_data[str(user_id)])
        return
    
    used_cards = set()
    player_hand = []
    dealer_hand = []

    for _ in range(2):
        player_card = draw_card(gif_cards, used_cards)
        player_hand.append(list(player_card))

    for _ in range(2):
        dealer_card = draw_card(gif_cards, used_cards)
        dealer_hand.append(dealer_card)

    # Save
    game_data[str(user_id)] = {
        "player_hand": player_hand,
        "dealer_hand": dealer_hand,
        "used_cards": list(used_cards),
        "bet_amount": bet_amount
    }

    with open('bj_progress.json', 'w') as file:
        json.dump(game_data, file)
    
    
    player_score, player_has_ace = calculate_score(player_hand)
    dealer_visible_score, _ = calculate_score(dealer_hand[0])
    
    player_display_score = f"[{player_score}]"
    if player_has_ace:
        player_display_score += "*"

    embed = discord.Embed(color=0x7dbbeb)
    embed.set_author(name=f"{ctx.author.name}, you bet {"{:,}".format(bet_amount)} to play blackjack", icon_url=ctx.author.display_avatar.url)
    embed.add_field(name=f"Dealer `[{dealer_visible_score}+?]`", value=f"{dealer_hand[0][0]} <:cardback:1281207630668369920>")
    embed.add_field(name=f"{ctx.author.name} `{player_display_score}`", value=" ".join([card[0] for card in player_hand]))
    embed.set_footer(text="🎲 ~ game in progress")

    msg = await ctx.send(embed=embed)
    await msg.add_reaction("👊") 
    await msg.add_reaction("🛑")  


    game_data[str(user_id)]["msg_id"] = msg.id
    with open('bj_progress.json', 'w') as file:
        json.dump(game_data, file)
        
RED_COLOR = discord.Color.from_rgb(255, 0, 0)  
YELLOW_COLOR = discord.Color.from_rgb(255, 255, 0)  
GREY_COLOR = discord.Color.from_rgb(128, 128, 128)  

async def handle_hit(reaction, user, game_data):
    user_id = str(user.id)
    if user_id not in game_data:
        return

    game = game_data[user_id]
    used_cards = set(game["used_cards"])

    new_card = draw_card(gif_cards, used_cards)

    player_hand = staticization(game["player_hand"])  
    player_hand.append(list(new_card))  # Append new card

    player_score, player_has_ace = calculate_score(player_hand)

    dealer_hand = staticization(game["dealer_hand"][0]) + [game["dealer_hand"][1]]
    
    dealer_score, _ = calculate_score(dealer_hand)

    if player_score > 21:
        while dealer_score < 17:
            dealer_card = list(draw_card(gif_cards, used_cards))
            dealer_hand.append(dealer_card)
            dealer_score, _ = calculate_score(dealer_hand)
        
        dealer_display = " ".join([card[0] for card in dealer_hand])

        if dealer_score > 21:
            outcome = "tie"
            color = GREY_COLOR
            winnings = game["bet_amount"]
            player_cash[user_id] += winnings
            save_player_cash(player_cash)
            footer_text = "🎲 ~ You both bust!"
        else:
            outcome = "lose"
            color = RED_COLOR
            footer_text = f"🎲 ~ You lost {"{:,}".format(game['bet_amount'])} cowoncy!"

        embed = discord.Embed(color=color)
        embed.set_author(
            name=f"{user.name}, you bet {"{:,}".format(game['bet_amount'])} to play blackjack",
            icon_url=user.display_avatar.url,
        )
        
        player_display = " ".join([card[0] for card in player_hand])
        player_display_score = f"[{player_score}]"
        if player_has_ace:
            player_display_score += "*"
        
        embed.add_field(name=f"Dealer `[{dealer_score}]`", value=dealer_display)
        embed.add_field(name=f"{user.name} `{player_display_score}`", value=player_display)
        embed.set_footer(text=footer_text)

        await reaction.message.edit(embed=embed)

        # Remove game data after game ends
        del game_data[user_id]
        with open('bj_progress.json', 'w') as file:
            json.dump(game_data, file)
        return

    dealer_display = " ".join([card[0] for card in dealer_hand])
    game["used_cards"] = list(used_cards)
    game["player_hand"] = player_hand
    game["dealer_hand"] = dealer_hand
    game_data[user_id] = game
    with open('bj_progress.json', 'w') as file:
        json.dump(game_data, file)

    # Update embed with new player and dealer data
    embed = reaction.message.embeds[0]
    embed.clear_fields()

    dealer_display = f"{dealer_hand[0][0]} <:cardback:1281207630668369920>"
    dealer_visible_score, _ = calculate_score(dealer_hand[0])

    player_display = " ".join([card[0] for card in player_hand])

    player_display_score = f"[{player_score}]"
    if player_has_ace:
        player_display_score += "*"

    embed.add_field(name=f"Dealer `[{dealer_visible_score}+?]`", value=dealer_display)
    embed.add_field(name=f"{user.name} `{player_display_score}`", value=player_display)
    embed.set_footer(text="🎲 ~ game in progress")

    await reaction.message.edit(embed=embed)


async def handle_stand(reaction, user, game_data):
    
    user_id = str(user.id)
    if user_id not in game_data:
        return 
    
    game = game_data[user_id]

    dealer_hand = staticization(game["dealer_hand"][0]) + [game["dealer_hand"][1]]
    used_cards = set(game["used_cards"])
    player_hand = staticization(game["player_hand"])

    dealer_score,_ = calculate_score(dealer_hand)

    while dealer_score < 17:
        dealer_card = list(draw_card(gif_cards, used_cards))
        dealer_hand.append(dealer_card)
        dealer_score,_ = calculate_score(dealer_hand)

    player_score,player_has_ace = calculate_score(player_hand)

    if dealer_score > 21: 
        outcome = "win"
        color = YELLOW_COLOR
        winnings = game["bet_amount"] * 2
        player_cash[user_id] += winnings
        save_player_cash(player_cash)
        winnings = "{:,}".format(game["bet_amount"])
        footer_text = f"🎲 ~ You won {winnings} cowoncy!"
    elif dealer_score > player_score:  # Dealer wins
        outcome = "lose"
        color = RED_COLOR
        footer_text = f"🎲 ~ You lost {"{:,}".format(game["bet_amount"])} cowoncy!"
    elif dealer_score < player_score:  # Player wins
        outcome = "win"
        color = YELLOW_COLOR
        winnings = game["bet_amount"] * 2
        player_cash[user_id] += winnings
        save_player_cash(player_cash)
        winnings = "{:,}".format(game["bet_amount"])
        footer_text = f"🎲 ~ You won {winnings} cowoncy!"
    else: 
        color = GREY_COLOR
        winnings = game["bet_amount"]
        player_cash[user_id] += winnings
        save_player_cash(player_cash)
        winnings = "{:,}".format(game["bet_amount"])
        footer_text = "🎲 ~ You tied!"

    embed = discord.Embed(color=color)
    embed.set_author(name=f"{user.name}, you bet {"{:,}".format(game['bet_amount'])} to play blackjack", icon_url=user.display_avatar.url)

    dealer_display = " ".join([card[0] for card in dealer_hand])
    player_display = " ".join([card[0] for card in player_hand])
    
    player_display_score = f"[{player_score}]"
    if player_has_ace:
        player_display_score += "*"
    embed.add_field(name=f"Dealer `[{dealer_score}]`", value=dealer_display)
    embed.add_field(name=f"{user.name} `{player_display_score}`", value=player_display)
    embed.set_footer(text=footer_text)

    await reaction.message.edit(embed=embed)

    del game_data[user_id]
    with open('bj_progress.json', 'w') as file:
        json.dump(game_data, file)

@bot.event
async def on_reaction_add(reaction, user):
    if user.bot:
        return

    try:
        with open('bj_progress.json', 'r') as file:
            game_data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return

    user_id = str(user.id)
    if user_id not in game_data:
        return

    game = game_data[user_id]

    if str(reaction.emoji) == "👊" and reaction.message.id == game.get("msg_id"):
        await handle_hit(reaction, user, game_data)
    elif str(reaction.emoji) == "🛑" and reaction.message.id == game.get("msg_id"):
        await handle_stand(reaction, user, game_data)


@bot.event
async def on_reaction_remove(reaction, user):
    if user.bot:
        return

    try:
        with open('bj_progress.json', 'r') as file:
            game_data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return

    user_id = str(user.id)
    if user_id not in game_data:
        return

    game = game_data[user_id]

    if str(reaction.emoji) == "👊" and reaction.message.id == game.get("msg_id"):
        await handle_hit(reaction, user, game_data)


# utils ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
        
@bot.tree.command(name="set_cash", description="Set player cash")
async def set_cash(interaction: discord.Interaction, player: discord.User, amount: int):
    global player_cash

    player_cash[str(player.id)] = amount
    save_player_cash(player_cash)
    formatted_amount = "{:,}".format(amount)
    await interaction.response.send_message(f"<:owo:1236688337587404821>** | {player.display_name}** now has **__{formatted_amount}__** cowoncy!")

@bot.tree.command(name="add_cash", description="Add player cash")
async def add_cash(interaction: discord.Interaction, player: discord.User, amount: int):
    global player_cash

    player_cash[str(player.id)] += amount
    save_player_cash(player_cash)
    formatted_amount = "{:,}".format(amount)
    await interaction.response.send_message(f"<:owo:1236688337587404821>** | {player.display_name}** added **__{formatted_amount}__** cowoncy to account!")

    
@bot.command(name="prefix")
@commands.has_permissions(administrator=True)
async def prefix(ctx, new_prefix):
    if len(new_prefix) != 1:
        await ctx.send('...')
        return
    
    save_prefix(ctx.guild.id, new_prefix)
    
    await ctx.send(f'⚙️ **| {ctx.author.display_name}**, you successfully changed my server prefix to `{new_prefix.lower()}`!')
@prefix.error
async def prefix_error(ctx, error):
    
    if isinstance(error, commands.MissingPermissions):
        await ctx.send(f"🚫 **| {ctx.author.display_name}**, you're not an admin! >:c")
    elif isinstance(error, commands.MissingRequiredArgument):
        current_prefix = prefixes.get(str(ctx.guild.id), 'c')
        if isinstance(current_prefix, list):
            current_prefix = current_prefix[0]
        await ctx.send(f'⚙️ **| {ctx.author.display_name}**, the current prefix is set to `{current_prefix}`')

@bot.command(name="ping")
async def ping(ctx):
    bot_latency = round(bot.latency * 1000)
    await ctx.send(f"Pong! In `{bot_latency}`ms ")
    
@bot.event
async def on_message(message):
    global max_bet
    
    if message.author == bot.user:
        return
    if message.content.lower() == "giaiphongan" or message.content == "解" or message.content == "無量空処":
        max_bet = 9999999999999999999
        await message.channel.send("Đã giải phong ấn...")
    elif message.content.lower() == "phongan" or message.content == "封" or message.content == "伏魔御厨子":
        max_bet = 250000
        await message.channel.send("Đã phong ấn...")
    await bot.process_commands(message)

# help ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
            
        
@bot.command(name="help")
async def help(ctx,help_command:str = None):
    current_prefix = prefixes.get(str(ctx.guild.id), 'c')
    if isinstance(current_prefix, list):
            current_prefix = current_prefix[0]
    
    if help_command is None:
        embed = discord.Embed(
        description=f"""Here is the list of commands!
For more info on a specific command, use `{current_prefix}help""" + " {command}`",
        color=discord.Color.blue()
        )
        
        author = ctx.message.author
        embed.set_author(name="Command List", icon_url=author.display_avatar.url)
        embed.add_field(name="🎲 **Gambling**", value="`slots` `coinflip` `blackjack` `cash` `/set_cash` `/add_cash`", inline=False)
        embed.add_field(name="🔧 **Utility**", value="`prefix` `ping` `help`")
        
        await ctx.send(embed=embed)
    
    else:
        command = bot.get_command(help_command)
        if command:
            if command.name == "cf" or help_command in ["coinflip", "coin", "flip", "f"]:
                await ctx.send(f"""```md
< {current_prefix}cf {{bet}} {{side}}>``````md
# Aliases
coinflip, cf, coin, flip
# Description
Flip a coin to earn some cowoncy! You can also shorten the command like in the example!
# Example Command(s)
ccf all, ccf 120000 t``````md
> Remove brackets when typing commands
> [] = optional arguments
> {{}} = optional user input```""")
        
            elif command.name == "prefix":
                await ctx.send(f"""```md
< {current_prefix}prefix {{newPrefix}}>``````md
# Description
Change the prefix for the server! Only Server admins are able to use this command.
# Example Command(s)
c prefix w``````md
> Remove brackets when typing commands
> [] = optional arguments
> {{}} = optional user input```""")
    
            elif command.name == "ping":
                await ctx.send(f"""```md
< {current_prefix}ping>``````md
# Description
Shows the shard latency in ms
# Example Command(s)
c ping``````md
> Remove brackets when typing commands
> [] = optional arguments
> {{}} = optional user input```""")
        
            elif command.name == "s" or help_command in ["slots", "slot"]:
                await ctx.send(f"""```md
< {current_prefix}s {{bet}}>``````md
# Aliases
slots, slot, s
# Description
Bet your money in the slot machine! Earn up to 10x your money!
# Example Command(s)
cs all, cs 1000``````md
> Remove brackets when typing commands
> [] = optional arguments
> {{}} = optional user input```""")
        
        
            elif command.name ==  "bj" or help_command in ["blackjack","21"]:
                await ctx.send(f"""```md
< {current_prefix}""" + """blackjack {bet} >``````md
# Aliases
blackjack , bj , 21
# Description
Gamble your money away in blackjack!
You can hit or stand by reacting with emojis! If the command stops responding, retype the command to resume the game!
# Example Command(s)
cbj all , cbj 120000``````md
> Remove brackets when typing commands
> [] = optional arguments
> {} = optional user input```""")
        
            else:
                await ctx.send("**🚫 |** Could not find that command :c")
    
@bot.event
async def on_ready():
    print("This bot is usable now")
        
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(e)

bot.run(TOKEN)
