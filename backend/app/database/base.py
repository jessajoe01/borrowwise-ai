from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import Member 1's SQLAlchemy models so Alembic / Base.metadata.create_all discovers them
from app.modules.profile.models import User, FinancialProfile, ExpenseCategory  # noqa: E402, F401