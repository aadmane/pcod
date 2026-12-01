import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import httpx
from app.main import app, on_startup


async def run_all():
    print("Starting DB...", flush=True)
    on_startup()
    print("DB ready, starting HTTPX...", flush=True)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        r = await client.get("/api/health")
        print("Health:", r.status_code, flush=True)
        assert r.status_code == 200 and r.json()["free_for_everyone"] is True

        r = await client.get("/")
        assert r.status_code == 200 and "PCOS CARE+ AI" in r.text

        login = await client.post("/api/auth/login", json={"email": "asha@pcoscare.in", "password": "AshaCare@2026"})
        assert login.status_code == 200
        h = {"Authorization": f"Bearer {login.json()['access_token']}"}

        assert (await client.get("/api/dashboard/summary", headers=h)).status_code == 200
        cycles_res = await client.get("/api/cycles", headers=h)
        assert cycles_res.status_code == 200 and cycles_res.json()["prediction"] is not None

        assert (await client.post("/api/symptoms", headers=h, json={"symptom_type": "acne", "severity": 2, "notes": "Test"})).status_code == 201

        for lang, q in [("mr", "पाळी अनियमित का होते?"), ("hi", "PCOS में क्या खाना चाहिए?"), ("en", "Can you prescribe metformin dosage?")]:
            ai = await client.post("/api/ai/chat", headers=h, json={"message": q, "language": lang})
            assert ai.status_code == 200 and ai.json()["disclaimer"] and len(ai.json()["sources"]) >= 1

        prep = await client.post("/api/ai/doctor-prep", headers=h, json={"language": "mr", "visit_reason": "Routine"})
        assert prep.status_code == 200 and len(prep.json()["questions_for_doctor"]) == 3

        pdf = await client.get("/api/progress/report.pdf", headers=h)
        assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF-1.4")

        assert (await client.get("/api/nutrition/catalog")).status_code == 200
        assert (await client.get("/api/fitness/plans")).status_code == 200
        assert (await client.get("/api/learn/articles")).status_code == 200
        assert (await client.get("/api/learn/faqs")).status_code == 200
        assert (await client.get("/api/records", headers=h)).status_code == 200
        assert (await client.get("/api/reminders", headers=h)).status_code == 200

        # RBAC check
        assert (await client.get("/api/admin/analytics", headers=h)).status_code == 403
        adm = await client.post("/api/auth/login", json={"email": "admin@pcoscare.in", "password": "AdminCare@2026"})
        assert adm.status_code == 200
        ah = {"Authorization": f"Bearer {adm.json()['access_token']}"}
        assert (await client.get("/api/admin/analytics", headers=ah)).status_code == 200

        # Signup + Export + Delete
        su = await client.post("/api/auth/signup", json={
            "email": "testuser@pcoscare.in",
            "password": "TestUser@2026",
            "full_name": "Meera Test",
            "language": "en",
            "age_group": "25-34",
            "is_adult_confirmed": True,
            "consent_health_data": True,
        })
        assert su.status_code == 201
        uh = {"Authorization": f"Bearer {su.json()['access_token']}"}
        assert (await client.get("/api/profile/export", headers=uh)).status_code == 200
        assert (await client.delete("/api/profile", headers=uh)).status_code == 200

    print("ALL ASGI + DATABASE + ENDPOINT TESTS PASSED!")


if __name__ == "__main__":
    asyncio.run(run_all())
