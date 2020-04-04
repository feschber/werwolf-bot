import itertools
import random
from asyncio import Event, Lock
from abc import ABC, abstractmethod
from discord import Embed
from discord import utils


def distribute_roles(game, members, roles):
    random.shuffle(members)
    members_for_role = { role : set() for role in roles[:len(members)] }
    for member, role in zip(members, roles):
        members_for_role[role].add(member)
    
    roles = [ role(game, members_for_role[role]) for role in members_for_role.keys() ]

    return { member : role for role in roles for member in role.members }


class Role(ABC):

    @classmethod
    @abstractmethod    
    def get_name(cls): return None

    @classmethod
    @abstractmethod
    def get_channel_name(cls): return None

    @classmethod
    @abstractmethod
    def get_team(cls): return None

    @classmethod
    @abstractmethod
    def get_max_members(cls): return None

    @classmethod
    @abstractmethod
    def get_command_help_embed(cls): return None

    def info(self):
        pass

    def __init__(self, game, members):
        if self.get_max_members() != None and len(members) > self.get_max_members():
                raise Exception(f'There can only be {self.get_max_members()} members with the role {self.get_name()}')
        self.game = game
        self.members = set(members)
        self.channel = utils.get(game.category.text_channels, name=self.get_channel_name())
        if not self.channel:
            raise Exception(f'Channel {self.get_channel_name()} not found')
        self.event = Event()
        self.lock = Lock()

    async def on_kill(self, member): pass

    async def on_night_begin(self):
        self.event.clear()
        await self.channel.send(f'Die {self.game.round}te Nacht Beginnt...')

    async def help(self):
        await self.channel.send(embed=Embed.from_dict(self.get_command_help_embed()))

    async def task(self):
        await self.task_()
        self.notify()

    @abstractmethod
    async def task_(self): pass

    async def on_night_end(self): pass

    async def wait(self):
        await self.event.wait()
    
    async def wait_for(self, role):
        role = self.game.role_of_type.get(role)
        if role:
            await role.wait()

    def notify(self):
        self.event.set()
    
