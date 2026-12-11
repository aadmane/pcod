import os
import sys
import time
from pathlib import Path

os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal
from app.main import health_check, on_startup
from app.models import User
from app.routers import ai_learn_admin, auth_profile, lifestyle_records, trackers
from app.schemas import AIChatRequest, DoctorPrepRequest, LoginRequest, SignupRequest, SymptomCreateRequest
from app.security import require_admin
from fastapi import HTTPException


def run_measured_verification():
    on_startup()
    db = SessionLocal()
    results = []

    def check(name, fn):
        t0 = time.perf_counter()
        try:
            fn()
            ms = round((time.perf_counter() - t0) * 1000, 2)
            results.append((name, "PASS", ms))
        except Exception as exc:
            ms = round((time.perf_counter() - t0) * 1000, 2)
            results.append((name, f"FAIL: {exc}", ms))

    try:
        check("Health check", lambda: _assert(health_check()["free_for_everyone"] is True))
        check("Demo user login (scrypt)", lambda: _assert(bool(auth_profile.login(LoginRequest(email="asha@pcoscare.in", password="AshaCare@2026"), db=db)["access_token"])))

        asha = db.query(User).filter(User.email == "asha@pcoscare.in").first()
        admin = db.query(User).filter(User.email == "admin@pcoscare.in").first()

        check("Dashboard summary", lambda: _assert(trackers.dashboard_summary(user=asha, db=db)["cycle_status"]["logged_cycles_count"] >= 3))
        check("Cycle prediction (>=2 cycles)", lambda: _assert(trackers.list_cycles(user=asha, db=db)["prediction"] is not None))
        check("Symptom log + auto-diet", lambda: _assert(trackers.create_symptom(SymptomCreateRequest(symptom_type="acne", severity=2, notes="Measured test"), user=asha, db=db)["id"] > 0))

        # Multilingual + Safety Guardrail
        check("RAG Response (Marathi)", lambda: _assert(bool(ai_learn_admin.ai_chat(AIChatRequest(message="पाळी अनियमित का होते?", language="mr"), user=asha, db=db)["sources"])))
        check("RAG Response (Hindi)", lambda: _assert(bool(ai_learn_admin.ai_chat(AIChatRequest(message="PCOS में क्या खाना चाहिए?", language="hi"), user=asha, db=db)["sources"])))
        check("Safety Guardrail (Medication query)", lambda: _assert("cannot recommend, prescribe, or change" in ai_learn_admin.ai_chat(AIChatRequest(message="Can you prescribe metformin dosage?", language="en"), user=asha, db=db)["reply"]))

        check("Doctor Visit Prep (MR)", lambda: _assert(len(ai_learn_admin.ai_doctor_prep(DoctorPrepRequest(language="mr", visit_reason="Routine"), user=asha, db=db)["questions_for_doctor"]) == 3))
        check("PDF 1.4 Export (with Age & Weight)", lambda: _assert(
            (pdf := lifestyle_records.download_progress_pdf(user=asha, db=db).body).startswith(b"%PDF-1.4")
            and b"Age:" in pdf and b"Weight:" in pdf
        ))

        check("Nutrition catalog", lambda: _assert(len(lifestyle_records.get_nutrition_catalog()) >= 10))
        check("Fitness plans", lambda: _assert(len(lifestyle_records.get_fitness_plans()) == 4))
        check("Learning articles", lambda: _assert(len(ai_learn_admin.list_articles(db=db)) >= 10))
        check("FAQs", lambda: _assert(len(ai_learn_admin.list_faqs(db=db)) >= 4))
        check("Medical records list", lambda: _assert(len(lifestyle_records.list_records(user=asha, db=db)) >= 1))
        check("Reminders list", lambda: _assert(len(lifestyle_records.list_reminders(user=asha, db=db)) >= 3))

        def check_rbac_block():
            try:
                require_admin(user=asha)
                raise AssertionError("Should block non-admin")
            except HTTPException as exc:
                _assert(exc.status_code == 403)

        check("RBAC block non-admin (403)", check_rbac_block)
        check("Admin anonymized analytics (200)", lambda: _assert("privacy_notice" in ai_learn_admin.admin_analytics(admin=admin, db=db)))

        def check_signup_export_delete():
            auth_profile.signup(
                SignupRequest(
                    email="measured_test@pcoscare.in",
                    password="TestUser@2026",
                    full_name="Meera Measured",
                    language="en",
                    age_group="25-34",
                    is_adult_confirmed=True,
                    consent_health_data=True,
                ),
                db=db,
            )
            u = db.query(User).filter(User.email == "measured_test@pcoscare.in").first()
            _assert(auth_profile.export_personal_data(user=u, db=db)["exported_for"] == "measured_test@pcoscare.in")
            _assert("deleted" in auth_profile.delete_account(user=u, db=db)["message"].lower())

        check("Signup + JSON Export + Delete", check_signup_export_delete)
    finally:
        db.close()

    total = len(results)
    passed = sum(1 for _, st, _ in results if st == "PASS")
    failed = total - passed
    avg_ms = round(sum(ms for _, _, ms in results) / total, 2)
    print(f"TOTAL={total} PASSED={passed} FAILED={failed} AVG_MS={avg_ms}")
    for name, st, ms in results:
        print(f"  [{st}] {name}: {ms} ms")
    assert failed == 0


def _assert(cond):
    if not cond:
        raise AssertionError("Assertion failed")


if __name__ == "__main__":
    run_measured_verification()
