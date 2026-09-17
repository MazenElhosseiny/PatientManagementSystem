import mysql.connector
from mysql.connector import pooling
from config import Config

_pool = None

def init_pool():
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="pms_pool",
            pool_size=8,
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
        )
    return _pool

def get_connection():
    """Borrow a connection from the pool. Caller is responsible for closing it
    (which returns it to the pool rather than actually disconnecting)."""
    if _pool is None:
        init_pool()
    return _pool.get_connection()
