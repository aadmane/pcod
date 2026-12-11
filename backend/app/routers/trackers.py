from datetime import date, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import (
    DailyCheckin,
    EducationalArticle,
    JournalEntry,
    MealPlan,
    MenstrualCycle,
    Reminder,
    SymptomLog,
    User,
    WorkoutLog,
)
from ..schemas import (
    CheckinCreateRequest,
    CycleCreateRequest,
    JournalCreateRequest,
    SymptomCreateRequest,
)
from ..security import get_current_user, log_audit

router = APIRouter(prefix="/api", tags=["Trackers & Dashboard"])


@router.get("/dashboard/summary")
def dashboard_summary(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today = date.today()
    latest_checkin = (
        db.query(DailyCheckin)
        .filter(DailyCheckin.user_id == user.id)
        .order_by(DailyCheckin.checkin_date.desc(), DailyCheckin.id.desc())
        .first()
    )
    cycles = (
        db.query(MenstrualCycle)
        .filter(MenstrualCycle.user_id == user.id)
        .order_by(MenstrualCycle.start_date.desc())
        .limit(6)
        .all()
    )
    recent_symptoms = (
        db.query(SymptomLog)
        .filter(SymptomLog.user_id == user.id)
        .order_by(SymptomLog.log_date.desc(), SymptomLog.id.desc())
        .limit(5)
        .all()
    )
    reminders = (
        db.query(Reminder)
        .filter(Reminder.user_id == user.id, Reminder.is_active == True)
        .order_by(Reminder.schedule_time.asc())
        .limit(4)
        .all()
    )
    recent_workouts = (
        db.query(WorkoutLog)
        .filter(WorkoutLog.user_id == user.id, WorkoutLog.workout_date >= today - timedelta(days=7))
        .all()
    )
    weekly_checkins = (
        db.query(DailyCheckin)
        .filter(DailyCheckin.user_id == user.id, DailyCheckin.checkin_date >= today - timedelta(days=7))
        .count()
    )
    articles = db.query(EducationalArticle).filter(EducationalArticle.is_published == True).limit(3).all()

    cycle_day = None
    last_period_date = None
    if cycles:
        last_period_date = str(cycles[0].start_date)
        cycle_day = (today - cycles[0].start_date).days + 1

    return {
        "today": str(today),
        "cycle_status": {
            "cycle_day": cycle_day,
            "last_period_start": last_period_date,
            "logged_cycles_count": len(cycles),
        },
        "latest_checkin": {
            "date": str(latest_checkin.checkin_date),
            "mood_score": latest_checkin.mood_score,
            "energy_score": latest_checkin.energy_score,
            "stress_score": latest_checkin.stress_score,
            "sleep_hours": latest_checkin.sleep_hours,
            "water_glasses": latest_checkin.water_glasses,
            "activity_minutes": latest_checkin.activity_minutes,
        }
        if latest_checkin
        else None,
        "weekly_activity_minutes": sum(w.duration_minutes for w in recent_workouts),
        "weekly_checkins_count": min(weekly_checkins, 7),
        "recent_symptoms": [
            {
                "id": s.id,
                "date": str(s.log_date),
                "symptom_type": s.symptom_type,
                "custom_label": s.custom_label,
                "severity": s.severity,
            }
            for s in recent_symptoms
        ],
        "upcoming_reminders": [
            {
                "id": r.id,
                "type": r.reminder_type,
                "title": r.title,
                "time": r.schedule_time,
                "frequency": r.frequency,
            }
            for r in reminders
        ],
        "recommended_articles": [
            {
                "slug": a.slug,
                "category": a.category,
                "title_en": a.title_en,
                "title_mr": a.title_mr,
                "title_hi": a.title_hi,
                "summary_en": a.summary_en,
                "summary_mr": a.summary_mr,
                "summary_hi": a.summary_hi,
            }
            for a in articles
        ],
    }


@router.get("/checkins")
def list_checkins(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(DailyCheckin)
        .filter(DailyCheckin.user_id == user.id)
        .order_by(DailyCheckin.checkin_date.desc(), DailyCheckin.id.desc())
        .limit(30)
        .all()
    )
    return [
        {
            "id": c.id,
            "checkin_date": str(c.checkin_date),
            "mood_score": c.mood_score,
            "energy_score": c.energy_score,
            "stress_score": c.stress_score,
            "sleep_hours": c.sleep_hours,
            "water_glasses": c.water_glasses,
            "activity_minutes": c.activity_minutes,
            "notes": c.notes,
        }
        for c in items
    ]


@router.post("/checkins", status_code=status.HTTP_201_CREATED)
def create_checkin(payload: CheckinCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = DailyCheckin(
        user_id=user.id,
        checkin_date=payload.checkin_date or date.today(),
        mood_score=payload.mood_score,
        energy_score=payload.energy_score,
        stress_score=payload.stress_score,
        sleep_hours=payload.sleep_hours,
        water_glasses=payload.water_glasses,
        activity_minutes=payload.activity_minutes,
        notes=payload.notes.strip(),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {"id": entry.id, "checkin_date": str(entry.checkin_date)}


@router.get("/cycles")
def list_cycles(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cycles = (
        db.query(MenstrualCycle)
        .filter(MenstrualCycle.user_id == user.id)
        .order_by(MenstrualCycle.start_date.desc())
        .all()
    )
    result = []
    lengths = []
    for idx, c in enumerate(cycles):
        cycle_len = None
        if idx + 1 < len(cycles):
            diff = (c.start_date - cycles[idx + 1].start_date).days
            if 15 <= diff <= 120:
                cycle_len = diff
                lengths.append(diff)
        result.append(
            {
                "id": c.id,
                "start_date": str(c.start_date),
                "end_date": str(c.end_date) if c.end_date else None,
                "flow_level": c.flow_level,
                "cramps_severity": c.cramps_severity,
                "pain_notes": c.pain_notes,
                "cycle_length_days": cycle_len,
            }
        )

    prediction = None
    if len(cycles) >= 2 and lengths:
        avg_len = round(sum(lengths) / len(lengths))
        est_next = cycles[0].start_date + timedelta(days=avg_len)
        prediction = {
            "average_cycle_length": avg_len,
            "estimated_next_start": str(est_next),
            "window_start": str(est_next - timedelta(days=3)),
            "window_end": str(est_next + timedelta(days=3)),
            "disclaimer": "Estimate only based on your past logs — not a medical conclusion. PCOS cycles can vary.",
        }

    return {"cycles": result, "prediction": prediction}


@router.post("/cycles", status_code=status.HTTP_201_CREATED)
def create_cycle(payload: CycleCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    end_dt = payload.end_date or (payload.start_date + timedelta(days=4))
    if end_dt < payload.start_date:
        raise HTTPException(status_code=400, detail="End date cannot be earlier than start date.")
    c = MenstrualCycle(
        user_id=user.id,
        start_date=payload.start_date,
        end_date=end_dt,
        flow_level=payload.flow_level,
        cramps_severity=payload.cramps_severity,
        pain_notes=payload.pain_notes.strip(),
    )
    db.add(c)
    db.commit()
    db.refresh(c)
    log_audit(db, user.id, "cycle_logged", "menstrual_cycle", str(c.id))
    return {"id": c.id, "start_date": str(c.start_date)}


@router.delete("/cycles/{cycle_id}")
def delete_cycle(cycle_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(MenstrualCycle).filter(MenstrualCycle.id == cycle_id, MenstrualCycle.user_id == user.id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Cycle log not found.")
    db.delete(c)
    db.commit()
    return {"deleted": True}


@router.get("/symptoms")
def list_symptoms(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(SymptomLog)
        .filter(SymptomLog.user_id == user.id)
        .order_by(SymptomLog.log_date.desc(), SymptomLog.id.desc())
        .limit(60)
        .all()
    )
    return [
        {
            "id": s.id,
            "log_date": str(s.log_date),
            "symptom_type": s.symptom_type,
            "custom_label": s.custom_label,
            "severity": s.severity,
            "notes": s.notes,
        }
        for s in items
    ]


@router.post("/symptoms", status_code=status.HTTP_201_CREATED)
def create_symptom(payload: SymptomCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from .lifestyle_records import SYMPTOM_DIET_MAP

    s = SymptomLog(
        user_id=user.id,
        log_date=payload.log_date or date.today(),
        symptom_type=payload.symptom_type,
        custom_label=payload.custom_label.strip(),
        severity=payload.severity,
        notes=payload.notes.strip(),
    )
    db.add(s)

    diet_info = SYMPTOM_DIET_MAP.get(payload.symptom_type, SYMPTOM_DIET_MAP["other"])
    meal = diet_info["meal"]
    dish_name = meal["dish_mr"]
    existing_meal = (
        db.query(MealPlan)
        .filter(MealPlan.user_id == user.id, MealPlan.dish_name == dish_name)
        .first()
    )
    if not existing_meal:
        db.add(
            MealPlan(
                user_id=user.id,
                day_of_week="आजचा आहार",
                meal_slot=meal["slot"],
                dish_name=dish_name,
                diet_type=user.health_profile.dietary_preference if user.health_profile else "veg",
                region_tag="Maharashtrian",
                notes=f"लक्षणावरून सुचवलेला: {payload.custom_label.strip() or diet_info['symptom_mr']}",
            )
        )

    db.commit()
    db.refresh(s)
    return {"id": s.id, "log_date": str(s.log_date), "suggested_dish": dish_name}


@router.delete("/symptoms/{symptom_id}")
def delete_symptom(symptom_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(SymptomLog).filter(SymptomLog.id == symptom_id, SymptomLog.user_id == user.id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Symptom log not found.")
    db.delete(s)
    db.commit()
    return {"deleted": True}


@router.get("/wellness/journal")
def list_journal(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(JournalEntry)
        .filter(JournalEntry.user_id == user.id)
        .order_by(JournalEntry.entry_date.desc(), JournalEntry.id.desc())
        .limit(30)
        .all()
    )
    return [
        {
            "id": j.id,
            "entry_date": str(j.entry_date),
            "mood": j.mood,
            "stress_level": j.stress_level,
            "sleep_hours": j.sleep_hours,
            "title": j.title,
            "content": j.content,
        }
        for j in items
    ]


@router.post("/wellness/journal", status_code=status.HTTP_201_CREATED)
def create_journal(payload: JournalCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    j = JournalEntry(
        user_id=user.id,
        entry_date=payload.entry_date or date.today(),
        mood=payload.mood,
        stress_level=payload.stress_level,
        sleep_hours=payload.sleep_hours,
        title=payload.title.strip() or "Daily Reflection",
        content=payload.content.strip(),
    )
    db.add(j)
    db.commit()
    db.refresh(j)
    return {"id": j.id, "entry_date": str(j.entry_date)}

