from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

class User(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    email: str
    password_hash: str
    projects: List["Project"] = Relationship(back_populates="owner")

class Project(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    name: str
    client: Optional[str]
    contact: Optional[str]
    notes: Optional[str]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    user_id: int = Field(foreign_key="user.id")
    owner: User = Relationship(back_populates="projects")
    models: List["ModelFile"] = Relationship(back_populates="project")
    parameters: Optional["ProductionParameters"] = Relationship(back_populates="project", sa_relationship_kwargs={"uselist": False})
    results: Optional["CalculationResult"] = Relationship(back_populates="project", sa_relationship_kwargs={"uselist": False})
    ai_texts: List["AIText"] = Relationship(back_populates="project")

class ModelFile(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    filename: str
    status: str = "pending"  # pending / processing / done / error
    project_id: int = Field(foreign_key="project.id")
    project: Project = Relationship(back_populates="models")

class ProductionParameters(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    technology: str
    material: str
    density: float
    price_per_unit: float
    fill_percent: float
    support_percent: float
    print_time: float
    postprocess_time: float
    modeling_time: float
    batch_count: int
    markup: float
    defect_rate: float
    tax: float
    electricity_cost: float
    currency: str
    project_id: int = Field(foreign_key="project.id")
    project: Project = Relationship(back_populates="parameters")

class CalculationResult(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    weight: float
    material_cost: float
    production_time: float
    overhead: float
    profit: float
    total_price: float
    project_id: int = Field(foreign_key="project.id")
    project: Project = Relationship(back_populates="results")

class AIText(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    description: str
    commercial_text: str
    project_id: int = Field(foreign_key="project.id")
    project: Project = Relationship(back_populates="ai_texts")