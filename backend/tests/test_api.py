import os
import sys
from pathlib import Path

os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from app.main import app


def run_tests():
    with TestClient(app) as client:
        # 1. Health check & Landing page
        r = client.get("/api/health")
        assert r.status_code == 200
        assert r.json()["free_for_everyone"] is True

        r = client.get("/")
        assert r.status_code == 200
        assert "PCOS CARE+ AI" in r.text

        # 2. Demo user login
        r = client.post("/api/auth/login", json={"email": "asha@pcoscare.in", "password": "AshaCare@2026"})
        assert r.status_code == 200
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3. Dashboard, Cycles, Symptoms
        r = client.get("/api/dashboard/summary", headers=headers)
        assert r.status_code == 200
        assert r.json()["cycle_status"]["logged_cycles_count"] >= 3

        r = client.get("/api/cycles", headers=headers)
        assert r.status_code == 200
        assert r.json()["prediction"] is not None

        r = client.post("/api/symptoms", headers=headers, json={"symptom_type": "acne", "severity": 2, "notes": "Test"})
        assert r.status_code == 201

        # 4. Multilingual AI Assistant (Marathi, Hindi, English) + Safety Guardrail
        for lang, q in [("mr", "पाळी अनियमित का होते?"), ("hi", "PCOS में क्या खाना चाहिए?"), ("en", "Can you prescribe metformin dosage?")]:
            r = client.post("/api/ai/chat", headers=headers, json={"message": q, "language": lang, "include_personal_context": True})
            assert r.status_code == 200
            data = r.json()
            assert data["disclaimer"]
            assert len(data["sources"]) >= 1

        # 5. Smart Doctor Prep & PDF Report
        r = client.post("/api/ai/doctor-prep", headers=headers, json={"language": "mr", "visit_reason": "Routine"})
        assert r.status_code == 200
        assert len(r.json()["questions_for_doctor"]) == 3

        r = client.get("/api/progress/report.pdf", headers=headers)
        assert r.status_code == 200
        assert r.content.startswith(b"%PDF-1.4")

        # 6. Nutrition, Fitness, Wellness, Records, Reminders, Learning
        assert client.get("/api/nutrition/catalog").status_code == 200
        assert client.get("/api/fitness/plans").status_code == 200
        assert client.get("/api/learn/articles").status_code == 200
        assert client.get("/api/learn/faqs").status_code == 200
        assert client.get("/api/records", headers=headers).status_code == 200
        assert client.get("/api/reminders", headers=headers).status_code == 200

        # 7. RBAC: Normal user cannot access Admin analytics
        r = client.get("/api/admin/analytics", headers=headers)
        assert r.status_code == 403

        # 8. Admin login & anonymized analytics
        r = client.post("/api/auth/login", json={"email": "admin@pcoscare.in", "password": "AdminCare@2026"})
        assert r.status_code == 200
        admin_headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
        r = client.get("/api/admin/analytics", headers=admin_headers)
        assert r.status_code == 200
        assert "privacy_notice" in r.json()

        # 9. Signup + Export + Delete account flow
        r = client.post("/api/auth/signup", json={
            "email": "testuser@pcoscare.in",
            "password": "TestUser@2026",
            "full_name": "Meera Test",
            "language": "en",
            "age_group": "25-34",
            "is_adult_confirmed": True,
            "consent_health_data": True,
        })
        assert r.status_code == 201
        u_headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
        assert client.get("/api/profile/export", headers=u_headers).status_code == 200
        assert client.delete("/api/profile", headers=u_headers).status_code == 200

    print("ALL PCOS CARE+ AI END-TO-END TESTS PASSED!")


if __name__ == "__main__":
    run_tests()
