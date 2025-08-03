from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm

from . import models, schemas, crud, auth
from .database import SessionLocal, engine
from .dependencies import get_current_user, get_db
from typing import List
from fastapi import WebSocket, WebSocketDisconnect


online_doctors = set()  # ⚠ In-memory store — resets on server restart

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Welcome to the Telemedicine API"}

@app.post("/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db, user)

@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, form_data.username)
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}
from .dependencies import get_current_user

@app.get("/me", response_model=schemas.UserOut)
def read_current_user(current_user: models.User = Depends(get_current_user)):
    return current_user
from typing import List

@app.get("/doctors", response_model=List[schemas.UserOut])
def list_doctors(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.get_users_by_role(db, "doctor")

@app.get("/patients", response_model=List[schemas.UserOut])
def list_patients(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.get_users_by_role(db, "patient")

@app.delete("/users/{user_id}", response_model=schemas.UserOut)
def delete_user(user_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    # Optional: Only allow doctor role to delete users
    if current_user.role != "doctor":
        raise HTTPException(status_code=403, detail="Not authorized to delete users")
    deleted = crud.delete_user(db, user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="User not found")
    return deleted
@app.post("/appointments", response_model=schemas.AppointmentOut)
def create_appointment(
    appointment: schemas.AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role != "patient":
        raise HTTPException(status_code=403, detail="Only patients can create appointments")
    return crud.create_appointment(
        db=db,
        patient_id=current_user.id,
        doctor_id=appointment.doctor_id
    )


@app.get("/appointments", response_model=List[schemas.AppointmentOut])
def get_appointments(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.get_appointments_for_user(db, current_user)

@app.websocket("/ws/doctor/{doctor_id}")
async def doctor_status_ws(websocket: WebSocket, doctor_id: int):
    await websocket.accept()
    online_doctors.add(doctor_id)
    try:
        while True:
            await websocket.receive_text()  # keep connection alive
    except WebSocketDisconnect:
        online_doctors.discard(doctor_id)
@app.get("/status")
def get_online_doctors():
    return {"online_doctor_ids": list(online_doctors)}
