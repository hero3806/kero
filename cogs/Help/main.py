import datetime

import discord
from discord.ext import commands

from structs import enum


class Help(commands.HelpCommand):
    
    
    def footer(self) -> str:
        return f"To check a specific command's help, use `{self.context.clean_prefix}{self.context.invoked_with} [command]`"

    def get_command_signature(self, command):
        return f"``` {self.context.clean_prefix}{command.qualified_name} {command.signature}```"
    
    def get_command_clean(self, command):
        return f"{self.context.clean_prefix}{command.qualified_name} {command.signature}"
        

    def get_embed(self, title: str = None, description : str = None):
        embed = discord.Embed(
            title=title,
            description=description,
            color= enum.color
        )
        
        embed.set_author(
            name="Kero",
            icon_url="https://i.ibb.co/nNNGdqd2/Untitled-64.png"
        )
        embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
        
        return embed
        

    async def send_bot_help(self, mapping: dict):
        embed = self.get_embed(
            description="This is a list of all the commands that Kero currently provides! :D\n More commands are always on the way!"
        )
        embed.set_footer(text=self.footer())
            
        for cog, command in mapping.items():
            if not cog:
                continue
            filtered = await self.filter_commands(command, sort=True)
            if filtered:
                value = "\t".join(f"`{i.name}`" for i in command)
                embed.add_field(name=cog.qualified_name, value=value)
                
        await self.get_destination().send(embed=embed)
                
    
        
    async def send_command_help(self, command : commands.Command):
        embed = self.get_embed(
            title=self.get_command_clean(command)
        )
        embed.add_field(
            value=command.help + "\n" + self.get_command_signature(command)
        )

        await self.get_destination().send(embed=embed)
        
    
    
async def setup(bot: commands.Bot):
    bot.help_command = Help()
