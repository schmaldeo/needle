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
class PageConfig:
    module: str
    base_url: str

@dataclass
class Config:
    app: AppConfig
    pages: dict[str, PageConfig]
    db: DbConfig


with open('scraper.yaml', 'r') as file:
    data = yaml.safe_load(file)

connection_config = DbConnectionConfig(**data['db']['connection'])
app_config = AppConfig(**data['app'])

pages_config = {name: PageConfig(**config) for name, config in data['pages'].items()}

db_config = DbConfig(
    connection=connection_config, 
    schemas=data['db']['schemas']
)

config = Config(
    app=app_config,
    pages=pages_config,
    db=db_config
)

logger.debug(f"Parsed config: {config}")