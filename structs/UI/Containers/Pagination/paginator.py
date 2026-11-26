import math
from typing import Generic, TypeVar

T = TypeVar("T")


class Paginator(Generic[T]):
    def __init__(
        self,
        data: list[T],
        page_size: int = 4,
    ):
        self.data = data
        self.page_size = page_size
        self.page = 0

    @property
    def total_pages(self) -> int:
        return max(1, math.ceil(len(self.data) / self.page_size))

    @property
    def current_page(self) -> list[T]:
        start = self.page * self.page_size
        end = start + self.page_size

        return self.data[start:end]

    def go_to(self, page: int):
        self.page = max(0, min(page, self.total_pages - 1))

    def next(self):
        self.go_to(self.page + 1)

    def previous(self):
        self.go_to(self.page - 1)

    def first(self):
        self.go_to(0)

    def last(self):
        self.go_to(self.total_pages - 1)