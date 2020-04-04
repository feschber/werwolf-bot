from .role import Role
from asyncio import Event
from .werewolf import Werewolf
from .witch import Witch
from .amor import Amor
from asyncio import gather
from discord import Embed, Colour

class Whore(Role):
    
    def __init__(self, game, member):
        Role.__init__(self, game, member)
        self.whore_event = Event()
        self.last_player = None

    def info(self):
        self.game.info.log(f'Die Hure schläft bei {self.last_player}')

    @classmethod
    def get_team(cls): return 'Dorfbewohner'

    @classmethod
    def get_name(cls): return 'Hure'

    @classmethod
    def get_channel_name(cls): return 'hure'

    @classmethod
    def get_max_members(cls): return 1

    @classmethod
    def get_command_help_embed(cls): 
        return {
            'title': 'Du bist die Hure!',
            'description': 'Du kannst dir jede Nacht aussuchen, bei wem du diese verbringen willst!\n'
                           'Wirst du in der Nacht attackiert (egal, ob es die Werwölfe die Hexe, oder sonst wer ist), bleibst du am Leben!\n'
                           'Wird allerdings die Person getötet, bei der du die Nacht verbringst, dann bist du ebenfalls dran!\n'
                           '\n'
                           '\n'
                           'Befehle:',
            'color': 0xff00b2,
            'footer': {
                'text': 'Entscheide dich gut, bei wem du übernachtest, dein Leben hängt davon ab...'
            },
            'fields': [
                {
                    'name': 'Schlafplatz wählen:',
                    'value': '$sleep @name',
                    'inline': 'true'
                }
            ]
        }

    async def on_night_begin(self):
        await Role.on_night_begin(self)
        

    async def task_(self):
        if self.game.round == 1:
            await self.channel.send(embed=Embed(colour=Colour(value=0xff00b2), description='Warten auf Amor...'))
            await self.wait_for(Amor)
            await self.channel.send(embed=Embed(colour=Colour(value=0xff00b2), description='Amor hat sich entschieden!'))
        self.whore_event.clear()
        await gather(
            self.game.channel.send(embed=Embed(colour=Colour(value=0xff00b2), description='Die Hure erwacht...')),
            self.channel.send(embed=Embed(colour=Colour(value=0xff00b2), description='Entscheide dich, wo du schlafen willst!'))
        )
        await self.whore_event.wait()
        await gather(
            self.channel.send(embed=Embed(colour=Colour(value=0xff00b2), description=f'Du schläfst diese Nacht bei {self.last_player.mention}')),
            self.game.channel.send(embed=Embed(colour=Colour(value=0xff00b2), description='Die Hure hat sich entschieden, bei wem sie in der Nacht schläft und begibt sich dort hin...'))
        )
        await self.game.channel.send(embed=Embed(colour=Colour(value=0xff00b2), description='Die Hure schläft wieder ein...'))

    async def on_night_end(self):
        self.check_kill_conditions(Werewolf)
        self.check_kill_conditions(Witch)

    def check_kill_conditions(self, cls):
        if cls not in self.game.night.victims: return
        if self.game.night.victims[cls] == self.last_player: #if the player where the whore slept @ dies, the whore dies as well
            self.game.night.victims[Whore] = next(iter(self.members))
        if self.game.night.victims[cls] in self.members: #if the whore dies, it will not die - this also works, if the whore sleeps @ herself, because victim[Whore] gets set
            del self.game.night.victims[cls]

    async def sleep(self, player):
        if self.whore_event.is_set():
            return
        elif player == self.last_player:
            await self.channel.send(embed=Embed(colour=Colour(value=0xff00b2), description=f'Du hast schon letzte Nacht bei {player.mention} geschlafen!\n'
                'Du bist eine Hure also benehm dich auch so! (no offense :^) )'))
        elif player not in self.game.alive:
            await self.channel.send(embed=Embed(colour=Colour(value=0xff00b2), description=f'{player.mention} lebt nicht mehr!'))
        else:
            self.last_player = player
            self.whore_event.set()