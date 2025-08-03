from sqlalchemy.orm import Session
from . import models, schemas, auth

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_pw = auth.hash_password(user.password)
    db_user = models.User(
        name=user.name,
        email=user.email,
        password_hash=hashed_pw,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
from typing import List

def get_users_by_role(db: Session, role: str) -> List[models.User]:
    return db.query(models.User).filter(models.User.role == role).all()

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def delete_user(db: Session, user_id: int):
    user = get_user_by_id(db, user_id)
    if user:
        db.delete(user)
        db.commit()
    return user
from sqlalchemy.orm import Session
from . import models

# ✅ Create a new appointment
def create_appointment(db: Session, patient_id: int, doctor_id: int):
    appointment = models.Appointment(
        patient_id=patient_id,
        doctor_id=doctor_id,
        status="pending"  # default status
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment

# ✅ Get all appointments for current user
def get_appointments_for_user(db: Session, user: models.User):
    if user.role == "patient":
        return db.query(models.Appointment).filter(models.Appointment.patient_id == user.id).all()
    elif user.role == "doctor":
        return db.query(models.Appointment).filter(models.Appointment.doctor_id == user.id).all()
    else:
        return []
