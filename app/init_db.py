from sqlmodel import SQLModel
from app.database import engine
from app.models import User  # импорт модели

SQLModel.metadata.create_all(engine)
print("Таблицы созданы!")