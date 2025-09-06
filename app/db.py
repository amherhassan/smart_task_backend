import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()  # <--- make sure this is here

MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("DB_NAME", "smart_task_db")

_client = AsyncIOMotorClient(MONGODB_URI)
db = _client[DB_NAME]

async def init_indexes():
    await db.users.create_index("email", unique=True)
