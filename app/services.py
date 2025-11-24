import random
from sqlalchemy.orm import Session
from app import models, schemas

def get_or_create_lead(db: Session, external_id: str) -> models.Lead:
    """Ищет лида по ID. Если нет — создает нового."""
    lead = db.query(models.Lead).filter(models.Lead.external_id == external_id).first()
    if not lead:
        lead = models.Lead(external_id=external_id)
        db.add(lead)
        db.commit()
        db.refresh(lead)
    return lead

def get_current_load(db: Session, operator_id: int) -> int:
    """Считаем количество активных обращений у оператора."""
    return db.query(models.Interaction).filter(
        models.Interaction.operator_id == operator_id,
        models.Interaction.is_active == True
    ).count()

def select_operator(db: Session, source_id: int) -> models.Operator | None:
    """
    Алгоритм выбора оператора:
    1. Берем всех, кто привязан к источнику.
    2. Отсеиваем неактивных и перегруженных.
    3. Выбираем случайного с учетом веса (weight).
    """
    # 1. Получаем конфигурации для источника
    configs = db.query(models.SourceOperatorConfig).filter(
        models.SourceOperatorConfig.source_id == source_id
    ).all()
    
    if not configs:
        return None

    candidates = []
    weights = []

    # 2. Фильтруем операторов
    for conf in configs:
        operator = conf.operator
        
        # Проверка активности
        if not operator.is_active:
            continue
        
        # Проверка лимита нагрузки
        current_load = get_current_load(db, operator.id)
        if current_load >= operator.load_limit:
            continue
        
        candidates.append(operator)
        weights.append(conf.weight)

    if not candidates:
        return None

    # 3. Взвешенный случайный выбор
    # random.choices возвращает список, берем первый элемент [0]
    selected = random.choices(candidates, weights=weights, k=1)[0]
    return selected

def create_interaction_logic(db: Session, data: schemas.InteractionCreate):
    """Оркестратор создания обращения"""
    # 1. Найти/Создать лида
    lead = get_or_create_lead(db, data.external_lead_id)
    
    # 2. Выбрать оператора
    operator = select_operator(db, data.source_id)
    
    # 3. Создать обращение
    interaction = models.Interaction(
        lead_id=lead.id,
        source_id=data.source_id,
        operator_id=operator.id if operator else None,
        content=data.content,
        is_active=True # По умолчанию обращение активно
    )
    
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    
    return interaction