from pydantic import BaseModel
from typing import Optional, List

# ----------------------------
# Пользователи
# ----------------------------
class UserCreate(BaseModel):
    email: str
    password: str

class UserRead(BaseModel):
    id: int
    email: str

# ----------------------------
# Проект
# ----------------------------
class ProjectCreate(BaseModel):
    name: str
    client: Optional[str] = None
    contact: Optional[str] = None
    notes: Optional[str] = None
    user_id: int

class ProjectRead(BaseModel):
    id: int
    name: str
    client: Optional[str]
    contact: Optional[str]
    notes: Optional[str]

# ----------------------------
# Модель
# ----------------------------
class ModelFileRead(BaseModel):
    id: int
    filename: str
    status: str

# ----------------------------
# Параметры производства
# ----------------------------
class ProductionParametersBase(BaseModel):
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

class ProductionParametersRead(ProductionParametersBase):
    id: int
    project_id: int

# ----------------------------
# Результаты расчёта
# ----------------------------
class CalculationResultRead(BaseModel):
    id: int
    weight: float
    material_cost: float
    production_time: float
    overhead: float
    profit: float
    total_price: float

# ----------------------------
# AI текст
# ----------------------------
class AITextRead(BaseModel):
    id: int
    description: str
    commercial_text: str