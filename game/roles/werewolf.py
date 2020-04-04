from pprint import pprint
from .role import Role
from asyncio import Event
from asyncio import create_task
from asyncio import gather
from .amor import Amor
from discord import Embed, Colour

class Werewolf(Role):
    
    def info(self):
        self.game.info.log(f'Die Werwölfe bringen {self.victim.mention} um!')

    @classmethod
    def get_team(cls): return 'Werwölfe'

    @classmethod
    def get_name(cls): return 'Werwolf'

    @classmethod
    def get_channel_name(self): return 'werwölfe'
    
    def __init__(self, game, members):
        Role.__init__(self, game, members)
        self.vote_event = Event()
        self.vote_event.set()
        self.votes = dict()
        self.victim = None
    
    async def on_night_begin(self):
        await Role.on_night_begin(self)
        
    
    async def task_(self):
        if self.game.round == 1:
            await self.channel.send(embed=Embed(colour=Colour(0x683820), description=f'Die Werwölfe sind {[member.mention for member in self.members]}'))
            await self.channel.send(embed=Embed(colour=Colour(0x683820), description='Warten auf Amor...'))
            await self.wait_for(Amor)
            await self.channel.send(embed=Embed(colour=Colour(0x683820), description='Amor hat sich entschieden!'))
        self.votes = dict()
        self.vote_event.clear()
        await gather(
                self.game.channel.send(embed=Embed(colour=Colour(0x683820), description='Die Werwölfe erwachen und entscheiden sich für ihr nächstes Opfer...')),
                self.channel.send(embed=Embed(colour=Colour(0x683820), description='Votet für das nächste Opfer!\n'
                                  'Sobald alle Werwölfe für das gleiche Opfer gestimmt haben ist die Abstimmung beendet.'))
        )
        await self.vote_event.wait()
        await gather(
            self.channel.send(embed=Embed(colour=Colour(0x683820), description=f'Ihr habt euch entschieden! Das Opfer ist {self.game.night.victims[Werewolf].mention}')),
            self.game.channel.send(embed=Embed(colour=Colour(0x683820), description='Die Werwölfe haben sich für ihr Opfer entschieden und schlafen wieder ein...'))
        )
        
    async def vote(self, ctx, player):
        if ctx.author not in self.members:
            return
        elif self.vote_event.is_set():
            await self.channel.send(embed=Embed(colour=Colour(0x683820), description='Die Abstimmung ist vorbei!'))
        elif player not in self.game.alive:
            await self.channel.send(embed=Embed(colour=Colour(0x683820), description=f'{player.mention} ist bereits tot!'))
        else:
            self.votes[ctx.author] = player
            pprint(self.votes.keys)
            if (len(set(self.votes.values())) == 1) and (set(self.votes.keys()) == { m for m in self.members if m in self.game.alive } ):
                print('werwolf vote over')
                self.game.night.victims[Werewolf] = next(iter(self.votes.values()))
                self.victim = next(iter(self.votes.values()))
                self.vote_event.set()
    

    @classmethod
    def get_max_members(cls):
        return None

    @classmethod
    def get_command_help_embed(cls):
        return {
            'title': 'Du bist Werwolf',
            'description': 'Als Werwolf stimmst du jede Nacht zusammen mit den anderen Werwölfen darüber ab, wer als nächstes getötet wird!\n'
                           'Euer Ziel ist es, alle Dorfbewohner auszurotten!\n',
            'color': 0x683820,
            'footer': {
                'text': 'Passt auf, den ihr tötet, es könnte auch die Hure sein...'
            },
            'fields': [
                {
                    'name': 'Voten:',
                    'value': '$vote name',
                    'inline': 'true'
                }
            ]
        }