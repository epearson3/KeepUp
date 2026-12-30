from fastapi import FastAPI
from models import Appointment, AppointmentCreate


app = FastAPI()

appointments: list[Appointment] = []  # in-memory storage for appointments
next_id = 1

@app.get("/appointments")
def get_appointments() -> list[Appointment]:
    return appointments

@app.post("/appointments", status_code=201)
def create_appointment(appointment_create: AppointmentCreate) -> Appointment:
    global next_id
    new_id = next_id  # only goes up when a new appointment is created
    next_id += 1
    appointment = Appointment(id=new_id, **appointment_create.model_dump())
    appointments.append(appointment)
    return appointment