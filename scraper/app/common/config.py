from dataclasses import dataclass
import yaml
import os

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


def load_config() -> Config:
    with open('config/scraper.yaml', 'r') as file:
        data = yaml.safe_load(file)

    connection_config = DbConnectionConfig(
        host=os.getenv('POSTGRES_HOST'),
        port=os.getenv('POSTGRES_PORT'),
        db=os.getenv('POSTGRES_DB'),
        user=os.getenv('POSTGRES_USER'),
        pw=os.getenv('POSTGRES_PASSWORD')
    )
    app_config = AppConfig(**data['app'])

    pages_config = {name: PageConfig(**page) for name, page in data['pages'].items()}

    db_config = DbConfig(
        connection=connection_config,
        schemas=data['db']['schemas']
    )

    return Config(
        app=app_config,
        pages=pages_config,
        db=db_config
    )


config = load_config()


def reload_config() -> Config:
    new_config = load_config()
    config.__dict__.update(new_config.__dict__)
    logger.debug(f"Parsed config: {config}")
    return config