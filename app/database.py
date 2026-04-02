from sqlmodel import SQLModel, Session, create_engine
import os

DB_FILE = "./3d_pricing.db"
DATABASE_URL = f"sqlite:///{DB_FILE}"

engine = create_engine(DATABASE_URL, echo=True)

def get_session():
    with Session(engine) as session:
        yield session

def init_db():
    if not os.path.exists(DB_FILE):
        SQLModel.metadata.create_all(engine)