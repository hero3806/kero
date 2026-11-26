import discord
from abc import ABC, abstractmethod

from .paginator import Paginator
from .controller import PaginationController


class PaginationContainer(discord.ui.Container, ABC):

    def __init__(self, data: list, page_size: int = 4):
        self.paginator = Paginator(data, page_size)

        self.controller = PaginationController(self.paginator)
        self.controller.container = self

        super().__init__()

        self.refresh()

    @abstractmethod
    def render_page(self) -> list[discord.ui.Item]:
        """Return the components to display for the current page."""
        ...

    def refresh(self):
        self.clear_items()

        for item in self.render_page():
            self.add_item(item)

        self.add_item(self.controller)
        self.add_item(discord.ui.TextDisplay(f"Page {self.paginator.page + 1}/{self.paginator.total_pages}"))