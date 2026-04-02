from app.celery_app import celery_app
from app.models import ModelFile, Project
from app.database import engine
from sqlmodel import Session
import time, os

@celery_app.task
def analyze_model_task(model_id: int, filepath: str):
    
    time.sleep(2)  # имитация анализа

    # Обновление статуса в базе через обычный Session
    with Session(engine) as session:
        model = session.get(ModelFile, model_id)
        if model:
            model.status = "done"
            session.add(model)
            session.commit()



# uvicorn app.main:app --reload