from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Имя файла базы данных 
SQLALCHEMY_DATABASE_URL = "sqlite:///./crm.db"

# Создаем движок. 
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Фабрика сессий для работы с БД
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для всех моделей
Base = declarative_base()

# Функция-генератор для получения сессии 
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()