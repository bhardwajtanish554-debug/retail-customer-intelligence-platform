import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy import URL
#loading enviorment variables
load_dotenv()

#Fetching database credentials

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Create database connection URL
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME
)

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL)

#testing database conection

try:
    with engine.connect() as connection:    
        result = connection.execute(text("SELECT version();"))
        print("PostgreSQL connection successful!")
        print(result.fetchone()[0])
except Exception as error:
    print("Database connection failed!")
    print("Error type:", type(error).__name__)
    print("Error details:", repr(error))