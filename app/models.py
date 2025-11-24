from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base

class Lead(Base):
    """Клиент (лид). Идентифицируется по external_id."""
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, index=True) # Например, email или telegram_id
    
    interactions = relationship("Interaction", back_populates="lead")


class Source(Base):
    """Источник (например, Бот)."""
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)
    
    configs = relationship("SourceOperatorConfig", back_populates="source")


class Operator(Base):
    """Оператор поддержки."""
    __tablename__ = "operators"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    is_active = Column(Boolean, default=True)
    load_limit = Column(Integer, default=10) # Макс. кол-во активных обращений
    
    configs = relationship("SourceOperatorConfig", back_populates="operator")
    interactions = relationship("Interaction", back_populates="operator")


class SourceOperatorConfig(Base):
    """
    Таблица связи Оператор <-> Источник.
    Хранит 'weight' (вес/компетенцию) оператора для конкретного источника.
    """
    __tablename__ = "source_operator_configs"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sources.id"))
    operator_id = Column(Integer, ForeignKey("operators.id"))
    weight = Column(Integer, default=1) 

    source = relationship("Source", back_populates="configs")
    operator = relationship("Operator", back_populates="configs")

    # Уникальность пары (источник, оператор), чтобы не было дублей
    __table_args__ = (UniqueConstraint('source_id', 'operator_id', name='uix_source_operator'),)


class Interaction(Base):
    """Обращение (Контакт). Основная сущность."""
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    source_id = Column(Integer, ForeignKey("sources.id"))
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=True) # Может быть NULL, если оператор не найден
    
    content = Column(String, nullable=True) # Текст обращения 
    is_active = Column(Boolean, default=True) # True = в работе 

    lead = relationship("Lead", back_populates="interactions")
    operator = relationship("Operator", back_populates="interactions")
    source = relationship("Source")