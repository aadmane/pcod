from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import (
    DailyCheckin,
    EducationalArticle,
    FAQItem,
    MedicalRecord,
    MenstrualCycle,
    SupportRequest,
    SymptomLog,
    User,
)
from ..schemas import (
    AIChatRequest,
    AdminArticleCreateRequest,
    AdminFAQCreateRequest,
    DoctorPrepRequest,
    SupportCreateRequest,
)
from ..security import get_current_user, require_admin
from ..services.rag_ai import answer_pcos_question, generate_doctor_prep, summarize_medical_record

router = APIRouter(prefix="/api", tags=["AI, Learning & Admin"])


@router.post("/ai/chat")
def ai_chat(payload: AIChatRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return answer_pcos_question(db, user, payload.message, payload.language, payload.include_personal_context)


@router.post("/ai/doctor-prep")
def ai_doctor_prep(payload: DoctorPrepRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return generate_doctor_prep(db, user, payload.language, payload.visit_reason)


@router.post("/ai/summarize-record/{record_id}")
def ai_summarize_record(record_id: int, language: str = "en", user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(MedicalRecord).filter(MedicalRecord.id == record_id, MedicalRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Medical record not found.")
    return summarize_medical_record(rec, language)


@router.get("/learn/articles")
def list_articles(category: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(EducationalArticle).filter(EducationalArticle.is_published == True)
    if category and category != "all":
        q = q.filter(EducationalArticle.category == category)
    items = q.order_by(EducationalArticle.id.asc()).all()
    return [
        {
            "id": a.id,
            "slug": a.slug,
            "category": a.category,
            "title_en": a.title_en,
            "title_mr": a.title_mr,
            "title_hi": a.title_hi,
            "summary_en": a.summary_en,
            "summary_mr": a.summary_mr,
            "summary_hi": a.summary_hi,
            "body_en": a.body_en,
            "body_mr": a.body_mr,
            "body_hi": a.body_hi,
            "is_myth_fact": a.is_myth_fact,
            "myth_en": a.myth_en,
            "myth_mr": a.myth_mr,
            "myth_hi": a.myth_hi,
            "fact_en": a.fact_en,
            "fact_mr": a.fact_mr,
            "fact_hi": a.fact_hi,
            "reviewed_by": a.reviewed_by,
            "reviewed_at": a.reviewed_at,
        }
        for a in items
    ]


@router.get("/learn/faqs")
def list_faqs(db: Session = Depends(get_db)):
    items = db.query(FAQItem).order_by(FAQItem.sort_order.asc(), FAQItem.id.asc()).all()
    return [
        {
            "id": f.id,
            "category": f.category,
            "question_en": f.question_en,
            "question_mr": f.question_mr,
            "question_hi": f.question_hi,
            "answer_en": f.answer_en,
            "answer_mr": f.answer_mr,
            "answer_hi": f.answer_hi,
        }
        for f in items
    ]


@router.post("/support", status_code=status.HTTP_201_CREATED)
def submit_support(payload: SupportCreateRequest, db: Session = Depends(get_db)):
    req = SupportRequest(email=payload.email.strip(), subject=payload.subject.strip(), message=payload.message.strip())
    db.add(req)
    db.commit()
    db.refresh(req)
    return {"id": req.id, "status": req.status, "message": "Support request received."}


# --- Admin Panel (Strictly aggregated analytics, NO access to private user health records) ---

@router.get("/admin/analytics")
def admin_analytics(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.id)).scalar() or 0
    lang_counts = dict(db.query(User.language, func.count(User.id)).group_by(User.language).all())
    total_checkins = db.query(func.count(DailyCheckin.id)).scalar() or 0
    total_cycles = db.query(func.count(MenstrualCycle.id)).scalar() or 0
    total_symptoms = db.query(func.count(SymptomLog.id)).scalar() or 0
    published_articles = db.query(func.count(EducationalArticle.id)).filter(EducationalArticle.is_published == True).scalar() or 0
    open_support = db.query(func.count(SupportRequest.id)).filter(SupportRequest.status == "open").scalar() or 0

    return {
        "privacy_notice": "Aggregated & anonymized counts only. Private health logs and medical records are never accessible to administrators.",
        "total_registered_users": total_users,
        "users_by_language": lang_counts,
        "total_daily_checkins": total_checkins,
        "total_cycles_logged": total_cycles,
        "total_symptoms_logged": total_symptoms,
        "published_articles": published_articles,
        "open_support_requests": open_support,
    }


@router.get("/admin/articles")
def admin_list_articles(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    items = db.query(EducationalArticle).order_by(EducationalArticle.id.desc()).all()
    return [
        {
            "id": a.id,
            "slug": a.slug,
            "category": a.category,
            "title_en": a.title_en,
            "title_mr": a.title_mr,
            "title_hi": a.title_hi,
            "reviewed_by": a.reviewed_by,
            "reviewed_at": a.reviewed_at,
            "is_published": a.is_published,
        }
        for a in items
    ]


@router.patch("/admin/articles/{article_id}")
def admin_update_article_review(article_id: int, reviewed_at: str, reviewed_by: Optional[str] = None, is_published: Optional[bool] = None, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    art = db.query(EducationalArticle).filter(EducationalArticle.id == article_id).first()
    if not art:
        raise HTTPException(status_code=404, detail="Article not found.")
    art.reviewed_at = reviewed_at
    if reviewed_by is not None:
        art.reviewed_by = reviewed_by
    if is_published is not None:
        art.is_published = is_published
    db.commit()
    return {"id": art.id, "reviewed_at": art.reviewed_at, "is_published": art.is_published}


@router.post("/admin/articles", status_code=status.HTTP_201_CREATED)
def admin_create_article(payload: AdminArticleCreateRequest, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    if db.query(EducationalArticle).filter(EducationalArticle.slug == payload.slug).first():
        raise HTTPException(status_code=409, detail="Article slug already exists.")
    art = EducationalArticle(**payload.model_dump())
    db.add(art)
    db.commit()
    db.refresh(art)
    return {"id": art.id, "slug": art.slug}


@router.post("/admin/faqs", status_code=status.HTTP_201_CREATED)
def admin_create_faq(payload: AdminFAQCreateRequest, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    faq = FAQItem(**payload.model_dump())
    db.add(faq)
    db.commit()
    db.refresh(faq)
    return {"id": faq.id}


@router.get("/admin/support")
def admin_list_support(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    items = db.query(SupportRequest).order_by(SupportRequest.created_at.desc()).all()
    return [
        {"id": s.id, "email": s.email, "subject": s.subject, "message": s.message, "status": s.status, "created_at": str(s.created_at)}
        for s in items
    ]


@router.patch("/admin/support/{support_id}")
def admin_resolve_support(support_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    s = db.query(SupportRequest).filter(SupportRequest.id == support_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Support request not found.")
    s.status = "resolved"
    db.commit()
    return {"status": "resolved"}

