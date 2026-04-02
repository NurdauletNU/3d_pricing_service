from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.models import Project
from app.database import get_session
from app.schemas import ProjectCreate, ProjectRead

router = APIRouter()

@router.post("/", response_model=ProjectRead, operation_id="create_project_model_file")
def create_project(project: ProjectCreate, session: Session = Depends(get_session)):
    new_project = Project(
        name=project.name,
        client=project.client,
        contact=project.contact,
        notes=project.notes,
        user_id=project.user_id
    )
    session.add(new_project)
    session.commit()
    session.refresh(new_project)
    return new_project

@router.get("/{project_id}/full", operation_id="get_full_project_model_file")
def get_full_project(project_id: int, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Project not found")
    return {
        "id": project.id,
        "name": project.name,
        "client": project.client,
        "contact": project.contact,
        "notes": project.notes,
        "models": [{"id": m.id, "filename": m.filename, "status": m.status} for m in project.models],
        "parameters": project.parameters.dict() if project.parameters else None,
        "results": project.results.dict() if project.results else None,
        "ai_texts": [t.dict() for t in project.ai_texts],
    }