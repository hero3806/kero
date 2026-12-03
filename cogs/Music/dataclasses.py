from dataclasses import dataclass


@dataclass
class Artist:
    name: str
    icon_url: str
    listeners: int | None = None
    
    current_rank: int | None = None
    previous_rank: int | None = None
    peak_rank: int | None = None
    entry_rank: int | None = None
    

@dataclass
class Song:
    name: str
    artists: list[str]
    streams: int | None = None
    
    current_rank: int | None = None
    previous_rank: int | None = None
    peak_rank: int | None = None
    entry_rank: int | None = None