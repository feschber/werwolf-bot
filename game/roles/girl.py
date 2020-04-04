from .role import Role
import asyncio

class Girl(Role):
    
    @classmethod
    def get_team(cls): return 'Dorfbewohner'

    @classmethod
    def get_name(cls): return 'Mädchen'

    @classmethod
    def get_channel_name(cls): return 'mädchen'

    @classmethod
    def get_max_members(cls): return 1

    @classmethod
    async def task_(cls): pass

    @classmethod
    def get_command_help_embed(cls):
        return {
            'title': 'Du bist das Mädchen',
            'description': 'Als Mädchen kannst du mit lesen, was im Werwolf channel geschrieben wird!\n'
                           'Allerdings siehst du nicht, von wem die Nachrichten stammen!',
            'thumbnail': {
                'url': 'https://media.istockphoto.com/vectors/werewolf-vector-id502868484'
            },
            'color': 0xff0000,
            'footer': {
                'text': 'Vielleicht kannst du die Werwölfe dazu bringen, sich zu verraten...'
            }
        }