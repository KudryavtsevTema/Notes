from dotenv import load_dotenv
import os


load_dotenv()


DATABASE_URL = os.getenv('DATABASE_URL')
SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_SECOND = 3600
REFRESH_TOKEN_EXPIRE_SECOND = 7 * 24 * 60 * 60