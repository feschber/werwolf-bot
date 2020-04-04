from asyncio import create_task, gather
from discord import utils, Embed

village_channel_id = 696105930336632963
class Night:
    def __init__(self, game):
        self.game = game
        self.channel = utils.get(game.category.text_channels, name='dorf')
    
    async def tasks(self):
        if await self.game.check_winconditions():
            return True

        self.victims = dict()
        
        await self.channel.send('Es wird dunkel im Düsterwald und das Dorf schläft ein...'),
        await self.channel.send(f'Die {self.game.round}te Nacht beginnt...')
        
        remaining_roles = { self.game.role_of_member[member] for member in self.game.alive }

        if self.game.round == 1:
            await gather(*[role.help() for role in remaining_roles])
        await gather(*[role.on_night_begin() for role in remaining_roles])
        await gather(*[role.task()           for role in remaining_roles])
        await gather(*[role.on_night_end()   for role in remaining_roles])

        [role.info()           for role in remaining_roles]
        await self.game.info.push()

        if len(self.victims) > 0:
            await self.channel.send(
                    f'Das Dorf erwacht ... ohne {[member.mention for member in self.victims.values()]}')
        else:
            await self.channel.send(f'Das Dorft erwacht, niemand ist gestorben!')
        await gather(*[self.channel.send(embed=Embed(
            description=f'{member.mention} war {self.game.role_of_member[member].get_name()}')) \
            for member in self.victims.values()])
        await gather(*[self.game.kill(v) for v in self.victims.values()])
        
