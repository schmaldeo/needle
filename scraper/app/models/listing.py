from dataclasses import dataclass
from datetime import datetime

@dataclass
class Listing:
    title: str
    company: str
    url: str
    description: str | None
    created: datetime | None