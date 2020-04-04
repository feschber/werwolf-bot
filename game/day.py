from asyncio import Event
import random
from discord import utils, Embed, Colour
from pprint import pformat


class Day():

    def __init__(self, game):
        self.game = game
        self.channel = utils.get(game.category.text_channels, name='dorf')

        self.accusations_event = Event()
        self.accusations_event.set()
        self.confirm_event = Event()
        self.confirm_event.set()
        self.votes_event = Event()
        self.votes_event.set()

        self.votes_msg = None

        self.captain = None

    async def tasks(self):
        if await self.game.check_winconditions(): return True
        await self.game.channel.send(f'Der {self.game.round}te Tag beginnt...\n')
        await self.captain_voting()
        await self.victim_voting()

    async def captain_voting(self):
        if self.captain not in self.game.alive:
            embed=Embed(title='Ein neuer Hauptmann muss gewählt werden!')
            embed.add_field(name='Stimme abgeben:', value='`$vote @name`', inline=True)
            await self.channel.send(embed=embed)

            self.votes = dict()
            self.vote_type = 'captain'

            self.votes_event.clear()
            await self.votes_event.wait()

            votes = {player: list(self.votes.values()).count(player) for player in set(self.votes.values())}
            max_v = max(votes.values())
            candidates = [ k for k,v in votes.items() if v == max_v ]
            self.captain = random.choice(candidates)

            await self.channel.send(f'Der neue Hauptmann ist {self.captain.mention}')

    async def victim_voting(self):
        await self.channel.send(embed=Embed.from_dict({
                                    'title': 'Und nun zur Anklage!',
                                    'description': 'Befehle:',
                                    'fields': [
                                        {
                                            'name': 'Anklagen',
                                            'value': '`$accuse @name`',
                                            'inline': 'true'
                                        },
                                        {
                                            'name': 'Anklage zurückziehen',
                                            'value': '`$withdraw @name`',
                                            'inline': 'true'
                                        },
                                    ]
                                })
        )
                                

        self.accused = set()
        self.can_accuse = True

        while True:
            self.confirm_event.clear()
            await self.confirm_event.wait()
            if len(self.accused) > 1:
                self.can_accuse = False
                break
            else:
                await self.channel.send('Es müssen mindestens 2 Personen angeklagt werden!')

        await self.channel.send(embed=Embed(colour=Colour.green(), title='Jetzt muss jeder noch lebende Spieler mit $vote @name seine Stimme abgeben!'))
        self.vote_type = 'victim'
        self.votes = dict()

        self.votes_event.clear()
        await self.votes_event.wait()

        votes = {player: list(self.votes.values()).count(player) for player in set(self.votes.values())}
        await self.channel.send(embed=Embed(colour=Colour.green(), description=f'Ergebnis: { {k.mention: v for k, v in votes.items()} }'))
        max_v = max(set(votes.values()))
        self.accused = {k for k, v in votes.items() if v == max_v}
        if len(self.accused) > 1:
            await self.channel.send(embed=Embed(colour=Colour.orange(), description=f'Es gibt eine Stichwahl mit {[m.mention for m in self.accused]}'))

            self.votes = dict()
            self.votes_event.clear()
            await self.votes_event.wait()

            votes = {player: list(self.votes.values()).count(player) for player in set(self.votes.values())}
            await self.channel.send(embed=Embed(colour=Colour.green(), description=f'Ergebnis: { {k.mention: v for k, v in votes.items()} }'))
            max_v = max(set(votes.values()))
            if len({k for k, v in votes.items() if v == max_v}) > 1:
                votes[self.votes[self.captain]] += 1
                await self.channel.send(f'Die Stimme des Hauptmanns entschied die Wahl!')
        victim = max(votes, key=votes.get)

        await self.channel.send(embed=Embed(title=f'{victim.name} wird hingerichtet!', 
                            description=f"{victim.mention}'s Rolle war {self.game.role_of_member[victim].get_name()}!"))
        await self.game.kill(victim)

    async def accuse(self, ctx, player):
        if ctx.channel == self.channel:
            if self.can_accuse:
                if player in self.game.alive:
                    if player in self.accused:
                        await self.channel.send(f'{player.mention} ist bereits angeklagt!')
                    elif len(self.accused) == 3:
                        await self.channel.send(f'Es können nicht mehr als 3 Leute aufgestellt werden!')
                    else:
                        self.accused.add(player)
                        await self.channel.send(embed=Embed(colour=Colour.red(), description=f'Aufgestellt sind: {[member.mention for member in self.accused]}'))
                else:
                    await self.channel.send(f'{player.mention} ist bereits tot!')

    async def withdraw(self, ctx, player):
        if ctx.channel == self.channel:
            if self.can_accuse:
                if player not in self.accused:
                    await self.channel.send(f'{player.mention} ist nicht angeklagt!')
                else:
                    self.accused.remove(player)
                await self.channel.send(embed=Embed(colour=Colour.red(), description=f'Angeklagt sind: {[member.mention for member in self.accused]}'))

    async def confirm(self, ctx):
        self.confirm_event.set()

    async def vote(self, ctx, voter, player):
        if not self.votes_event.is_set():
            if self.vote_type == 'captain':
                await self.captain_vote(ctx, voter, player)
            elif self.vote_type == 'victim':
                await self.victim_vote(ctx, voter, player)
        msg = await self.channel.send(embed=Embed(colour=Colour.green(), title='Stimmen:', description=f'{pformat({k.mention : v.mention for k,v in self.votes.items()}, indent=4)}'))
        self.votes_msg, msg = msg, self.votes_msg
        if msg != None:
            await msg.delete()

    async def captain_vote(self, ctx, voter, player):
        self.votes[voter] = player
        if self.votes.keys() == self.game.alive:
            self.votes_event.set()

    async def victim_vote(self, ctx, voter, player):
        if player not in self.accused:
            await self.channel.send(f'{player.mention} ist nicht angeklagt!')
        else:
            self.votes[voter] = player
            if set(self.votes.keys()) == self.game.alive:
                self.votes_event.set()

    async def print_captain(self, ctx):
        await ctx.send(f'Captain: {self.captain.mention}')
