from asyncio import Event, create_task, gather

from .role import Role
from discord import utils, Embed, Color
from discord.ext.commands import CommandError

class Amor(Role):

    def info(self):
        if self.game.round == 1:
            self.game.info.log(f'Amor verliebt {self.game.couple[0]} und {self.game.couple[1]}')
    @classmethod
    def get_team(cls): return 'Dorfbewohner'

    @classmethod
    def get_name(cls): return 'Amor'

    @classmethod
    def get_channel_name(cls): return 'amor'

    @classmethod
    def get_max_members(cls):
        return 1

    def __init__(self, game, member):
        Role.__init__(self, game, member)
        self.amor_event = Event()
        self.amor_event.set()
        self.couple_channel = utils.get(game.category.text_channels, name='liebespaar')
        if not self.couple_channel:
            raise Exception('Channel liebespaar not found')
        self.color = Color.red()

    async def wait_for(self): pass
    
    async def task_(self):
        if self.game.round == 1:
            self.amor_event.clear()
            await gather(
                self.game.channel.send(embed=Embed(colour=self.color, description='Amor erwacht, er verschießt seine Liebespfeile...')),
                self.channel.send(embed=Embed(colour=self.color, description='Entscheide dich, wen du verlieben willst!')),
                self.amor_event.wait()
            )
            await gather(
                self.couple_channel.set_permissions(self.game.couple[0], read_messages=True, send_messages=False),
                self.couple_channel.set_permissions(self.game.couple[1], read_messages=True, send_messages=False)
            )
            await gather(
                self.game.channel.send(embed=Embed(colour=self.color, description='Die Liebenden werden dem channel "Liebespaar" hinzugefügt,\n'
                                       'Sie verlieben sich unsterblich ineinander und schreiben sie sich romantische Nachrichten...')),
                self.couple_channel.send(embed=Embed(colour=self.color, description=f'Ihr seid ja ein süßes Paar {[m.mention for m in self.game.couple]} <3\n'
                                          'Ihr könnt hier nicht miteinander schreiben, da ihr sonst einen unfairen Vorteil hättet.')),
                self.channel.send(embed=Embed(description=f'{self.game.couple[0].mention} und {self.game.couple[1].mention} sind nun unsterblich in einander verliebt!\n'))
                                   
            )

    async def love(self, p1, p2):
        if self.amor_event.is_set():
            return
        for p in [p1,p2]:
            if p not in self.game.alive:
                raise CommandError(f'{p.mention} ist nicht am Leben! Sende $alive um zu sehen, wer noch lebt.')
        if p1 == p2:
            raise CommandError(f'Es kann zwar sein, dass sich {p1.mention} selbst sehr lieb hat, ein Liebespaar muss allerdings aus zwei verschiedenen Personen bestehen!')
        self.game.couple = (p1, p2)
        self.amor_event.set()

    @classmethod
    def get_command_help_embed(cls):
        return {
            'title': 'Du bist Amor!',
            'description': 'Also Amor erwachst du in der ersten Nacht und kannst zwei Leute verlieben!\n'
                           'Diese bilden von da an ihr eigenes Team und müssen versuchen als einzige zu überleben!\n\n'
                           '\n'
                           'Deine Befehle:',
            'thumbnail': {
                'url': 'https://media.istockphoto.com/vectors/werewolf-vector-id502868484'
            },
            'color': 0xa64c4c,
            'footer': {
                'text': 'footer...'
            },
            'fields': [
                {
                    'name': 'Verlieben:',
                    'value': '$love name1 name2',
                    'inline': 'true'
                }
            ]
        }