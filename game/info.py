from pprint import pformat
from collections import deque
from discord import utils

class Info:

    def __init__(self, game):
        self.channel = utils.get(game.category.text_channels, name='info')
        self.buffer = deque()
    
    def log(self, s):
        self.buffer.append(s)

    async def push(self):
        await self.channel.send('\n'.join(self.buffer))
        self.buffer = deque()