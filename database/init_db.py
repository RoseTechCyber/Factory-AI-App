# database/init_db.py

from database.models import Base
from database.session import engine

Base.metadata.create_all(bind=engine)

print("FireForge Factory database initialized.")
