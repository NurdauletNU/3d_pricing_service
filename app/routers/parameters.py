from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.models import Project, ProductionParameters
from app.database import get_session
from app.schemas import ProductionParametersBase, ProductionParametersRead

router = APIRouter()

@router.put("/{project_id}/parameters", response_model=ProductionParametersRead)
def upsert_parameters(project_id: int, params: ProductionParametersBase, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    if project.parameters:
        for k, v in params.dict().items():
            setattr(project.parameters, k, v)
        db_params = project.parameters
    else:
        db_params = ProductionParameters(**params.dict(), project_id=project_id)
        session.add(db_params)

    session.commit()
    session.refresh(db_params)
    return db_params


@router.get("/{project_id}/parameters", response_model=ProductionParametersRead)
def get_parameters(project_id: int, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)
    if not project or not project.parameters:
        raise HTTPException(404, "Parameters not found")
    return project.parameters