import discord
from .paginator import Paginator


class PaginationController(discord.ui.ActionRow):
    def __init__(self, paginator: Paginator):
        self.paginator = paginator
        self.container = None

        super().__init__()

        self.update_buttons()

    def update_buttons(self):
        self.first_page.disabled = self.paginator.page == 0
        self.previous_page.disabled = self.paginator.page == 0

        is_last = self.paginator.page >= self.paginator.total_pages - 1

        self.next_page.disabled = is_last
        self.last_page.disabled = is_last

    async def update(self, interaction: discord.Interaction):
        self.update_buttons()

        self.container.refresh()

        await interaction.response.edit_message(view=self.view)

    @discord.ui.button(label="<<", style=discord.ButtonStyle.blurple)
    async def first_page(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):
        self.paginator.first()
        await self.update(interaction)

    @discord.ui.button(label="<", style=discord.ButtonStyle.blurple)
    async def previous_page(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):
        self.paginator.previous()
        await self.update(interaction)

    @discord.ui.button(label=">", style=discord.ButtonStyle.blurple)
    async def next_page(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):
        self.paginator.next()
        await self.update(interaction)

    @discord.ui.button(label=">>", style=discord.ButtonStyle.blurple)
    async def last_page(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):
        self.paginator.last()
        await self.update(interaction)