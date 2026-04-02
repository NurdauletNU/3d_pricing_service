from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.models import Project, AIText
from app.database import get_session
from app.schemas import AITextRead
import openai  # pip install openai

router = APIRouter()

# 🔹 Настройки OpenAI (у тебя должен быть API key)
openai.api_key = "YOUR_OPENAI_API_KEY"


def generate_ai_text(project_name: str, weight: float, total_price: float, currency: str) -> dict:
    """
    Генерирует описание детали и коммерческий текст через OpenAI GPT
    """
    prompt = (
        f"У тебя есть 3D деталь '{project_name}' весом {weight:.2f} г.\n"
        f"Стоимость: {total_price:.2f} {currency}.\n"
        "Сгенерируй:\n"
        "1) Короткое описание детали для проекта.\n"
        "2) Короткий коммерческий текст для клиента.\n"
        "Выведи в формате JSON с полями 'description' и 'commercial_text'."
    )

    try:
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5
        )
        content = response.choices[0].message.content.strip()

        # Попытка превратить ответ в словарь
        import json
        data = json.loads(content)
        return data
    except Exception as e:
        # fallback, если что-то пошло не так
        return {
            "description": f"Деталь '{project_name}', вес {weight:.2f} г",
            "commercial_text": f"Стоимость: {total_price:.2f} {currency}"
        }


@router.post("/{project_id}/ai", response_model=AITextRead)
def generate_ai(project_id: int, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    if not project.parameters or not project.results:
        raise HTTPException(400, "Project incomplete")

    r = project.results
    p = project.parameters

    # 🔹 Генерация текста через AI
    ai_data = generate_ai_text(project.name, r.weight, r.total_price, p.currency)

    # 🔹 Сохраняем или обновляем
    existing = session.exec(select(AIText).where(AIText.project_id == project_id)).first()
    if existing:
        existing.description = ai_data["description"]
        existing.commercial_text = ai_data["commercial_text"]
        ai_record = existing
    else:
        ai_record = AIText(
            project_id=project_id,
            description=ai_data["description"],
            commercial_text=ai_data["commercial_text"]
        )
        session.add(ai_record)

    session.commit()
    session.refresh(ai_record)
    return ai_record


@router.get("/{project_id}/ai", response_model=AITextRead)
def get_ai(project_id: int, session: Session = Depends(get_session)):
    ai_record = session.exec(select(AIText).where(AIText.project_id == project_id)).first()
    if not ai_record:
        raise HTTPException(404, "AI text not generated")
    return ai_record