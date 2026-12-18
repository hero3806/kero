from dataclasses import dataclass


@dataclass
class Result:
    title: str
    description: str
    
    link_title: str
    link_url: str
    icon_url: str
    
@dataclass
class Video:
    title: str | None = None
    author: str | None = None
    url: str | None = None
    error: str | None = None