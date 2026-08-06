from sqlalchemy.orm import sessionmaker
from app.db.engine import get_engine

engine = get_engine()
session_local = sessionmaker(bind=engine)


def make_session():
    """
    Create a full session from our config file
    """
    return session_local()

