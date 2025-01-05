import discord
from discord.ext import commands

import discord.ext
import discord.ext.commands

class Help(commands.HelpCommand):
    try:
        color = 0x0dd2ff
        
        def footer(self):
            return f"{self.context.clean_prefix}{self.invoked_with} [commands] for more information"
        
        def get_command_signature(self, command):
            return f"``` {self.context.clean_prefix}{command.qualified_name} {command.signature}```"
        
        async def send_cog_help(self, cog:commands.Cog):
            embed = discord.Embed(
                title=f"**{cog.qualified_name}** Commands",
                color=self.color
            )
            if cog.description:
                embed.description = cog.description
                
            filtered = await self.filter_commands(cog.get_commands(),sort=True)
            for command in filtered:
                embed.add_field(name=command.qualified_name, value=command.short_doc or "No description")
                
            embed.set_footer(text=self.footer())
            await self.get_destination().send(embed=embed)
            
        async def send_command_help(self, command:commands.Command):
            embed = discord.Embed(
                title=command.qualified_name,
                color=self.color
            )
            if command.help:
                embed.description = command.help
            
            embed.add_field(name="Signatute", value=self.get_command_signature(command))
            embed.set_footer(text=self.footer())
            await self.get_destination().send(embed=embed)
            
        async def send_bot_help(self, mapping: dict):
            embed = discord.Embed(
                title="Kero Commands List",
                color=self.color
            )
            description=self.context.bot.description
            if description:
                embed.description = description
                
            for cog, commands in mapping.items():
                if not cog:
                    continue
                filtered = await self.filter_commands(commands, sort=True)
                if filtered:
                    value = "\t".join(f"`{i.name}`" for i in commands)
                    embed.add_field(name=cog.qualified_name, value=value)
                
            embed.set_footer(text=self.footer())
            await self.get_destination().send(embed=embed)
    except Exception as e:
        print(f"ERROR FOUND! {e}")
    
async def setup(bot:commands.Bot):
    bot.help_command = Help()