from app.database.base import Base
from app.database.connection import engine


def init_db():
    """Create any missing tables. Called once when the server starts."""
    # Importing a models file registers its tables on Base.
    # Every module's models must be imported here.
    from app.modules.assessments import models as _assessments  # noqa: F401
    from app.modules.loans import models as _loans  # noqa: F401
    from app.modules.profile import models as _profile  # noqa: F401

    Base.metadata.create_all(bind=engine)