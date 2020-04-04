from .role import Role

class Villager(Role):
    
    @classmethod
    def get_team(cls): return 'Dorfbewohner'

    @classmethod
    def get_name(cls): return 'Dorfbewohner'
    
    @classmethod
    def get_channel_name(cls): return 'dorfbewohner'

    @classmethod
    def get_command_help_embed(cls):
        return {
            'title': 'Du bist Dorfbewohner!',
            'description': 'Als Dorfbewohner hast du in der Nacht nichts zu tun.',
            'color': 0x4cc000,
            'footer': {
                'text': 'Was? Nein das ist die spannendste Rolle im ganzen Spiel!! /s'
            },
        }

    async def task_(self):
        pass
    
    @classmethod
    def get_max_members(cls):
        return None