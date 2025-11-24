from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from app import models, schemas, database, services

# --- Инициализация ---

# Создаем таблицы в базе данных при запуске 
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Mini-CRM Lead Distributor")

# --- Операторы ---

@app.post("/operators/", response_model=schemas.OperatorOut)
def create_operator(op: schemas.OperatorCreate, db: Session = Depends(database.get_db)):
    """Создать нового оператора"""
    db_op = models.Operator(name=op.name, load_limit=op.load_limit)
    db.add(db_op)
    db.commit()
    db.refresh(db_op)
    return db_op

@app.get("/operators/", response_model=List[schemas.OperatorOut])
def list_operators(db: Session = Depends(database.get_db)):
    """Показать всех операторов"""
    return db.query(models.Operator).all()

# --- Источники/Боты ---

@app.post("/sources/", response_model=schemas.SourceCreate)
def create_source(source: schemas.SourceCreate, db: Session = Depends(database.get_db)):
    """Создать источник (например, 'TelegramBot1')"""
    db_source = models.Source(name=source.name)
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source

@app.post("/sources/{source_id}/assign_operator")
def assign_operator_to_source(
    source_id: int, 
    config: schemas.ConfigCreate, 
    db: Session = Depends(database.get_db)
):
    """
    Привязать оператора к источнику и задать вес (компетенцию).
    Если связь уже есть — обновит вес.
    """
    existing = db.query(models.SourceOperatorConfig).filter(
        models.SourceOperatorConfig.source_id == source_id,
        models.SourceOperatorConfig.operator_id == config.operator_id
    ).first()
    
    if existing:
        existing.weight = config.weight
    else:
        new_conf = models.SourceOperatorConfig(
            source_id=source_id,
            operator_id=config.operator_id,
            weight=config.weight
        )
        db.add(new_conf)
    
    db.commit()
    return {"status": "ok", "detail": f"Operator {config.operator_id} assigned to source {source_id} with weight {config.weight}"}

# --- Главная логика распределения ---

@app.post("/interactions/", response_model=schemas.InteractionOut)
def register_interaction(
    interaction_in: schemas.InteractionCreate, 
    db: Session = Depends(database.get_db)
):
    """
    РЕГИСТРАЦИЯ ЛИДА:
    1. Ищет или создает лида.
    2. Выбирает оператора (с учетом весов и лимитов).
    3. Создает запись обращения.
    """
    # Проверка существования источника
    source = db.query(models.Source).get(interaction_in.source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    result = services.create_interaction_logic(db, interaction_in)
    return result

# --- Просмотр статистики ---

@app.get("/stats/distribution")
def get_distribution_stats(db: Session = Depends(database.get_db)):
    """Показывает текущую нагрузку: сколько тикетов у кого"""
    # Считаем тикеты по операторам
    stats = db.query(
        models.Operator.name, 
        func.count(models.Interaction.id)
    ).join(models.Interaction, models.Operator.id == models.Interaction.operator_id)\
     .group_by(models.Operator.name).all()
    
    # Считаем неназначенные 
    unassigned = db.query(models.Interaction).filter(models.Interaction.operator_id == None).count()
    
    return {
        "by_operator": {name: count for name, count in stats},
        "unassigned_leads": unassigned
    }