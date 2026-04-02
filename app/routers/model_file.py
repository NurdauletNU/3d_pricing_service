from fastapi import APIRouter, Depends, UploadFile, HTTPException
from sqlmodel import Session
from app.models import ModelFile, Project
from app.database import get_session
from app.tasks.analyze_model import analyze_model_task

import os
import shutil

router = APIRouter()

UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ----------------------------
# Загрузка модели
# ----------------------------
@router.post("/{project_id}/models")
def upload_model(project_id: int, file: UploadFile, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    # создаём запись
    model = ModelFile(
        filename=file.filename,
        status="pending",
        project_id=project_id
    )
    session.add(model)
    session.commit()
    session.refresh(model)

    # сохраняем файл
    filepath = os.path.join(UPLOAD_DIR, f"{model.id}_{file.filename}")
    with open(filepath, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # отправляем в очередь
    analyze_model_task.delay(model.id, filepath)

    return {
        "id": model.id,
        "filename": model.filename,
        "status": model.status
    }


# ----------------------------
# Список моделей проекта
# ----------------------------
@router.get("/{project_id}/models")
def get_models(project_id: int, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    return [
        {
            "id": m.id,
            "filename": m.filename,
            "status": m.status
        }
        for m in project.models
    ]


# ----------------------------
# Удаление модели
# ----------------------------
@router.delete("/{project_id}/models/{model_id}")
def delete_model(project_id: int, model_id: int, session: Session = Depends(get_session)):
    model = session.get(ModelFile, model_id)

    if not model or model.project_id != project_id:
        raise HTTPException(404, "Model not found")

    # удалить файл с диска
    filepath = os.path.join(UPLOAD_DIR, f"{model.id}_{model.filename}")
    if os.path.exists(filepath):
        os.remove(filepath)

    session.delete(model)
    session.commit()

    return {"status": "deleted"}