from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.models import Project, CalculationResult
from app.database import get_session

router = APIRouter()

@router.post("/{project_id}/calculate")
def calculate(project_id: int, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)

    if not project:
        raise HTTPException(404, "Project not found")

    if not project.parameters:
        raise HTTPException(400, "Parameters not set")

    if not project.models:
        raise HTTPException(400, "No model uploaded")

    p = project.parameters

    weight = p.density * 100
    material_cost = weight * p.price_per_unit
    production_time = p.print_time + p.postprocess_time + p.modeling_time
    overhead = production_time * 0.5
    profit = material_cost * p.markup
    total_price = material_cost + overhead + profit

    if project.results:
        r = project.results
        r.weight = weight
        r.material_cost = material_cost
        r.production_time = production_time
        r.overhead = overhead
        r.profit = profit
        r.total_price = total_price
    else:
        r = CalculationResult(
            weight=weight,
            material_cost=material_cost,
            production_time=production_time,
            overhead=overhead,
            profit=profit,
            total_price=total_price,
            project_id=project_id
        )
        session.add(r)

    session.commit()
    session.refresh(r)

    return {
        "weight": r.weight,
        "material_cost": r.material_cost,
        "production_time": r.production_time,
        "overhead": r.overhead,
        "profit": r.profit,
        "total_price": r.total_price
    }


@router.get("/{project_id}/result")
def get_result(project_id: int, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)

    if not project or not project.results:
        raise HTTPException(404, "No result")

    r = project.results
    return {
        "weight": r.weight,
        "material_cost": r.material_cost,
        "production_time": r.production_time,
        "overhead": r.overhead,
        "profit": r.profit,
        "total_price": r.total_price
    }