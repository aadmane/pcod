from datetime import datetime, date
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(120), nullable=False)
    role = Column(String(20), default="user", nullable=False)  # user | admin
    language = Column(String(10), default="en", nullable=False)  # mr | hi | en
    age_group = Column(String(30), default="18-24")
    is_adult_confirmed = Column(Boolean, default=True, nullable=False)
    consent_health_data = Column(Boolean, default=False, nullable=False)
    consent_ai_context = Column(Boolean, default=True, nullable=False)
    onboarding_completed = Column(Boolean, default=False, nullable=False)
    notify_period = Column(Boolean, default=True, nullable=False)
    notify_checkin = Column(Boolean, default=True, nullable=False)
    notify_water = Column(Boolean, default=True, nullable=False)
    notify_exercise = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    health_profile = relationship("HealthProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")


class HealthProfile(Base):
    __tablename__ = "health_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    age = Column(Integer, nullable=True)
    weight_kg = Column(Float, nullable=True)
    average_cycle_length = Column(Integer, default=30)
    last_period_start = Column(Date, nullable=True)
    dietary_preference = Column(String(30), default="veg")  # veg | non_veg | eggitarian
    activity_level = Column(String(30), default="beginner")  # beginner | moderate | active
    primary_goals = Column(Text, default="Cycle tracking,Symptom relief,Balanced Indian diet")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="health_profile")


class DailyCheckin(Base):
    __tablename__ = "daily_checkins"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    checkin_date = Column(Date, default=date.today, index=True, nullable=False)
    mood_score = Column(Integer, default=3)  # 1-5
    energy_score = Column(Integer, default=3)  # 1-5
    stress_score = Column(Integer, default=3)  # 1-5
    sleep_hours = Column(Float, default=7.0)
    water_glasses = Column(Integer, default=6)
    activity_minutes = Column(Integer, default=20)
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class MenstrualCycle(Base):
    __tablename__ = "menstrual_cycles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=True)
    flow_level = Column(String(20), default="moderate")  # spotting | light | moderate | heavy
    cramps_severity = Column(Integer, default=2)  # 0-5
    pain_notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class SymptomLog(Base):
    __tablename__ = "symptom_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    log_date = Column(Date, default=date.today, index=True, nullable=False)
    symptom_type = Column(String(50), nullable=False)
    custom_label = Column(String(100), default="")
    severity = Column(Integer, default=3)  # 1-5
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class MealPlan(Base):
    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    day_of_week = Column(String(15), nullable=False)  # Monday..Sunday
    meal_slot = Column(String(20), nullable=False)  # breakfast | lunch | snack | dinner
    dish_name = Column(String(160), nullable=False)
    diet_type = Column(String(20), default="veg")  # veg | non_veg
    region_tag = Column(String(40), default="Maharashtrian")
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class WorkoutLog(Base):
    __tablename__ = "workout_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    workout_date = Column(Date, default=date.today, index=True, nullable=False)
    category = Column(String(30), nullable=False)  # walking | yoga | home_workout | strength
    title = Column(String(140), nullable=False)
    duration_minutes = Column(Integer, default=30)
    intensity = Column(String(20), default="gentle")  # gentle | moderate | vigorous
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class JournalEntry(Base):
    __tablename__ = "journal_entries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    entry_date = Column(Date, default=date.today, index=True, nullable=False)
    mood = Column(String(30), default="calm")
    stress_level = Column(Integer, default=3)  # 1-5
    sleep_hours = Column(Float, default=7.0)
    title = Column(String(150), default="Daily Reflection")
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    report_type = Column(String(30), nullable=False)  # hormone | blood | ultrasound | other
    title = Column(String(160), nullable=False)
    report_date = Column(Date, nullable=False)
    observations = Column(Text, default="")
    metrics_json = Column(Text, default="{}")
    file_name = Column(String(255), default="")
    stored_path = Column(String(500), default="")
    mime_type = Column(String(100), default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class HealthGoal(Base):
    __tablename__ = "health_goals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(160), nullable=False)
    category = Column(String(40), default="lifestyle")
    target_value = Column(String(80), default="")
    current_value = Column(String(80), default="")
    status = Column(String(20), default="active")  # active | achieved
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    reminder_type = Column(String(30), nullable=False)  # period | checkin | water | exercise | medicine | appointment
    title = Column(String(160), nullable=False)
    schedule_time = Column(String(40), default="09:00")
    frequency = Column(String(40), default="daily")  # daily | weekly | monthly | once
    is_active = Column(Boolean, default=True, nullable=False)
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class EducationalArticle(Base):
    __tablename__ = "educational_articles"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(120), unique=True, index=True, nullable=False)
    category = Column(String(60), index=True, nullable=False)
    title_en = Column(String(220), nullable=False)
    title_mr = Column(String(220), nullable=False)
    title_hi = Column(String(220), nullable=False)
    summary_en = Column(Text, nullable=False)
    summary_mr = Column(Text, nullable=False)
    summary_hi = Column(Text, nullable=False)
    body_en = Column(Text, nullable=False)
    body_mr = Column(Text, nullable=False)
    body_hi = Column(Text, nullable=False)
    is_myth_fact = Column(Boolean, default=False)
    myth_en = Column(Text, default="")
    myth_mr = Column(Text, default="")
    myth_hi = Column(Text, default="")
    fact_en = Column(Text, default="")
    fact_mr = Column(Text, default="")
    fact_hi = Column(Text, default="")
    reviewed_by = Column(String(120), default="Dr. Priya Deshmukh, MD (OB-GYN Reviewer)")
    reviewed_at = Column(String(30), default="2026-10-15")
    is_published = Column(Boolean, default=True, nullable=False)


class FAQItem(Base):
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(60), default="general")
    question_en = Column(Text, nullable=False)
    question_mr = Column(Text, nullable=False)
    question_hi = Column(Text, nullable=False)
    answer_en = Column(Text, nullable=False)
    answer_mr = Column(Text, nullable=False)
    answer_hi = Column(Text, nullable=False)
    sort_order = Column(Integer, default=1)


class SupportRequest(Base):
    __tablename__ = "support_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    email = Column(String(255), nullable=False)
    subject = Column(String(180), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(30), default="open", nullable=False)  # open | resolved
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(80), nullable=False)
    resource_type = Column(String(60), default="")
    resource_id = Column(String(60), default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

