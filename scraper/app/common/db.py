import psycopg

from app.common.logger import logger
from app.common.config import DbConnectionConfig

def get_connection(connection_config: DbConnectionConfig) -> psycopg.Connection:
    connection_str = f"host={connection_config.host} port={connection_config.port} db-name={connection_config.db} user={connection_config.user} password={connection_config.pw}"

    logger.info(f"Getting connection for connection string {connection_str}")
    return psycopg.connect(connection_str)
