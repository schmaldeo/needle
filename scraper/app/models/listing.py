from typing import Optional
from datetime import datetime

@dataclass
class Listing:
    title: str
    company: str
    url: str
    created: Optional(datetime)