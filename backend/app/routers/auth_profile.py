from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import (
    DailyCheckin,
    HealthGoal,
    HealthProfile,
    JournalEntry,
    MealPlan,
    MedicalRecord,
    MenstrualCycle,
    Reminder,
    SymptomLog,
    User,
    WorkoutLog,
)
from ..schemas import (
    ConsentUpdateRequest,
    ForgotPasswordRequest,
    LoginRequest,
    ProfileUpdateRequest,
    ResetPasswordRequest,
    SignupRequest,
)
from ..security import (
    create_access_token,
    create_reset_token,
    get_current_user,
    hash_password,
    log_audit,
    verify_password,
    verify_reset_token,
)

router = APIRouter(prefix="/api", tags=["Auth & Profile"])


def _serialize_user(user: User) -> dict:
    hp = user.health_profile
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "language": user.language,
        "age_group": user.age_group,
        "is_adult_confirmed": user.is_adult_confirmed,
        "consent_health_data": user.consent_health_data,
        "consent_ai_context": user.consent_ai_context,
        "onboarding_completed": user.onboarding_completed,
        "notify_period": user.notify_period,
        "notify_checkin": user.notify_checkin,
        "notify_water": user.notify_water,
        "notify_exercise": user.notify_exercise,
        "health_profile": {
            "age": hp.age if hp else None,
            "weight_kg": hp.weight_kg if hp else None,
            "average_cycle_length": hp.average_cycle_length if hp else 30,
            "last_period_start": str(hp.last_period_start) if (hp and hp.last_period_start) else None,
            "dietary_preference": hp.dietary_preference if hp else "veg",
            "activity_level": hp.activity_level if hp else "beginner",
            "primary_goals": hp.primary_goals if hp else "",
        },
    }


@router.post("/auth/signup", status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    if not payload.is_adult_confirmed:
        raise HTTPException(status_code=400, detail="PCOS CARE+ AI is currently designed for adult users aged 18+.")
    if not payload.consent_health_data:
        raise HTTPException(status_code=400, detail="Explicit health-data consent is required to create an account.")

    email_norm = payload.email.strip().lower()
    if db.query(User).filter(User.email == email_norm).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    user = User(
        email=email_norm,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        role="user",
        language=payload.language,
        age_group=payload.age_group,
        is_adult_confirmed=payload.is_adult_confirmed,
        consent_health_data=payload.consent_health_data,
        consent_ai_context=True,
        onboarding_completed=False,
    )
    db.add(user)
    db.flush()
    db.add(HealthProfile(user_id=user.id))
    db.commit()
    db.refresh(user)
    log_audit(db, user.id, "signup", "user", str(user.id))

    token = create_access_token(user.id, user.role)
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(user)}


@router.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email_norm = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email_norm).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    log_audit(db, user.id, "login", "user", str(user.id))
    token = create_access_token(user.id, user.role)
    return {"access_token": token, "token_type": "bearer", "user": _serialize_user(user)}


