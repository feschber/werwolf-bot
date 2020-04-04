from .role import Role
from asyncio import Event
from .werewolf import Werewolf
from asyncio import gather
from .amor import Amor
from discord import Embed, Colour

class Witch(Role):
    
    def info(self):
        if self.healed:
            self.game.info.log(f'Die Hexe heilt {self.healed.mention}.')
        elif self.game.night.victims.get(Witch):
            self.game.info.log(f'Die Hexe bringt {self.poisoned.mention} um.')
        else:
            self.game.info.log(f'Die Hexe tut nichts.')
        
    @classmethod
    def get_team(cls): return 'Dorfbewohner'

    @classmethod
    def get_name(cls): return 'Hexe'

    @classmethod
    def get_channel_name(cls): return 'hexe'

    @classmethod
    def get_max_members(cls): return 1

    @classmethod
    def get_command_help_embed(cls): 
        return {
            'title': 'Du bist die Hexe!',
            'description': 'Du besitzt einen Heil-, sowie einen Gifttrank, welche du im Laufe des Spieles genau einmal einsetzten kannst!\n'
            'Ich verrate dir jede Nacht, wen die Werwölfe getötet haben, dann kannst du dich entscheiden, ob du die Person heilen willst.\n'
            'Danach frage ich dich (solange du noch den Gifttrank besitzt), ob du jemanden töten willst!\n'
            '\n'
            '\n'
            'Befehle:',
            'color': 0x7770e0,
            'footer': {
                'text': 'Entscheide dich gut, wann du deine Tränke einsetzen willst...'
            },
            'fields': [
                {
                    'name': 'Heilen',
                    'value': '$heal',
                    'inline': 'true'
                },
                {
                    'name': 'Vergiften:',
                    'value': '$poison',
                    'inline': 'true'
                },
                {
                    'name': 'Nichts tun',
                    'value': '$no',
                    'inline': 'true'
                }
            ]
        }

    def __init__(self, game, member):
        Role.__init__(self, game, member)
        self.heal_potion = True
        self.poison_potion = True
        self.heal_event = Event()
        self.poison_event = Event()
    
    async def on_night_begin(self):
        await Role.on_night_begin(self)
        self.poison_event.clear()
        self.heal_event.clear()

    async def task_(self):
        self.healed = None
        self.poisoned = None
        if self.game.round == 1:
            await self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description='Warten auf Amor...'))
            await self.wait_for(Amor)
            await self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description='Amor hat sich entschieden!'))
        if self.poison_potion or self.heal_potion:
            await self.channel.send(embed=Embed(colour=Colour(value=0x683820), description='Die Werwölfe entscheiden sich für ihr nächstes Opfer...'))
            await self.wait_for(Werewolf)
            await self.game.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description='Die Hexe erwacht...'))

        await self.heal_task()
        await self.poison_taks()

        #TODO wenn hexe letzten Trank verbraucht trotzdem ausgeben
        if self.poison_potion or self.heal_potion:
            await self.game.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description='Die Hexe schläft wieder ein...'))

    async def heal_task(self):
        if self.heal_potion:
            victim = self.game.night.victims[Werewolf]
            self.heal_event.clear()
            await gather(
                self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description=f'Die Werwölfe haben ihr Opfer gewählt: {victim.mention}!\n'
                        'Schreibe $heal um das Opfer zu heilen oder $no um nichts zu tun')),
                self.heal_event.wait()
            )
            if not self.heal_potion:
                await self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description=f'{self.healed.mention} wurde geheilt!'))
            else:
                await self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description=f'Du hast {victim.mention} nicht geheilt!'))
        else:
            await self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description='Du hast deinen Heiltrank schon verbraucht!'))

    async def poison_taks(self):
        if self.poison_potion:
            self.poison_event.clear()
            await gather(
                self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description='Möchtest du jemanden töten?\nSchreibe $poison @name oder $no für nein')),
                self.poison_event.wait()
            )
            if not self.poison_potion:
                await self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description=f'{self.poisoned.mention} wurde vergiftet!'))
            else:
                await self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description=f'Du hast niemanden vergiftet!'))
        else:
            await self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description='Du hast deinen Gifttrank schon verbraucht!'))



    
    async def heal(self):
        if self.heal_event.is_set():
            return
        if self.heal_potion:
            self.healed = self.game.night.victims[Werewolf]
            del self.game.night.victims[Werewolf]
            self.heal_potion = False      
        else:
            await self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description=f'Du hast deinen Heiltrank bereits verbraucht!'))
        self.heal_event.set()
    
    async def poison(self, player):
        if self.poison_event.is_set():
            return
        elif player not in self.game.alive:
            await self.channel.send(embed=Embed(colour=Colour(value=0x7770e0), description=f'{player.mention} ist bereits tot!'))
        else:
            self.poisoned = player
            self.game.night.victims[Witch] = player
            self.poison_potion = False
            self.poison_event.set()

    async def no(self):
        self.poison_event.set()
        self.heal_event.set()
