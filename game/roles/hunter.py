from .role import Role
import asyncio
from discord import Embed

class Hunter(Role):
    
    @classmethod
    def get_team(cls): return 'Dorfbewohner'

    @classmethod
    def get_name(cls): return 'Jäger'

    @classmethod
    def get_channel_name(cls): return 'jäger'

    @classmethod
    def get_max_members(cls): return 1
    
    def __init__(self, game, member):
        Role.__init__(self, game, member)
        self.kill_event = asyncio.Event()
        self.kill_event.set()

    async def on_kill(self, member):
        await self.game.channel.send(embed=Embed(description='Der Jäger entscheidet sich für sein Opfer...'))
        await self.channel.send(embed=Embed(description='Du wurdest so eben getötet! Entscheide dich, wenn du mit in den Tod reisen möchtest!'))
        self.kill_event.clear()
        await self.kill_event.wait()
        await self.game.kill(self.killed)
        await self.game.channel.send(embed=Embed(description=f'Der Jäger erschießt {self.killed.mention}'))

    async def kill(self, ctx, player):
        if player == ctx.message.author:
            await ctx.send(embed=Embed(title='Du kannst dich nicht nochmal selbst töten! Du bist schon tot!'))
        else:
            self.killed = player
            self.kill_event.set()

    async def task_(self): pass
    
    @classmethod
    def get_command_help_embed(cls):
        return {
            'title': 'Du bist der Jäger!',
            'description': 'Wenn du stirbst kannst du jemand anders mit in den Tod reisen!\n'
                           '\n'
                           'Befehle:',
            'thumbnail': {
                'url': 'https://media.istockphoto.com/vectors/werewolf-vector-id502868484'
            },
            'color': 0x000000,
            'footer': {
                'text': 'Viel Spaß!'
            },
            'fields': [
                {
                    'name': 'Töten:',
                    'value': '$kill name',
                    'inline': 'true'
                }
            ]
        }