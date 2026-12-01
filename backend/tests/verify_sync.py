import os
import sys
from pathlib import Path

os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal
from app.main import health_check, on_startup
from app.routers import ai_learn_admin, auth_profile, lifestyle_records, trackers
from app.schemas import AIChatRequest, DoctorPrepRequest, LoginRequest, SignupRequest, SymptomCreateRequest
from app.security import require_admin
from fastapi import HTTPException


def run_sync_verification():
    on_startup()
    assert health_check()["free_for_everyone"] is True

    db = SessionLocal()
    try:
        # 1. Login demo user (Asha)
        login_res = auth_profile.login(LoginRequest(email="asha@pcoscare.in", password="AshaCare@2026"), db=db)
        assert login_res["access_token"]
        asha = auth_profile.db_user = None
        from app.models import User
        asha = db.query(User).filter(User.email == "asha@pcoscare.in").first()
        admin = db.query(User).filter(User.email == "admin@pcoscare.in").first()

        # 2. Dashboard, Cycles, Symptoms
        dash = trackers.dashboard_summary(user=asha, db=db)
        assert dash["cycle_status"]["logged_cycles_count"] >= 3

        cycles = trackers.list_cycles(user=asha, db=db)
        assert cycles["prediction"] is not None

        sym = trackers.create_symptom(SymptomCreateRequest(symptom_type="acne", severity=2, notes="Sync test"), user=asha, db=db)
        assert sym["id"] > 0

        # 3. Multilingual RAG AI + Safety Guardrail
        for lang, q in [("mr", "पाळी अनियमित का होते?"), ("hi", "PCOS में क्या खाना चाहिए?"), ("en", "Can you prescribe metformin dosage?")]:
            res = ai_learn_admin.ai_chat(AIChatRequest(message=q, language=lang), user=asha, db=db)
            assert res["disclaimer"] and len(res["sources"]) >= 1

        # 4. Smart Doctor Prep & PDF Report
        prep = ai_learn_admin.ai_doctor_prep(DoctorPrepRequest(language="mr", visit_reason="Routine"), user=asha, db=db)
        assert len(prep["questions_for_doctor"]) == 3

        pdf_resp = lifestyle_records.download_progress_pdf(user=asha, db=db)
        assert pdf_resp.body.startswith(b"%PDF-1.4")

        # 5. Nutrition, Fitness, Learning, Records, Reminders
        assert len(lifestyle_records.get_nutrition_catalog()) >= 10
        assert len(lifestyle_records.get_fitness_plans()) == 4
        assert len(ai_learn_admin.list_articles(db=db)) >= 10
        assert len(ai_learn_admin.list_faqs(db=db)) >= 4
        assert len(lifestyle_records.list_records(user=asha, db=db)) >= 1
        assert len(lifestyle_records.list_reminders(user=asha, db=db)) >= 3

        # 6. RBAC: normal user blocked from admin analytics, admin allowed
        try:
            require_admin(user=asha)
            raise AssertionError("Normal user should not pass require_admin")
        except HTTPException as exc:
            assert exc.status_code == 403

        analytics = ai_learn_admin.admin_analytics(admin=admin, db=db)
        assert "privacy_notice" in analytics

        # 7. Signup + Export + Delete
        su = auth_profile.signup(
            SignupRequest(
                email="sync_test@pcoscare.in",
                password="TestUser@2026",
                full_name="Meera Sync",
                language="en",
                age_group="25-34",
                is_adult_confirmed=True,
                consent_health_data=True,
            ),
            db=db,
        )
        new_user = db.query(User).filter(User.email == "sync_test@pcoscare.in").first()
        exported = auth_profile.export_personal_data(user=new_user, db=db)
        assert exported["exported_for"] == "sync_test@pcoscare.in"
        deleted = auth_profile.delete_account(user=new_user, db=db)
        assert "deleted" in deleted["message"].lower()

        print("ALL BACKEND + DATABASE + AI + PDF + RBAC VERIFICATIONS PASSED!")
    finally:
        db.close()


if __name__ == "__main__":
    run_sync_verification()
