from .role import Role
from asyncio import Event, gather
from .amor import Amor
from discord import Embed
from discord.ext.commands import CommandError


class Seer(Role):
    
    @classmethod
    def get_team(cls): return 'Dorfbewohner'

    @classmethod
    def get_name(cls): return 'Seher'

    @classmethod
    def get_channel_name(cls): return 'seher'

    @classmethod
    def get_max_members(cls): return 1

    def info(self):
        self.game.info.log(f'Der Seher sieht {self.current.mention}.')

    @classmethod
    def get_command_help_embed(cls):
        return {
            'title': 'Du bist der Seher!',
            'description': 'Du kannst jede Nacht das Team eines Mitspielers deiner Wahl sehen!\n'
                           '\n'
                           'Befehle:',
            'thumbnail': {
                'url': 'https://media.istockphoto.com/vectors/werewolf-vector-id502868484'
            },
            'color': 0x42f5d7,
            'footer': {
                'text': 'Pass auf, dass die Werwölfe nicht heraus finden, wer du bist, du könntest sonst sehr schnell tot sein...'
            },
            'fields': [
                {
                    'name': 'Sehen:',
                    'value': '$see name',
                    'inline': 'true'
                }
            ]
        }

    def __init__(self, game, members):
        Role.__init__(self, game, members)
        self.seer_event = Event()
        self.seer_event.set()

    async def task_(self):
        if self.game.round == 1:
            await self.channel.send(embed=Embed(description='Warten auf Amor...'))
            await self.wait_for(Amor)
            await self.channel.send(embed=Embed(description='Amor hat sich entschieden!'))
        self.seer_event.clear()
        await gather(
            self.game.channel.send(embed=Embed(description='Der Seher erwacht...')),
            self.channel.send(embed=Embed(description='Entscheide dich, welche Person du heute Nacht sehen möchtest!'))
        )
        await self.seer_event.wait()
        await gather(
            self.channel.send(embed=Embed(description=f'{self.current.mention} ist im Team {self.game.role_of_member[self.current].get_team()}')),
            self.game.channel.send(embed=Embed(description='Der Seher schläft wieder ein...'))
        )

    async def see(self, player):
        if self.seer_event.is_set(): #TODO: wenn auf Amor gewartet wird andere Nachricht
            raise CommandError('Du hast in dieser Nacht bereits eine Person gesehen!')
        if player in self.members:
            raise CommandError('Ich nehme mal an, du weißt, wer du selbst bist ;)')
        elif player in self.game.alive:
            self.current = player
            self.seer_event.set()
