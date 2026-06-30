"""
Pydantic models for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional


class PatientData(BaseModel):
    """Input data for no-show risk prediction."""
    patient_name: str = Field(..., min_length=1, description="Patient full name")
    age: Optional[int] = Field(default=30, ge=0, le=120)
    gender: Optional[int] = Field(default=0, description="0=Female, 1=Male")
    scholarship: Optional[int] = Field(default=0, ge=0, le=1)
    hypertension: Optional[int] = Field(default=0, ge=0, le=1)
    diabetes: Optional[int] = Field(default=0, ge=0, le=1)
    alcoholism: Optional[int] = Field(default=0, ge=0, le=1)
    handicap: Optional[int] = Field(default=0, ge=0, le=4)
    sms_received: Optional[int] = Field(default=1, ge=0, le=1)
    days_in_advance: Optional[int] = Field(default=5, ge=0)
    previous_appointments: Optional[int] = Field(default=0, ge=0)
    previous_no_shows: int = Field(default=0, ge=0)
    distance_km: float = Field(default=5.0, ge=0)
    waiting_days: int = Field(default=3, ge=0)


class BookAppointmentRequest(BaseModel):
    """Request body for booking an appointment."""
    patient_name: str = Field(..., min_length=1)
    department: str = Field(..., min_length=1)
    date: str = Field(..., min_length=1)
    time: str = Field(..., min_length=1)
    doctor_name: Optional[str] = None


class RescheduleRequest(BaseModel):
    """Request body for rescheduling an appointment."""
    patient_name: str = Field(..., min_length=1)
    new_date: str = Field(..., min_length=1)
    new_time: str = Field(..., min_length=1)


class UpdatePatientRequest(BaseModel):
    """Request body for updating patient profile."""
    name: str = Field(..., min_length=1)
    age: Optional[int] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    blood_group: Optional[str] = None
    address: Optional[str] = None
