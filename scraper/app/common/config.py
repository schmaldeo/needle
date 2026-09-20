from dataclasses import dataclass
import yaml

from app.common.logger import logger

@dataclass
class DbConnectionConfig:
    host: str
    port: int
    db: str
    user: str
    pw: str

@dataclass
class DbConfig:
    connection: DbConnectionConfig
    schemas: dict[str, list[str]]

@dataclass
class Config:
    pages: list[str]
    db: DbConfig


with open('scraper.yaml', 'r') as file:
    data = yaml.safe_load(file)

connection_config = DbConnectionConfig(**data['db']['connection'])

db_config = DbConfig(
    connection=connection_config, 
    schemas=data['db']['schemas']
)

config = Config(
    pages=data['pages'],
    db=db_config
)

logger.debug(f"Parsed config: {config}")