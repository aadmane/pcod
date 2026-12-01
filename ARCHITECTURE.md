# PCOS CARE+ AI — Architecture, Sitemap, Schema & Development Plan

**Mission:** A 100% free, privacy-first, multilingual (Marathi, Hindi, English) digital health companion for women aged 18+ managing PCOS.

---

## 1. Complete Sitemap

| Route / View | Access | Purpose |
|---|---|---|
| `/` (Landing) | Public | Hero, "100% Free for Everyone" pledge, What is PCOS, Key Features, How It Works, Why PCOS CARE+ AI, FAQ, Language Switcher (MR/HI/EN), Login / Sign Up |
| `/auth/login` | Public | Email & password login, Forgot/Reset Password flow |
| `/auth/signup` | Public | Registration (18+ confirmation, explicit health-data consent, privacy policy agreement) |
| `/onboarding` | Authenticated | 3-step profile setup (age group, language preference, cycle baseline, primary goals) |
| `/dashboard` | Authenticated | Today's health overview, cycle status, daily check-in, mood/energy/sleep/activity, reminders, personalized learning |
| `/cycles` | Authenticated | Period & Menstrual Cycle Tracker (start/end, flow, cramps, calendar view, history, conditional estimate with disclaimer) |
| `/symptoms` | Authenticated | PCOS Symptom Tracker (10+ symptoms + custom, severity 1–5, trend charts, timeline) |
| `/assistant` | Authenticated | Marathi-first AI PCOS Assistant (RAG over verified medical KB, personal context, report summary, Smart Doctor Prep) |
| `/nutrition` | Authenticated | Indian & Maharashtrian Diet Planner (veg/non-veg, weekly planner, affordable meals, grocery list, hydration tracker) |
| `/fitness` | Authenticated | Fitness & Exercise Planner (walking, yoga, home workouts, strength, beginner plans, workout log & weekly chart) |
| `/wellness` | Authenticated | Mental Wellness (mood, stress, sleep tracker, personal journal, interactive breathing & relaxation exercises) |
| `/records` | Authenticated | Medical Reports & Health Records (private upload, hormone/blood/ultrasound tags, observation comparison, download) |
| `/progress` | Authenticated | Personal Health Progress & Timeline (unified timeline, health goals, monthly summary, Doctor Visit Summary PDF/Print) |
| `/learn` | Authenticated / Public | PCOS Learning Center (10 evidence-based categories, Myths vs Facts, doctor review dates, FAQs) |
| `/reminders` | Authenticated | Reminders & Notifications (period, check-in, water, exercise, user's existing medicine schedule, doctor appointments) |
| `/settings` | Authenticated | Profile, health profile, language, notifications, consent management, export all data (JSON), delete account |
| `/admin` | Admin Role | Manage educational articles, FAQs, translations, support requests, review dates, anonymized aggregated analytics (no private records) |
| `/legal/privacy` & `/legal/terms` | Public | Privacy Policy (DPDP-aligned) and Terms of Use |

---

## 2. UI Structure & Design System

- **Palette:**
  - Primary: `#7656C8` (Calm Lavender-Violet)
  - Secondary: `#D9C7FA` (Soft Lavender)
  - Background: `#FAF9FC` (Warm Off-White)
  - Surface: `#FFFFFF` (Crisp Card Surface)
  - Accent: `#2C9C8A` (Clinical Teal)
  - Text: `#252238` (Deep Slate-Indigo)
- **Typography:** `Inter` (Latin) + `Noto Sans Devanagari` (Marathi & Hindi)
- **Layout Shell:**
  - **Public View:** Sticky top bar (Logo, Language Selector `मराठी | हिंदी | English`, Learn, FAQ, Login, Sign Up Free).
  - **Authenticated App Shell:**
    - Responsive collapsible left sidebar (Desktop) / bottom + drawer navigation (Mobile)
    - Top utility bar: Page title, Quick Daily Check-in trigger, Language Selector, Hydration quick-log, User menu
    - Persistent calm medical disclaimer footer on health/AI views.

---

## 3. Database Schema (PostgreSQL-Compatible SQLAlchemy)

1. **`users`**: `id`, `email` (unique), `password_hash`, `full_name`, `role` (`user`|`admin`), `language` (`en`|`mr`|`hi`), `age_group`, `is_adult_confirmed`, `consent_health_data`, `consent_ai_context`, `onboarding_completed`, `created_at`
2. **`health_profiles`**: `id`, `user_id` (FK), `average_cycle_length`, `last_period_start`, `dietary_preference`, `activity_level`, `health_goals_json`, `updated_at`
3. **`daily_checkins`**: `id`, `user_id` (FK), `checkin_date`, `mood_score` (1-5), `energy_score` (1-5), `stress_score` (1-5), `sleep_hours`, `water_glasses`, `activity_minutes`, `notes`, `created_at`
4. **`menstrual_cycles`**: `id`, `user_id` (FK), `start_date`, `end_date`, `flow_level` (`light`|`moderate`|`heavy`|`spotting`), `cramps_severity` (0-5), `pain_notes`, `created_at`
5. **`symptom_logs`**: `id`, `user_id` (FK), `log_date`, `symptom_type`, `custom_label`, `severity` (1-5), `notes`, `created_at`
6. **`meal_plans`**: `id`, `user_id` (FK), `day_of_week`, `meal_slot` (`breakfast`|`lunch`|`snack`|`dinner`), `dish_name`, `diet_type` (`veg`|`non_veg`), `region_tag`, `calories_approx`, `notes`
7. **`workout_logs`**: `id`, `user_id` (FK), `workout_date`, `category` (`walking`|`yoga`|`home_workout`|`strength`), `title`, `duration_minutes`, `intensity`, `notes`, `created_at`
8. **`journal_entries`**: `id`, `user_id` (FK), `entry_date`, `mood`, `stress_level`, `sleep_hours`, `title`, `content`, `created_at`
9. **`medical_records`**: `id`, `user_id` (FK), `report_type` (`hormone`|`blood`|`ultrasound`|`other`), `title`, `report_date`, `observations`, `metrics_json`, `file_name`, `stored_path`, `mime_type`, `created_at`
10. **`health_goals`**: `id`, `user_id` (FK), `title`, `category`, `target_value`, `current_value`, `status`, `created_at`
11. **`reminders`**: `id`, `user_id` (FK), `reminder_type` (`period`|`checkin`|`water`|`exercise`|`medicine`|`appointment`), `title`, `schedule_time`, `frequency`, `is_active`, `notes`, `created_at`
12. **`educational_articles`**: `id`, `slug`, `category`, `title_en`, `title_mr`, `title_hi`, `summary_en`, `summary_mr`, `summary_hi`, `body_en`, `body_mr`, `body_hi`, `is_myth_fact`, `myth_en`, `fact_en`, `reviewed_by`, `reviewed_at`, `is_published`
13. **`faqs`**: `id`, `question_en`, `question_mr`, `question_hi`, `answer_en`, `answer_mr`, `answer_hi`, `category`, `sort_order`
14. **`support_requests`**: `id`, `user_id` (FK nullable), `email`, `subject`, `message`, `status`, `created_at`
15. **`audit_logs`**: `id`, `user_id` (FK nullable), `action`, `resource_type`, `resource_id`, `created_at`

---

## 4. API Architecture (FastAPI `/api/...`)

- `POST /api/auth/signup`, `POST /api/auth/login`, `POST /api/auth/forgot-password`, `POST /api/auth/reset-password`, `GET /api/auth/me`
- `PUT /api/profile`, `PUT /api/profile/consent`, `GET /api/profile/export`, `DELETE /api/profile`
- `GET /api/dashboard/summary`
- `GET|POST /api/checkins`
- `GET|POST /api/cycles`, `DELETE /api/cycles/{id}` (includes conditional cycle prediction when >= 2 cycles exist)
- `GET|POST /api/symptoms`, `DELETE /api/symptoms/{id}`
- `POST /api/ai/chat`, `POST /api/ai/doctor-prep`, `POST /api/ai/summarize-record/{record_id}`
- `GET|POST /api/nutrition/planner`, `GET /api/nutrition/catalog`, `GET /api/nutrition/grocery-list`
- `GET|POST /api/fitness/workouts`, `GET /api/fitness/plans`
- `GET|POST /api/wellness/journal`
- `GET|POST /api/records`, `GET /api/records/{id}/download`, `DELETE /api/records/{id}`
- `GET|POST|PATCH /api/goals`, `GET /api/progress/timeline`, `GET /api/progress/report.pdf`
- `GET /api/learn/articles`, `GET /api/learn/faqs`
- `GET|POST|PATCH|DELETE /api/reminders`
- `POST /api/support`
- `GET|POST|PATCH /api/admin/articles`, `GET|POST /api/admin/faqs`, `GET /api/admin/analytics`, `GET|PATCH /api/admin/support` (Admin RBAC enforced; zero access to private user health records)

---

## 5. Development Plan

1. **Architecture & Schema**: Define database models, security utilities, and seed doctor-reviewed multilingual content.
2. **Core Backend APIs**: Auth, RBAC, consent, dashboard, cycle tracker, symptom tracker, wellness, nutrition, fitness, reminders, private medical records, and audit logs.
3. **Multilingual RAG AI & PDF Reports**: Build the Marathi/Hindi/English RAG assistant with medical safety guardrails, Smart Doctor Prep, and downloadable PDF health reports.
4. **Responsive Multilingual Frontend**: Build the complete UI with `en`/`mr`/`hi` i18n, interactive charts, calendar, breathing timer, and all 14+ views.
5. **Verification**: Automated API & end-to-end flow tests + live server verification.

