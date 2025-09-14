from peewee import CharField, IntegerField, Check, TimestampField
from config.database import BaseModel

class Equipment(BaseModel):
    id = IntegerField(primary_key=True)
    equipment_name = CharField(max_length=50)
    level = CharField(constraints=[Check("level IN ('ringan', 'sedang')")])
    voice_reps = CharField(max_length=255)
    voice_calories = CharField(max_length=255)
    instruction_text = CharField()
    created_at = TimestampField()
    updated_at = TimestampField()

    class Meta:
        table_name = "equipment_instruction"






