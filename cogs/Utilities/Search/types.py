from dataclasses import dataclass


@dataclass
class Result:
    title: str
    description: str
    
    link_title: str
    link_url: str
    icon_url: str