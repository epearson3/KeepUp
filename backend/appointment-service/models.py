# Pydantic models: the shape of the data this service accepts and returns.
# FastAPI uses them to check each request before the endpoint function runs,
# and rejects bad data with a 422 error.
#
# There are two models because the server picks the id:
#   - the "Create" model is what the app sends (no id)
#   - the other model is the saved record the server returns (has an id)

from datetime import datetime
from pydantic import BaseModel, Field

class AppointmentCreate(BaseModel):
    title: str = Field(min_length=1)
    starts_at: datetime
    location: str = Field(min_length=1)
    notes: str | None = None

class Appointment(AppointmentCreate):
    id: int

