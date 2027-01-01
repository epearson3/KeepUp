from fastapi import FastAPI, HTTPException
from models import Appointment, AppointmentCreate


app = FastAPI()

appointments: list[Appointment] = []  # in-memory storage for appointments
next_id = 1

@app.get("/appointments")
def get_appointments() -> list[Appointment]:
    return sorted(appointments, key=lambda a: a.starts_at)  # sort by starts_at

@app.get("/appointments/{appointment_id}")
def get_an_appointment(appointment_id: int) -> Appointment:
    for appointment in appointments:
        if appointment.id == appointment_id:
            return appointment
    raise HTTPException(status_code=404, detail="Appointment not found")

@app.post("/appointments", status_code=201)
def create_appointment(appointment_create: AppointmentCreate) -> Appointment:
    global next_id
    new_id = next_id  # only goes up when a new appointment is created
    next_id += 1
    appointment = Appointment(id=new_id, **appointment_create.model_dump())
    appointments.append(appointment)
    return appointment