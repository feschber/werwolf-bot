from discord.ext.commands import Bot
from .cogs import utility_commands
from .cogs import werewolf_commands
from .config.server_config import server_config


def run():
    client = Bot(command_prefix='$')

    client.load_extension('game.cogs.utility_commands')
    client.load_extension('game.cogs.werewolf_commands')

    client.run(server_config['bot_token'])

