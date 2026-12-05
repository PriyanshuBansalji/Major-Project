from app.db.session import engine, Base
from app.models.event import NetworkEvent
from app.models.alert import Alert
from app.models.knowledge import KnowledgeDocument, AuditLog


def init_db():
    Base.metadata.create_all(bind=engine)

