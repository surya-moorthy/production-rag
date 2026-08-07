import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session

load_dotenv()

DATABASE_URL = make_url(os.getenv("DATABASE_URL"))
print(f"DB URL: {DATABASE_URL}, username : {DATABASE_URL.username}, password : {DATABASE_URL.password}")


engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine, autoflush=False, class_=Session)

class Base(DeclarativeBase):
    pass


def get_session():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()