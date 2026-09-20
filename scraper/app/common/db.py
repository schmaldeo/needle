import psycopg

from app.common.logger import logger

def get_connection(db: str, user: str, pw: str):
    connection_str = f"dbname={db} user={user} password={pw}"

    logger.info(f"Getting connection for connection string {connection_str}")
    return psycopg.connect(connection_str)
