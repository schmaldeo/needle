from dataclasses import dataclass
import yaml

from app.common.logger import logger

@dataclass
class DbConnectionConfig:
    port: int
    db: str
    user: str
    pw: str

# separate lists of fields for selecting and inserting,
# as we might want not to explicitly set all fields in an insert
# (e.g. created date might be set by default by the DB engine)
@dataclass
class Schema:
    select: list[str]
    insert: list[str]

@dataclass
class DbConfig:
    connection: DbConnectionConfig
    schemas: list[Schema]

@dataclass
class Config:
    pages: list[str]
    db: DbConfig


with open('scrape_all.yaml', 'r') as file:
    data = yaml.safe_load(file)

connection_config = DbConnectionConfig(**data['db']['connection'])
schemas_config = [Schema(**s) for s in data['db']['schemas']]

db_config = DbConfig(
    connection=connection_config, 
    schemas=schemas_config
)

config = Config(
    pages=data['pages'],
    db=db_config
)

logger.debug(f"Parsed config: {config}")