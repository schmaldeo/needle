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
class AppConfig:
    stdout_logging: bool
    log_level: int

@dataclass
class DbConfig:
    connection: DbConnectionConfig
    schemas: dict[str, list[str]]

@dataclass
class Config:
    app: AppConfig
    pages: list[str]
    db: DbConfig


with open('scraper.yaml', 'r') as file:
    data = yaml.safe_load(file)

connection_config = DbConnectionConfig(**data['db']['connection'])
app_config = AppConfig(**data['app'])

db_config = DbConfig(
    connection=connection_config, 
    schemas=data['db']['schemas']
)

config = Config(
    app=app_config,
    pages=data['pages'],
    db=db_config
)

logger.debug(f"Parsed config: {config}")