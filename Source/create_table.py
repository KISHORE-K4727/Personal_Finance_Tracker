from Source.database import Base, engine
from Source.db_models import TransactionDB

Base.metadata.create_all(bind=engine)

print("Tables created successfully!")