@router.post("/auth/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    email_norm = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email_norm).first()
    # In local/dev mode, return a short-lived signed reset token so the flow is testable end-to-end.
    reset_token = create_reset_token(email_norm) if user else None
    return {
        "message": "If an account exists for that email, a password reset link/token has been generated.",
        "demo_reset_token": reset_token,
    }


@router.post("/auth/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    email = verify_reset_token(payload.token)
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Account not found.")
    user.password_hash = hash_password(payload.new_password)
    db.commit()
    log_audit(db, user.id, "password_reset", "user", str(user.id))
    return {"message": "Password updated successfully. You can now log in."}


@router.get("/auth/me")
def get_me(user: User = Depends(get_current_user)):
    return {"user": _serialize_user(user)}


@router.put("/profile")
def update_profile(payload: ProfileUpdateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.language is not None:
        user.language = payload.language
    if payload.age_group is not None:
        user.age_group = payload.age_group
    if payload.onboarding_completed is not None:
        user.onboarding_completed = payload.onboarding_completed
    if payload.notify_period is not None:
        user.notify_period = payload.notify_period
    if payload.notify_checkin is not None:
        user.notify_checkin = payload.notify_checkin
    if payload.notify_water is not None:
        user.notify_water = payload.notify_water
    if payload.notify_exercise is not None:
        user.notify_exercise = payload.notify_exercise

    hp = user.health_profile
    if not hp:
        hp = HealthProfile(user_id=user.id)
        db.add(hp)

    if payload.age is not None:
        hp.age = payload.age
    if payload.weight_kg is not None:
        hp.weight_kg = payload.weight_kg
    if payload.average_cycle_length is not None:
        hp.average_cycle_length = payload.average_cycle_length
    if payload.last_period_start is not None:
        hp.last_period_start = payload.last_period_start
    if payload.dietary_preference is not None:
        hp.dietary_preference = payload.dietary_preference
    if payload.activity_level is not None:
        hp.activity_level = payload.activity_level
    if payload.primary_goals is not None:
        hp.primary_goals = payload.primary_goals

    db.commit()
    db.refresh(user)
    log_audit(db, user.id, "profile_update", "user", str(user.id))
    return {"user": _serialize_user(user)}


@router.put("/profile/consent")
def update_consent(payload: ConsentUpdateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.consent_health_data = payload.consent_health_data
    user.consent_ai_context = payload.consent_ai_context
    db.commit()
    log_audit(db, user.id, "consent_update", "user", str(user.id))
    return {"user": _serialize_user(user)}


@router.get("/profile/export")
def export_personal_data(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    log_audit(db, user.id, "data_export", "user", str(user.id))
    return {
        "exported_for": user.email,
        "profile": _serialize_user(user),
        "daily_checkins": [
            {"date": str(c.checkin_date), "mood": c.mood_score, "energy": c.energy_score, "stress": c.stress_score, "sleep_hours": c.sleep_hours, "water_glasses": c.water_glasses, "activity_minutes": c.activity_minutes, "notes": c.notes}
            for c in db.query(DailyCheckin).filter(DailyCheckin.user_id == user.id).all()
        ],
        "menstrual_cycles": [
            {"start_date": str(c.start_date), "end_date": str(c.end_date) if c.end_date else None, "flow_level": c.flow_level, "cramps_severity": c.cramps_severity, "pain_notes": c.pain_notes}
            for c in db.query(MenstrualCycle).filter(MenstrualCycle.user_id == user.id).all()
        ],
        "symptoms": [
            {"date": str(s.log_date), "type": s.symptom_type, "custom_label": s.custom_label, "severity": s.severity, "notes": s.notes}
            for s in db.query(SymptomLog).filter(SymptomLog.user_id == user.id).all()
        ],
        "meal_plans": [
            {"day": m.day_of_week, "slot": m.meal_slot, "dish": m.dish_name, "diet_type": m.diet_type}
            for m in db.query(MealPlan).filter(MealPlan.user_id == user.id).all()
        ],
        "workouts": [
            {"date": str(w.workout_date), "category": w.category, "title": w.title, "duration_minutes": w.duration_minutes}
            for w in db.query(WorkoutLog).filter(WorkoutLog.user_id == user.id).all()
        ],
        "journal_entries": [
            {"date": str(j.entry_date), "mood": j.mood, "stress_level": j.stress_level, "sleep_hours": j.sleep_hours, "title": j.title, "content": j.content}
            for j in db.query(JournalEntry).filter(JournalEntry.user_id == user.id).all()
        ],
        "medical_records_metadata": [
            {"date": str(r.report_date), "type": r.report_type, "title": r.title, "observations": r.observations}
            for r in db.query(MedicalRecord).filter(MedicalRecord.user_id == user.id).all()
        ],
        "goals": [
            {"title": g.title, "category": g.category, "target": g.target_value, "current": g.current_value, "status": g.status}
            for g in db.query(HealthGoal).filter(HealthGoal.user_id == user.id).all()
        ],
        "reminders": [
            {"type": r.reminder_type, "title": r.title, "time": r.schedule_time, "frequency": r.frequency, "active": r.is_active}
            for r in db.query(Reminder).filter(Reminder.user_id == user.id).all()
        ],
    }


@router.delete("/profile")
def delete_account(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    uid = user.id
    db.delete(user)
    db.commit()
    log_audit(db, None, "account_deleted", "user", str(uid))
    return {"message": "Your account and all associated personal health data have been permanently deleted."}

