from sqlalchemy import create_engine
from dotenv import load_dotenv
import logging
import os

# Server constants
load_dotenv()

USER = os.getenv('DB_USER', 'root')
PASSWORD = os.getenv('DB_PASSWORD')
HOST = os.getenv('DB_HOST', 'localhost')
PORT = os.getenv('DB_PORT', '3306')
DATABASE = os.getenv('DB_NAME', 'sales')


def createSQLengine(dbUrl):
    # Set db url
    dbUrl = f"mysql+mysqlconnector://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}"
    
    try: 
        engine = create_engine(dbUrl)
        # Test connection
        with engine.connect() as conn:
            pass
        return engine
    except Exception as e:
        logging.error(f"Enginee creation failed: {e}")
        return None

if __name__ == "__main__":
    engine = createSQLengine()
    if engine:
        print("Successfully connected to MySQL")