from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "postgresql://postgres:1471@localhost/fastapi"

## databse dependency(necessary for connecting to database)
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
        
engine = create_engine(SQLALCHEMY_DATABASE_URL)  
SessionLocal =sessionmaker(autocommit = False,autoflush=False,bind = engine)
Base = declarative_base()