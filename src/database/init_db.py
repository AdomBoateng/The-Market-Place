from models.user import User
from database.session import Base, engine

Base.metadata.create_all(bind=engine)
