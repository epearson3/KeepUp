# Pydantic models: the shape of the data this service accepts and returns.
# FastAPI uses them to check each request before the endpoint function runs,
# and rejects bad data with a 422 error.
#
# There are two models because the server picks the id:
#   - the "Create" model is what the app sends (no id)
#   - the other model is the saved record the server returns (has an id)

# datetime: a date and a time in one value, so appointments are easy to sort.
from datetime import datetime

# BaseModel: gives a class validation. Without it, type hints aren't enforced.
# Field: adds extra rules to a field, such as a minimum length.
from pydantic import BaseModel, Field


# What the app sends to create an appointment. It has no id, because the
# server picks one. Fields without a default value are required.
class AppointmentCreate(BaseModel):
    title: str = Field(min_length=1)  # required, and can't be empty ("")
    starts_at: datetime
    location: str = Field(min_length=1)
    notes: str | None = None  # optional: "= None" means it can be left out


# A saved appointment, which the server returns to the app. It inherits every
# field (and rule) from AppointmentCreate and adds the id.
class Appointment(AppointmentCreate):
    id: int

