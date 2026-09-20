from app.common.db import get_connection
from app.common.config import config
from app.models.queries import INSERT_TEMPLATE
from app.models.listing import Listing

def insert_listing():
