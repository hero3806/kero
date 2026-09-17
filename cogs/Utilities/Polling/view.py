import discord

from structs.emojis import Emojis
from structs.messages import Messages

from .poll import Poll

class Modal(discord.ui.Modal, title="Choose an option to vote!"):
    def __init__(self):
        super().__init__()

class PollView(discord.ui.View):
    def __init__(self, poll: Poll):
        self.poll = poll

        super().__init__(timeout=poll.expiry)
        
        options = [
            discord.SelectOption(
                label=option,
                value=option,
                emoji=Emojis.STAR
            )
            for option in poll.options
        ]
        
        select = discord.ui.Select(
            placeholder="Choose an option...",
            options=options
        )

        select.callback = self.select_callback
        self.add_item(select)
        
    def make_embed(self):
        title = self.poll.question
        description = ""
        
        winners = self.poll.get_winners()
        total = self.poll.get_total_amount_of_votes()
        
        for option in self.poll.options:
            votes = self.poll.get_amount_of_votes(option)
            percentage = (votes / total) * 100 if total > 0 else 0
            
            emoji = Emojis.STAR if option in winners else ""
            
            description += f"{emoji} {option}: **{percentage:.1f}%**\n\n"
        
        return Messages.embed_factory(title, description)
        
    async def select_callback(self, inter: discord.Interaction):
        select = inter.data
        
        option = select["values"][0]
        
        success = self.poll.increment_vote(inter.user, option)
        if not success:
            return await inter.response.send_message("You have already voted for this option!", ephemeral=True)
            
        await inter.response.send_message(f"{Emojis.TICK} You've voted for `**{option}**`!", ephemeral=True)
        
        embed = self.make_embed()
        await inter.followup.edit_message(inter.message.id, embed=embed)