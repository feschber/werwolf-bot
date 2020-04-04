from asyncio import Event
from asyncio import create_task
from asyncio import gather
from asyncio import Lock

import random

from .day import Day
from .night import Night

from .info import Info

from discord import utils, PermissionOverwrite, Embed
from discord.ext.commands import CommandError

from pprint import pformat

from .roles import distribute_roles


class Game():

    def __init__(self, category, members, roles, role_alive, role_dead):
        self.category = category
        self.channel = utils.get(self.category.text_channels, name='dorf')
        if not self.channel:
            raise CommandError('Channel "Dorf" nicht vorhanden!')

        self.role_alive = role_alive
        self.role_dead = role_dead

        self.alive = set(members)

        self.role_of_member = distribute_roles(self, members, roles)
        self.role_of_type = {type(role): role for role in set(
            self.role_of_member.values())}

        self.couple = {}

        self.day = Day(self)
        self.night = Night(self)

        self.info = Info(self)

        self.round = 1

    async def play(self, ctx):

        async with ctx.channel.typing():
            await gather(
                *[member.remove_roles(self.role_dead)
                  for member in self.alive],
                *[member.add_roles(self.role_alive) for member in self.alive],
                *[self.set_channel_for_member(self.role_of_member[member].channel, member)
                  for member in self.alive],
                *[channel.purge() for channel in self.category.text_channels]
            )
            await ctx.send(f'Starte neues Spiel mit { [member.mention for member in self.alive] }')
            embed = Embed(title='Neues Spiel:')
            embed.add_field(
                name='Mitspieler', value=f'{ [member.mention for member in self.alive] }', inline=False)
            embed.add_field(
                name='Rollen', value=f'{[role.get_name() for role in self.role_of_member.values()]}', inline=False)
            await self.channel.send(embed=embed)
            self.info.log('Das Spiel beginnt:')
            self.info.log('es spielen mit:\n')
            self.info.log(pformat(
                [f'{member.mention} ( {role.get_name()} )' for member, role in self.role_of_member.items()], indent=4))
            await self.info.push()
        while True:
            if await self.night.tasks():
                break
            if await self.day.tasks():
                break
            self.info.log('Es leben noch:')
            self.info.log(pformat(
                [f'{member.mention} ( {role.get_name()} )' for member, role in self.role_of_member.items()], indent=4))
            await self.info.push()
            self.round += 1

    async def check_winconditions(self):
        if len(self.alive) == 0:
            await self.channel.send('Somit ist das Spiel vorbei!\nNiemand hat gewonnen!')
            return True
        elif self.alive == set(self.couple):
            await self.channel.send('Somit ist das Spiel vorbei!\nDas Liebespaar hat gewonnen!')
            return True
        elif len({self.role_of_member[member].get_team() for member in self.alive}) == 1:
            await self.channel.send(f'Somit ist das Spiel vorbei!\nDie {self.role_of_member[next(iter(self.alive))].get_team()} haben gewonnen!')
            return True
        return False

    async def set_channel_for_member(self, channel, member):
        await gather(
            *[_channel.set_permissions(member, overwrite=None)
              for _channel in self.category.text_channels],
            channel.set_permissions(
                member, read_messages=True, send_messages=True),
            self.channel.set_permissions(member, send_messages=True)
        )

    async def kill(self, player):
        self.alive.remove(player)
        if player in self.couple:
            for p in self.couple:
                if p in self.alive:
                    await self.channel.send(embed=Embed(description=f'Ohne {player.mention} hat für {p.mention} das Leben keinen Sinn mehr! {p.mention} begeht Selbstmord :('))
                    self.couple = ()
                    await self.kill(p)
        await self.role_of_member[player].on_kill(player)
        await gather(
            player.add_roles(self.role_dead),
            player.remove_roles(self.role_alive),
            *[channel.set_permissions(player, read_messages=True, send_messages=False) for channel in self.category.channels]
        )

    async def print_living(self, ctx):
        await ctx.send(f'Es leben noch {[member.mention for member in self.alive]}')
