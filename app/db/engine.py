"""
A utility module for managing MySQL database connections and initialization.

Allows us to get SQLAlchemy Engine instances that connect to the server database,
built from the configuration in the local ``config.ini`` file.
"""

import configparser

from sqlalchemy import Engine
from sqlalchemy import create_engine


def get_db_config() -> dict:
    """
    Load MySQL connection settings from the local ``config.ini`` file.

    The function reads the ``[mysql]`` section and extracts the database
    connection parameters, which can turn into a database url.

    Returns:
        dict: A dictionary containing the following keys:
              ``host``, ``user``, ``password``, ``database``.
    """

    config = configparser.ConfigParser()
    config.read("config.ini")
    return {
        "host": config["mysql"]["host"],
        "user": config["mysql"]["user"],
        "password": config["mysql"]["password"],
        "database": config["mysql"]["database"],
    }


def get_server_engine() -> Engine:
    """
    Create an Engine instance that connects to the MySQL server, from the configuration
    in the config.ini

    Returns:
        Engine: An SQLAlchemy Engine instance that is configured to communicate with
        the server database.
    """
    db = get_db_config()
    server_url = f"mysql+pymysql://{db['user']}:{db['password']}@{db['host']}"
    engine = create_engine(server_url, echo=False, future=True)
    return engine


def get_engine() -> Engine:
    """
    Create an SQLAlchemy engine instance from our config.ini and returns it.

    Returns:
        Engine: An SQLAlchemy Engine instance that is configured to communicate with
        the server database.
    """
    db = get_db_config()
    db_url = (
        f"mysql+pymysql://{db['user']}:{db['password']}@{db['host']}/{db['database']}"
    )
    engine = create_engine(db_url, echo=True, future=True)
    return engine
