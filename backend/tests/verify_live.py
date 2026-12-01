import os
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT", "1")
import httpx

BACKEND_DIR = Path(__file__).resolve().parent.parent


def main():
    env = os.environ.copy()
    env["DISABLE_SQLALCHEMY_CEXT"] = "1"
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8011"],
        cwd=str(BACKEND_DIR),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        client = httpx.Client(trust_env=False, timeout=2.0)
        r = None
        for _ in range(30):
            try:
                r = client.get("http://127.0.0.1:8011/api/health")
                if r.status_code == 200:
                    break
            except Exception:
                time.sleep(0.4)
        if r is None or r.status_code != 200:
            proc.terminate()
            out, err = proc.communicate(timeout=3)
            print("STDOUT:", out.decode(errors="replace"))
            print("STDERR:", err.decode(errors="replace"))
            raise AssertionError("Server did not become healthy")
        assert r.json()["free_for_everyone"] is True
        assert client.get("http://127.0.0.1:8011/").status_code == 200

        login = client.post("http://127.0.0.1:8011/api/auth/login", json={"email": "asha@pcoscare.in", "password": "AshaCare@2026"})
        assert login.status_code == 200
        h = {"Authorization": f"Bearer {login.json()['access_token']}"}

        assert client.get("http://127.0.0.1:8011/api/dashboard/summary", headers=h).status_code == 200
        assert client.get("http://127.0.0.1:8011/api/cycles", headers=h).json()["prediction"] is not None
        assert client.post("http://127.0.0.1:8011/api/symptoms", headers=h, json={"symptom_type": "acne", "severity": 2, "notes": "Test"}).status_code == 201

        for lang, q in [("mr", "पाळी अनियमित का होते?"), ("hi", "PCOS में क्या खाना चाहिए?"), ("en", "Can you prescribe metformin dosage?")]:
            ai = client.post("http://127.0.0.1:8011/api/ai/chat", headers=h, json={"message": q, "language": lang})
            assert ai.status_code == 200 and ai.json()["disclaimer"] and len(ai.json()["sources"]) >= 1

        prep = client.post("http://127.0.0.1:8011/api/ai/doctor-prep", headers=h, json={"language": "mr", "visit_reason": "Routine"})
        assert prep.status_code == 200 and len(prep.json()["questions_for_doctor"]) == 3

        pdf = client.get("http://127.0.0.1:8011/api/progress/report.pdf", headers=h)
        assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF-1.4")

        assert client.get("http://127.0.0.1:8011/api/nutrition/catalog").status_code == 200
        assert client.get("http://127.0.0.1:8011/api/fitness/plans").status_code == 200
        assert client.get("http://127.0.0.1:8011/api/learn/articles").status_code == 200
        assert client.get("http://127.0.0.1:8011/api/learn/faqs").status_code == 200
        assert client.get("http://127.0.0.1:8011/api/records", headers=h).status_code == 200
        assert client.get("http://127.0.0.1:8011/api/reminders", headers=h).status_code == 200

        # RBAC check
        assert client.get("http://127.0.0.1:8011/api/admin/analytics", headers=h).status_code == 403
        adm = client.post("http://127.0.0.1:8011/api/auth/login", json={"email": "admin@pcoscare.in", "password": "AdminCare@2026"})
        assert adm.status_code == 200
        ah = {"Authorization": f"Bearer {adm.json()['access_token']}"}
        assert client.get("http://127.0.0.1:8011/api/admin/analytics", headers=ah).status_code == 200

        # Signup + Export + Delete
        su = client.post("http://127.0.0.1:8011/api/auth/signup", json={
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
        assert client.get("http://127.0.0.1:8011/api/profile/export", headers=uh).status_code == 200
        assert client.delete("http://127.0.0.1:8011/api/profile", headers=uh).status_code == 200

        print("LIVE SERVER + ALL ENDPOINTS VERIFIED OK!")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    main()
