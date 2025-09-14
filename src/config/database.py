# import os
# from peewee import MySQLDatabase, Model
# from dotenv import load_dotenv

# load_dotenv()

# db = MySQLDatabase(
#     database = os.getenv("DB_NAME"),
#     user= os.getenv("DB_USER"),   
#     password=os.getenv("DB_PASSWORD"),       
#     host=os.getenv("DB_HOST"),
#     port=int(os.getenv("DB_PORT", 3306)),
#     **{'driver': 'PyMySQL'}
# )


# class BaseModel(Model):
#     class Meta:
#         database = db

import os
from peewee import Model
from dotenv import load_dotenv
from playhouse.pool import PooledMySQLDatabase

load_dotenv()

# --- Gunakan PyMySQL (lebih gampang) ---
db = PooledMySQLDatabase(
    os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 3306))
)


class BaseModel(Model):
    class Meta:
        database = db
