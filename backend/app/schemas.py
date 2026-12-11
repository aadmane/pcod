from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class SignupRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=120)
    language: str = Field(default="en", pattern="^(en|mr|hi)$")
    age_group: str = Field(default="18-24")
    is_adult_confirmed: bool
    consent_health_data: bool


class LoginRequest(BaseModel):
    email: str
    password: str


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8, max_length=128)


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    language: Optional[str] = Field(default=None, pattern="^(en|mr|hi)$")
    age_group: Optional[str] = None
    onboarding_completed: Optional[bool] = None
    age: Optional[int] = Field(default=None, ge=18, le=100)
    weight_kg: Optional[float] = Field(default=None, ge=25.0, le=250.0)
    average_cycle_length: Optional[int] = Field(default=None, ge=15, le=120)
    last_period_start: Optional[date] = None
    dietary_preference: Optional[str] = None
    activity_level: Optional[str] = None
    primary_goals: Optional[str] = None
    notify_period: Optional[bool] = None
    notify_checkin: Optional[bool] = None
    notify_water: Optional[bool] = None
    notify_exercise: Optional[bool] = None


class ConsentUpdateRequest(BaseModel):
    consent_health_data: bool
    consent_ai_context: bool


class CheckinCreateRequest(BaseModel):
    checkin_date: Optional[date] = None
    mood_score: int = Field(default=3, ge=1, le=5)
    energy_score: int = Field(default=3, ge=1, le=5)
    stress_score: int = Field(default=3, ge=1, le=5)
    sleep_hours: float = Field(default=7.0, ge=0.0, le=24.0)
    water_glasses: int = Field(default=6, ge=0, le=30)
    activity_minutes: int = Field(default=20, ge=0, le=300)
    notes: str = ""


class CycleCreateRequest(BaseModel):
    start_date: date
    end_date: Optional[date] = None
    flow_level: str = Field(default="moderate", pattern="^(spotting|light|moderate|heavy)$")
    cramps_severity: int = Field(default=2, ge=0, le=5)
    pain_notes: str = ""


class SymptomCreateRequest(BaseModel):
    log_date: Optional[date] = None
    symptom_type: str = Field(..., min_length=2, max_length=50)
    custom_label: str = ""
    severity: int = Field(default=3, ge=1, le=5)
    notes: str = ""


class MealPlanCreateRequest(BaseModel):
    day_of_week: str
    meal_slot: str = Field(..., pattern="^(breakfast|lunch|snack|dinner)$")
    dish_name: str = Field(..., min_length=2, max_length=160)
    diet_type: str = Field(default="veg", pattern="^(veg|non_veg)$")
    region_tag: str = "Maharashtrian"
    notes: str = ""


class WorkoutCreateRequest(BaseModel):
    workout_date: Optional[date] = None
    category: str = Field(..., pattern="^(walking|yoga|home_workout|strength)$")
    title: str = Field(..., min_length=2, max_length=140)
    duration_minutes: int = Field(default=30, ge=5, le=240)
    intensity: str = Field(default="gentle", pattern="^(gentle|moderate|vigorous)$")
    notes: str = ""


class JournalCreateRequest(BaseModel):
    entry_date: Optional[date] = None
    mood: str = "calm"
    stress_level: int = Field(default=3, ge=1, le=5)
    sleep_hours: float = Field(default=7.0, ge=0.0, le=24.0)
    title: str = "Daily Reflection"
    content: str = Field(..., min_length=1, max_length=5000)


class GoalCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=160)
    category: str = "lifestyle"
    target_value: str = ""
    current_value: str = ""


class GoalUpdateRequest(BaseModel):
    current_value: Optional[str] = None
    status: Optional[str] = Field(default=None, pattern="^(active|achieved)$")


class ReminderCreateRequest(BaseModel):
    reminder_type: str = Field(..., pattern="^(period|checkin|water|exercise|medicine|appointment)$")
    title: str = Field(..., min_length=2, max_length=160)
    schedule_time: str = "09:00"
    frequency: str = "daily"
    notes: str = ""


class ReminderUpdateRequest(BaseModel):
    is_active: Optional[bool] = None
    schedule_time: Optional[str] = None


class AIChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    language: str = Field(default="en", pattern="^(en|mr|hi)$")
    include_personal_context: bool = True


class DoctorPrepRequest(BaseModel):
    language: str = Field(default="en", pattern="^(en|mr|hi)$")
    visit_reason: str = "Routine PCOS follow-up"


class SupportCreateRequest(BaseModel):
    email: str
    subject: str = Field(..., min_length=3, max_length=180)
    message: str = Field(..., min_length=5, max_length=3000)


class AdminArticleCreateRequest(BaseModel):
    slug: str
    category: str
    title_en: str
    title_mr: str
    title_hi: str
    summary_en: str
    summary_mr: str
    summary_hi: str
    body_en: str
    body_mr: str
    body_hi: str
    is_myth_fact: bool = False
    myth_en: str = ""
    myth_mr: str = ""
    myth_hi: str = ""
    fact_en: str = ""
    fact_mr: str = ""
    fact_hi: str = ""
    reviewed_by: str = "Dr. Priya Deshmukh, MD"
    reviewed_at: str = "2026-11-01"


class AdminFAQCreateRequest(BaseModel):
    category: str = "general"
    question_en: str
    question_mr: str
    question_hi: str
    answer_en: str
    answer_mr: str
    answer_hi: str
    sort_order: int = 10

