import os
from dotenv import load_dotenv
load_dotenv()


NPI_API_URL = os.getenv("NPI_API_URL")
GOOGLE_MAPS_KEY = os.getenv("GOOGLE_MAPS_KEY")
DB_URL = os.getenv("DB_URL")