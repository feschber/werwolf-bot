from ..roles.werewolf import Werewolf
from ..roles.villager import Villager
from ..roles.seer import Seer
from ..roles.witch import Witch
from ..roles.hunter import Hunter
from ..roles.amor import Amor
from ..roles.whore import Whore
from ..roles.girl import Girl
from ..game import Game
from ..day import Day

def is_alive(self, ctx):
    return ctx.author in self.game[ctx.guild].alive

def is_role(Role):
    def func(self, ctx):
        return ctx.author in self.game[ctx.guild].role_of_type[Role].members
    return func

def is_running(self, ctx):
    return not not self.game[ctx.guild]