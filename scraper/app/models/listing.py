from dataclasses import dataclass
from datetime import datetime

@dataclass
class Listing:
    title: str
    company: str
    url: str
    created: datetime | None