import json
import uuid
from datetime import date, timedelta
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import (
    DailyCheckin,
    HealthGoal,
    MealPlan,
    MedicalRecord,
    MenstrualCycle,
    Reminder,
    SymptomLog,
    User,
    WorkoutLog,
)
from ..schemas import (
    GoalCreateRequest,
    GoalUpdateRequest,
    MealPlanCreateRequest,
    ReminderCreateRequest,
    ReminderUpdateRequest,
    WorkoutCreateRequest,
)
from ..security import get_current_user, log_audit
from ..services.pdf_report import build_simple_pdf

router = APIRouter(prefix="/api", tags=["Lifestyle, Records & Progress"])

INDIAN_MEAL_CATALOG = [
    {"slot": "breakfast", "dish": "Kanda Poha with Peanuts, Peas & Lemon", "diet_type": "veg", "region": "Maharashtrian", "affordable": True, "ingredients": ["Flattened rice (Poha)", "Onion", "Peanuts", "Turmeric", "Lemon", "Curry leaves"], "note": "Light, iron-friendly, and easy to digest."},
    {"slot": "breakfast", "dish": "Moong Dal Chilla with Mint Chutney", "diet_type": "veg", "region": "Indian", "affordable": True, "ingredients": ["Yellow Moong Dal", "Ginger", "Green chili", "Coriander"], "note": "Plant protein helps steady morning blood sugar."},
    {"slot": "breakfast", "dish": "Vegetable Upma with Curry Leaves & Seeds", "diet_type": "veg", "region": "Maharashtrian / South Indian", "affordable": True, "ingredients": ["Rava (Semolina)", "Carrot", "Green peas", "Mustard seeds"], "note": "Add extra veggies for fiber."},
    {"slot": "breakfast", "dish": "2 Boiled Eggs / Egg Bhurji + 1 Whole Wheat Chapati", "diet_type": "non_veg", "region": "Indian", "affordable": True, "ingredients": ["Eggs", "Onion", "Tomato", "Whole wheat flour"], "note": "Simple high-protein home breakfast."},
    {"slot": "lunch", "dish": "1 Jowar Bhakri + Matki Usal + Methi Sabzi + Taak", "diet_type": "veg", "region": "Maharashtrian", "affordable": True, "ingredients": ["Jowar flour", "Sprouted Matki", "Fenugreek leaves (Methi)", "Curd (for Taak)"], "note": "Balanced complex carbs, protein, iron, and probiotics."},
    {"slot": "lunch", "dish": "2 Chapati + Toor Dal Varan + Bhindi Sabzi + Koshimbir", "diet_type": "veg", "region": "Maharashtrian", "affordable": True, "ingredients": ["Whole wheat flour", "Toor Dal", "Okra (Bhindi)", "Cucumber"], "note": "Classic comforting home thali."},
    {"slot": "lunch", "dish": "Brown/Hand-pounded Rice + Masoor Dal + Home-style Chicken Curry + Salad", "diet_type": "non_veg", "region": "Indian", "affordable": True, "ingredients": ["Rice", "Masoor Dal", "Chicken", "Onion", "Tomato", "Cucumber"], "note": "Moderate rice portion paired with protein & salad."},
    {"slot": "snack", "dish": "Roasted Chana / Makhana + 1 Guava or Apple", "diet_type": "veg", "region": "Indian", "affordable": True, "ingredients": ["Roasted Chana", "Guava"], "note": "Budget-friendly fiber & crunch."},
    {"slot": "snack", "dish": "Spiced Buttermilk (Taak) + Handful of Soaked Almonds/Walnuts", "diet_type": "veg", "region": "Maharashtrian", "affordable": True, "ingredients": ["Curd", "Roasted cumin", "Almonds"], "note": "Supports hydration and afternoon energy."},
    {"slot": "dinner", "dish": "Moong Dal Khichdi + Ghee (1 tsp) + Cucumber Raita", "diet_type": "veg", "region": "Maharashtrian / Indian", "affordable": True, "ingredients": ["Rice", "Yellow Moong Dal", "Curd", "Cucumber"], "note": "Gentle on digestion before sleep."},
    {"slot": "dinner", "dish": "1 Bajra Bhakri + Palak Paneer / Besan Pitla + Garlic Chutney", "diet_type": "veg", "region": "Maharashtrian", "affordable": True, "ingredients": ["Bajra flour", "Spinach", "Besan or Paneer"], "note": "Warm, nourishing evening meal."},
    {"slot": "dinner", "dish": "Grilled/Pan-seared Fish Curry + 1 Chapati + Stir-fried Beans", "diet_type": "non_veg", "region": "Coastal Maharashtrian", "affordable": False, "ingredients": ["Fish", "Coconut", "Kokum", "Whole wheat flour", "French beans"], "note": "Omega-3 rich dinner option."},
]

FITNESS_PLANS = [
    {"id": "plan-walk", "category": "walking", "level": "Beginner", "title": "15-to-30 Min Daily Brisk Walk", "schedule": "5 days/week", "description": "Start with 15 minutes after breakfast or dinner; gradually build to 30 minutes at a comfortable talking pace."},
    {"id": "plan-yoga", "category": "yoga", "level": "Beginner", "title": "Gentle PCOS Yoga Flow", "schedule": "4 days/week (20–25 mins)", "description": "Includes Surya Namaskar (3–5 rounds), Baddha Konasana, Bhujangasana, Setu Bandhasana, and 5 mins Shavasana."},
    {"id": "plan-home", "category": "home_workout", "level": "Beginner / Intermediate", "title": "No-Equipment Home Mobility & Cardio", "schedule": "3 days/week (20 mins)", "description": "Marching in place, wall push-ups, glute bridges, seated leg lifts, and gentle stretching."},
    {"id": "plan-strength", "category": "strength", "level": "Intermediate", "title": "Beginner Bodyweight Strength", "schedule": "2 days/week (25 mins)", "description": "Bodyweight squats, lunges, bird-dog, and light resistance band rows to support insulin sensitivity."},
]


SYMPTOM_DIET_MAP = {
    "acne": {
        "symptom_mr": "मुरुम",
        "tip_mr": "साखर, बेकरी पदार्थ आणि तळलेले कमी करा; फायबर व प्रथिने असलेले घरगुती अन्न घ्या.",
        "tip_hi": "मीठा, बेकरी और तला हुआ कम करें; फाइबर और प्रोटीन युक्त घर का खाना लें।",
        "tip_en": "Reduce added sugar and deep-fried snacks; pair fiber-rich millets with protein.",
        "meal": {"slot": "lunch", "dish_mr": "ज्वारीची भाकरी + मटकी/मूग उसळ + मेथी भाजी + ताक", "dish_en": "Jowar Bhakri + Matki Usal + Methi Sabzi + Taak"},
    },
    "hair_fall": {
        "symptom_mr": "केस गळणे",
        "tip_mr": "प्रथिने, लोह आणि जीवनसत्त्वे मिळण्यासाठी डाळी, उसळ, अंडी (ऐच्छिक), पालक आणि तीळ-शेंगदाणे घ्या.",
        "tip_hi": "प्रोटीन और आयरन के लिए दाल, अंकुरित अनाज, पालक और तिल-मूंगफली शामिल करें।",
        "tip_en": "Support hair health with protein and iron: dal, sprouts, spinach, sesame-peanut chutney.",
        "meal": {"slot": "breakfast", "dish_mr": "मूग डाळीचे धिरडे + पुदिना चटणी (किंवा २ उकडलेली अंडी)", "dish_en": "Moong Dal Chilla + Mint Chutney (or 2 Boiled Eggs)"},
    },
    "fatigue": {
        "symptom_mr": "थकवा",
        "tip_mr": "वेळेवर जेवण करा; लोह शोषणासाठी जेवणात लिंबू व हिरव्या भाज्या घ्या.",
        "tip_hi": "समय पर भोजन करें; आयरन के लिए नींबू और हरी सब्जियां शामिल करें।",
        "tip_en": "Eat at regular intervals and pair iron-rich foods with lemon for steady energy.",
        "meal": {"slot": "breakfast", "dish_mr": "शेंगदाणे व लिंबू घालून कांदा पोहे + १ फळ", "dish_en": "Kanda Poha with Peanuts & Lemon + 1 Fruit"},
    },
    "bloating": {
        "symptom_mr": "पोट फुगणे",
        "tip_mr": "रात्रीचे जेवण हलके व पचायला सोपे ठेवा; जिरे-ओवा टाकलेले ताक प्या.",
        "tip_hi": "रात का खाना हल्का रखें; जीरा-अजवाइन वाली छाछ पिएं।",
        "tip_en": "Keep dinner light and easy to digest; include jeera-ajwain buttermilk.",
        "meal": {"slot": "dinner", "dish_mr": "मूग डाळीची खिचडी + काकडीची कोशिंबीर + जिरे ताक", "dish_en": "Moong Dal Khichdi + Cucumber Koshimbir + Jeera Taak"},
    },
    "sleep_problems": {
        "symptom_mr": "झोपेची समस्या",
        "tip_mr": "संध्याकाळी चहा/कॉफी टाळा; रात्री लवकर व हलके जेवण घ्या.",
        "tip_hi": "शाम को चाय/कॉफी से बचें; रात का खाना जल्दी और हल्का लें।",
        "tip_en": "Avoid evening caffeine; eat an early, warm, light dinner.",
        "meal": {"slot": "dinner", "dish_mr": "दुधी भोपळ्याची भाजी + १ पोळी + कोमट हळद दूध", "dish_en": "Dudhi Sabzi + 1 Chapati + Warm Turmeric Milk"},
    },
    "facial_hair": {
        "symptom_mr": "चेहऱ्यावर केस वाढणे",
        "tip_mr": "साखर व पॅकेटबंद पदार्थ कमी करा; फायबरयुक्त भाकरी, हिरव्या भाज्या, भोपळ्याच्या बिया व पुदिना चहा घ्या.",
        "tip_hi": "मीठा और पैकेट वाला खाना कम करें; भाकरी, हरी सब्जियां और पुदीना चाय लें।",
        "tip_en": "Choose high-fiber millets, leafy greens, pumpkin seeds, and spearmint/mint tea.",
        "meal": {"slot": "snack", "dish_mr": "पुदिना-आले चहा + भाजलेले भोपळ्याचे व सूर्यफूल बिया", "dish_en": "Mint-Ginger Tea + Roasted Pumpkin & Sunflower Seeds"},
    },
    "weight_changes": {
        "symptom_mr": "वजनात बदल",
        "tip_mr": "कोणतेही कठीण डाएट करू नका; फक्त वेळेवर घरगुती जेवण, भाज्या, डाळ व भाकरीचा समतोल राखा.",
        "tip_hi": "कोई कठोर डाइटिंग न करें; समय पर घर का संतुलित खाना खाएं।",
        "tip_en": "Avoid crash diets; eat regular balanced portions of bhakri, dal, sabzi, and salad.",
        "meal": {"slot": "lunch", "dish_mr": "१ बाजरीची भाकरी + १ वाटी मूग उसळ + काकडी-टोमॅटो कोशिंबीर", "dish_en": "1 Bajra Bhakri + 1 Katori Moong Usal + Koshimbir"},
    },
    "mood_changes": {
        "symptom_mr": "मूड बदलणे / चिडचिड",
        "tip_mr": "उपाशी राहू नका; वेळेवर पौष्टिक नाश्ता, अक्रोड/बदाम आणि दही-ताक घ्या.",
        "tip_hi": "खाली पेट न रहें; समय पर नाश्ता, भिगोए बादाम/अखरोट और दही-छाछ लें।",
        "tip_en": "Don't skip meals; include soaked walnuts/almonds, curd/taak, and steady home meals.",
        "meal": {"slot": "snack", "dish_mr": "ताजे ताक + भिजवलेले बदाम आणि २ अक्रोड", "dish_en": "Fresh Taak + Soaked Almonds & 2 Walnuts"},
    },
    "headaches": {
        "symptom_mr": "डोकेदुखी",
        "tip_mr": "पाणी कमी पडल्याने डोके दुखू शकते; दिवसातून ८ ग्लास पाणी व वेळेवर नाश्ता घ्या.",
        "tip_hi": "पानी की कमी से सिरदर्द हो सकता है; पर्याप्त पानी पिएं और समय पर खाएं।",
        "tip_en": "Stay hydrated (8 glasses water), don't skip breakfast, and include magnesium-rich foods.",
        "meal": {"slot": "breakfast", "dish_mr": "भाज्या घातलेला रवा उपमा + लिंबू पाणी", "dish_en": "Vegetable Upma + Lemon Water"},
    },
    "other": {
        "symptom_mr": "इतर त्रास",
        "tip_mr": "घरगुती, ताजे व पचायला हलके अन्न (भाकरी, वरण, पालेभाजी, ताक) वेळेवर घ्या.",
        "tip_hi": "ताज़ा, घर का हल्का और संतुलित भोजन समय पर लें।",
        "tip_en": "Eat fresh, gentle, balanced home-cooked meals at regular times.",
        "meal": {"slot": "lunch", "dish_mr": "२ पोळ्या + तूर डाळ वरण + पालेभाजी + कोशिंबीर", "dish_en": "2 Chapati + Toor Dal + Leafy Sabzi + Koshimbir"},
    },
    "period_irregularities": {
        "symptom_mr": "पाळी अनियमित",
        "tip_mr": "रक्तातील साखर स्थिर ठेवण्यासाठी भाकरी, उसळ, भाज्या आणि कोशिंबीर असा समतोल ठेवा.",
        "tip_hi": "ब्लड शुगर स्थिर रखने के लिए भाकरी/रोटी, दाल, सब्जी और सलाद संतुलित रखें।",
        "tip_en": "Balance complex carbs (bhakri) with protein (usal/dal) and greens to support cycle rhythm.",
        "meal": {"slot": "lunch", "dish_mr": "बाजरीची भाकरी + तूर वरण + भेंडी/पालक भाजी + ताक", "dish_en": "Bajra Bhakri + Toor Dal + Bhindi/Palak + Taak"},
    },
}


@router.get("/nutrition/recommended")
def get_recommended_diet_for_symptoms(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    recent_syms = (
        db.query(SymptomLog)
        .filter(SymptomLog.user_id == user.id)
        .order_by(SymptomLog.log_date.desc(), SymptomLog.id.desc())
        .limit(10)
        .all()
    )
    unique_types = []
    for s in recent_syms:
        if s.symptom_type not in unique_types:
            unique_types.append(s.symptom_type)

    if not unique_types:
        unique_types = ["period_irregularities", "fatigue"]

    recommendations = []
    for stype in unique_types:
        info = SYMPTOM_DIET_MAP.get(stype, SYMPTOM_DIET_MAP["other"])
        rec_item = {"symptom_type": stype, **info}
        if stype == "other":
            custom = next((s.custom_label for s in recent_syms if s.symptom_type == "other" and s.custom_label), "")
            if custom:
                rec_item["symptom_mr"] = custom
        recommendations.append(rec_item)

    if not recommendations:
        recommendations.append({"symptom_type": "period_irregularities", **SYMPTOM_DIET_MAP["period_irregularities"]})

    return {
        "based_on_symptoms": [r["symptom_mr"] for r in recommendations],
        "recommendations": recommendations,
        "note_mr": "हा घरगुती आहार तुमच्या नोंदवलेल्या लक्षणांवरून सुचवला आहे. कोणतीही अ‍ॅलर्जी असल्यास डॉक्टरांचा सल्ला घ्या.",
    }


@router.get("/nutrition/catalog")
def get_nutrition_catalog(diet_type: Optional[str] = None):
    if diet_type in ("veg", "non_veg"):
        return [m for m in INDIAN_MEAL_CATALOG if m["diet_type"] == diet_type]
    return INDIAN_MEAL_CATALOG


@router.get("/nutrition/planner")
def get_meal_planner(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(MealPlan).filter(MealPlan.user_id == user.id).order_by(MealPlan.id.desc()).all()
    return [
        {
            "id": m.id,
            "day_of_week": m.day_of_week,
            "meal_slot": m.meal_slot,
            "dish_name": m.dish_name,
            "diet_type": m.diet_type,
            "region_tag": m.region_tag,
            "notes": m.notes,
        }
        for m in items
    ]


@router.post("/nutrition/planner", status_code=status.HTTP_201_CREATED)
def add_meal_plan(payload: MealPlanCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = MealPlan(
        user_id=user.id,
        day_of_week=payload.day_of_week,
        meal_slot=payload.meal_slot,
        dish_name=payload.dish_name.strip(),
        diet_type=payload.diet_type,
        region_tag=payload.region_tag,
        notes=payload.notes.strip(),
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return {"id": m.id, "dish_name": m.dish_name}


@router.delete("/nutrition/planner/{meal_id}")
def delete_meal_plan(meal_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = db.query(MealPlan).filter(MealPlan.id == meal_id, MealPlan.user_id == user.id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Meal plan item not found.")
    db.delete(m)
    db.commit()
    return {"deleted": True}


@router.get("/nutrition/grocery-list")
def get_grocery_list(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user_meals = db.query(MealPlan).filter(MealPlan.user_id == user.id).all()
    staples = {"Jowar/Bajra Flour", "Whole Wheat Flour", "Toor & Moong Dal", "Sprouted Matki/Moong", "Flattened Rice (Poha)", "Curd (for Taak)", "Seasonal Leafy Greens (Methi/Palak)", "Cucumber & Tomatoes", "Guava / Seasonal Fruit", "Roasted Chana & Peanuts"}
    for um in user_meals:
        for cat in INDIAN_MEAL_CATALOG:
            if cat["dish"].lower() in um.dish_name.lower() or um.dish_name.lower() in cat["dish"].lower():
                staples.update(cat["ingredients"])
    return {"items": sorted(staples)}


SYMPTOM_YOGA_MAP = {
    "period_irregularities": {
        "pose_key": "baddha_konasana",
        "asana_mr": "बद्धकोणासन (फुलपाखरू आसन)",
        "asana_en": "Baddha Konasana (Butterfly Pose)",
        "duration_mins": 10,
        "steps_mr": "जमिनीवर बसा, दोन्ही पायांचे तळवे एकमेकांना जोडा आणि गुडघे हळूहळू वर-खाली हलवा.",
        "benefit_mr": "ओटीपोटातील रक्तप्रवाह सुधारतो व पाळी नियमित होण्यास मदत होते.",
    },
    "facial_hair": {
        "pose_key": "baddha_konasana",
        "asana_mr": "बद्धकोणासन (फुलपाखरू आसन)",
        "asana_en": "Baddha Konasana (Butterfly Pose)",
        "duration_mins": 10,
        "steps_mr": "ताठ बसून दोन्ही पाय जवळ घ्या व शांत श्वास घेत गुडघे हलवा.",
        "benefit_mr": "अंडाशय आणि हार्मोन्सचे संतुलन सुधारण्यास मदत करते.",
    },
    "fatigue": {
        "pose_key": "setu_bandhasana",
        "asana_mr": "सेतुबंधासन (पूल आसन)",
        "asana_en": "Setu Bandhasana (Bridge Pose)",
        "duration_mins": 8,
        "steps_mr": "पाठीवर झोपा, गुडघे दुमडा आणि कंबर हळूहळू वर उचला. २० सेकंद थांबा.",
        "benefit_mr": "थकवा दूर होतो, कंबर मजबूत होते आणि थायरॉईडला चालना मिळते.",
    },
    "weight_changes": {
        "pose_key": "setu_bandhasana",
        "asana_mr": "सेतुबंधासन + ३० मिनिटे चालणे",
        "asana_en": "Setu Bandhasana + Brisk Walk",
        "duration_mins": 15,
        "steps_mr": "सेतुबंधासन ३–५ वेळा करा आणि रोज ३० मिनिटे वेगाने चाला.",
        "benefit_mr": "शरीरातील चयापचय (metabolism) आणि इन्सुलिन सुधारते.",
    },
    "bloating": {
        "pose_key": "pawanmuktasana",
        "asana_mr": "पवनमुक्तासन",
        "asana_en": "Pawanmuktasana (Wind-Relieving Pose)",
        "duration_mins": 8,
        "steps_mr": "पाठीवर झोपून दोन्ही गुडघे पोटाजवळ दाबून धरा आणि हळू श्वास सोडा.",
        "benefit_mr": "पोट फुगणे, गॅस आणि पचनाचा त्रास लगेच कमी होतो.",
    },
    "sleep_problems": {
        "pose_key": "balasana",
        "asana_mr": "बालासन (बाळ आसन)",
        "asana_en": "Balasana (Child's Pose)",
        "duration_mins": 8,
        "steps_mr": "वज्रासनात बसून पुढे वाका आणि कपाळ जमिनीला टेकवून शांत श्वास घ्या.",
        "benefit_mr": "मन शांत होते, ताण कमी होतो आणि झोप चांगली लागते.",
    },
    "mood_changes": {
        "pose_key": "balasana",
        "asana_mr": "बालासन (बाळ आसन)",
        "asana_en": "Balasana (Child's Pose)",
        "duration_mins": 8,
        "steps_mr": "हात पुढे पसरवून कपाळ जमिनीवर टेकवा आणि ५ मिनिटे दीर्घ श्वास घ्या.",
        "benefit_mr": "चिडचिड, काळजी आणि मानसिक ताण कमी होतो.",
    },
    "headaches": {
        "pose_key": "balasana",
        "asana_mr": "बालासन + दीर्घ श्वसन",
        "asana_en": "Balasana + Deep Breathing",
        "duration_mins": 8,
        "steps_mr": "डोळे बंद करून बालासनात विश्रांती घ्या आणि हळूहळू श्वास घ्या.",
        "benefit_mr": "मान व डोक्याचा ताण कमी होऊन डोकेदुखी शांत होते.",
    },
    "acne": {
        "pose_key": "bhujangasana",
        "asana_mr": "भुजंगासन (नाग आसन)",
        "asana_en": "Bhujangasana (Cobra Pose)",
        "duration_mins": 10,
        "steps_mr": "पोटावर झोपा, हात खांद्याजवळ ठेवून छाती हळूहळू वर उचला.",
        "benefit_mr": "रक्ताभिसरण सुधारते व ताण कमी होऊन त्वचेला फायदा होतो.",
    },
    "hair_fall": {
        "pose_key": "bhujangasana",
        "asana_mr": "भुजंगासन + अनुलोम-विलोम",
        "asana_en": "Bhujangasana + Pranayama",
        "duration_mins": 10,
        "steps_mr": "भुजंगासन ३–४ वेळा करा आणि ५ मिनिटे अनुलोम-विलोम प्राणायाम करा.",
        "benefit_mr": "रक्तप्रवाह सुधारतो व केस गळण्यामागील ताण कमी होतो.",
    },
    "other": {
        "pose_key": "baddha_konasana",
        "asana_mr": "बद्धकोणासन आणि चालणे",
        "asana_en": "Baddha Konasana & Walking",
        "duration_mins": 15,
        "steps_mr": "रोज १५–२० मिनिटे हलके चालणे आणि ५ मिनिटे बद्धकोणासन करा.",
        "benefit_mr": "संपूर्ण शरीरातील ऊर्जा आणि हार्मोन संतुलन सुधारते.",
    },
}


@router.get("/fitness/recommended")
def get_recommended_yoga_for_symptoms(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    recent_syms = (
        db.query(SymptomLog)
        .filter(SymptomLog.user_id == user.id)
        .order_by(SymptomLog.log_date.desc(), SymptomLog.id.desc())
        .limit(8)
        .all()
    )
    seen_poses = set()
    items = []
    for s in recent_syms:
        yoga = SYMPTOM_YOGA_MAP.get(s.symptom_type, SYMPTOM_YOGA_MAP["other"])
        if yoga["pose_key"] not in seen_poses:
            seen_poses.add(yoga["pose_key"])
            sym_label = s.custom_label or SYMPTOM_DIET_MAP.get(s.symptom_type, {}).get("symptom_mr", s.symptom_type)
            items.append({"symptom_mr": sym_label, **yoga})
    if not items:
        items.append({"symptom_mr": "सामान्य PCOS काळजी", **SYMPTOM_YOGA_MAP["period_irregularities"]})
        items.append({"symptom_mr": "ताण व झोप", **SYMPTOM_YOGA_MAP["sleep_problems"]})
    return {"yoga_recommendations": items}


@router.get("/fitness/plans")
def get_fitness_plans():
    return FITNESS_PLANS


@router.get("/fitness/workouts")
def list_workouts(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(WorkoutLog).filter(WorkoutLog.user_id == user.id).order_by(WorkoutLog.workout_date.desc(), WorkoutLog.id.desc()).limit(40).all()
    return [
        {
            "id": w.id,
            "workout_date": str(w.workout_date),
            "category": w.category,
            "title": w.title,
            "duration_minutes": w.duration_minutes,
            "intensity": w.intensity,
            "notes": w.notes,
        }
        for w in items
    ]


@router.post("/fitness/workouts", status_code=status.HTTP_201_CREATED)
def create_workout(payload: WorkoutCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    w = WorkoutLog(
        user_id=user.id,
        workout_date=payload.workout_date or date.today(),
        category=payload.category,
        title=payload.title.strip(),
        duration_minutes=payload.duration_minutes,
        intensity=payload.intensity,
        notes=payload.notes.strip(),
    )
    db.add(w)
    db.commit()
    db.refresh(w)
    return {"id": w.id, "title": w.title}


@router.get("/records")
def list_records(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(MedicalRecord).filter(MedicalRecord.user_id == user.id).order_by(MedicalRecord.report_date.desc(), MedicalRecord.id.desc()).all()
    return [
        {
            "id": r.id,
            "report_type": r.report_type,
            "title": r.title,
            "report_date": str(r.report_date),
            "observations": r.observations,
            "file_name": r.file_name,
            "has_file": bool(r.stored_path),
        }
        for r in items
    ]


@router.post("/records", status_code=status.HTTP_201_CREATED)
async def upload_record(
    report_type: str = Form(...),
    title: str = Form(...),
    report_date: date = Form(...),
    observations: str = Form(""),
    file: Optional[UploadFile] = File(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if report_type not in ("hormone", "blood", "ultrasound", "other"):
        raise HTTPException(status_code=400, detail="Invalid report type.")

    stored_path = ""
    file_name = ""
    mime_type = ""
    if file and file.filename:
        user_dir = settings.STORAGE_DIR / str(user.id)
        user_dir.mkdir(parents=True, exist_ok=True)
        safe_ext = Path(file.filename).suffix[:12]
        unique_name = f"{uuid.uuid4().hex}{safe_ext}"
        dest = user_dir / unique_name
        content = await file.read()
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File exceeds 10 MB limit.")
        dest.write_bytes(content)
        stored_path = str(dest)
        file_name = Path(file.filename).name
        mime_type = file.content_type or "application/octet-stream"

    rec = MedicalRecord(
        user_id=user.id,
        report_type=report_type,
        title=title.strip(),
        report_date=report_date,
        observations=observations.strip(),
        file_name=file_name,
        stored_path=stored_path,
        mime_type=mime_type,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    log_audit(db, user.id, "record_uploaded", "medical_record", str(rec.id))
    return {"id": rec.id, "title": rec.title}


@router.get("/records/{record_id}/download")
def download_record(record_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(MedicalRecord).filter(MedicalRecord.id == record_id, MedicalRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Medical record not found.")
    if not rec.stored_path or not Path(rec.stored_path).exists():
        raise HTTPException(status_code=404, detail="No file attached to this record.")
    log_audit(db, user.id, "record_downloaded", "medical_record", str(rec.id))
    return FileResponse(path=rec.stored_path, filename=rec.file_name or "medical_report", media_type=rec.mime_type or "application/octet-stream")


@router.delete("/records/{record_id}")
def delete_record(record_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(MedicalRecord).filter(MedicalRecord.id == record_id, MedicalRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Medical record not found.")
    if rec.stored_path and Path(rec.stored_path).exists():
        try:
            Path(rec.stored_path).unlink()
        except OSError:
            pass
    db.delete(rec)
    db.commit()
    log_audit(db, user.id, "record_deleted", "medical_record", str(record_id))
    return {"deleted": True}


@router.get("/goals")
def list_goals(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(HealthGoal).filter(HealthGoal.user_id == user.id).order_by(HealthGoal.id.desc()).all()
    return [
        {"id": g.id, "title": g.title, "category": g.category, "target_value": g.target_value, "current_value": g.current_value, "status": g.status}
        for g in items
    ]


@router.post("/goals", status_code=status.HTTP_201_CREATED)
def create_goal(payload: GoalCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    g = HealthGoal(
        user_id=user.id,
        title=payload.title.strip(),
        category=payload.category,
        target_value=payload.target_value.strip(),
        current_value=payload.current_value.strip(),
    )
    db.add(g)
    db.commit()
    db.refresh(g)
    return {"id": g.id, "title": g.title}


@router.patch("/goals/{goal_id}")
def update_goal(goal_id: int, payload: GoalUpdateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    g = db.query(HealthGoal).filter(HealthGoal.id == goal_id, HealthGoal.user_id == user.id).first()
    if not g:
        raise HTTPException(status_code=404, detail="Goal not found.")
    if payload.current_value is not None:
        g.current_value = payload.current_value.strip()
    if payload.status is not None:
        g.status = payload.status
    db.commit()
    return {"updated": True}


@router.get("/progress/timeline")
def get_progress_timeline(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    events = []
    for c in db.query(MenstrualCycle).filter(MenstrualCycle.user_id == user.id).order_by(MenstrualCycle.start_date.desc()).limit(10):
        events.append({"date": str(c.start_date), "type": "cycle", "title": f"Period logged ({c.flow_level} flow)", "detail": f"Cramps: {c.cramps_severity}/5. {c.pain_notes}".strip()})
    for s in db.query(SymptomLog).filter(SymptomLog.user_id == user.id).order_by(SymptomLog.log_date.desc()).limit(15):
        label = s.custom_label or s.symptom_type.replace("_", " ").title()
        events.append({"date": str(s.log_date), "type": "symptom", "title": f"Symptom: {label}", "detail": f"Severity {s.severity}/5. {s.notes}".strip()})
    for w in db.query(WorkoutLog).filter(WorkoutLog.user_id == user.id).order_by(WorkoutLog.workout_date.desc()).limit(10):
        events.append({"date": str(w.workout_date), "type": "fitness", "title": w.title, "detail": f"{w.duration_minutes} mins ({w.category})"})
    for r in db.query(MedicalRecord).filter(MedicalRecord.user_id == user.id).order_by(MedicalRecord.report_date.desc()).limit(10):
        events.append({"date": str(r.report_date), "type": "record", "title": f"Report: {r.title}", "detail": r.observations or r.report_type})

    events.sort(key=lambda x: x["date"], reverse=True)
    return {"timeline": events[:30]}


@router.get("/progress/report.pdf")
def download_progress_pdf(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cycles = db.query(MenstrualCycle).filter(MenstrualCycle.user_id == user.id).order_by(MenstrualCycle.start_date.desc()).limit(6).all()
    symptoms = db.query(SymptomLog).filter(SymptomLog.user_id == user.id).order_by(SymptomLog.log_date.desc()).limit(12).all()
    checkins = db.query(DailyCheckin).filter(DailyCheckin.user_id == user.id).order_by(DailyCheckin.checkin_date.desc()).limit(14).all()
    records = db.query(MedicalRecord).filter(MedicalRecord.user_id == user.id).order_by(MedicalRecord.report_date.desc()).limit(6).all()

    hp = user.health_profile
    age_str = f"{hp.age} years" if (hp and hp.age) else "Not specified"
    weight_str = f"{hp.weight_kg} kg" if (hp and hp.weight_kg) else "Not specified"

    lines = [
        f"Name: {user.full_name}",
        f"Age: {age_str}   |   Weight: {weight_str}",
        f"Age Group: {user.age_group}",
        f"Generated On: {date.today()}",
        "Platform: PCOS CARE+ AI (Free Digital Health Companion)",
        "",
        "DISCLAIMER:",
        "This personal health summary is generated from user-logged data for personal reference.",
        "It is not a medical diagnosis or prescription.",
        "",
        "1. RECENT MENSTRUAL CYCLES:",
    ]
    if cycles:
        for idx, c in enumerate(cycles):
            interval = ""
            if idx + 1 < len(cycles):
                interval = f" | Interval: {(c.start_date - cycles[idx + 1].start_date).days} days"
            lines.append(f" - Start: {c.start_date} | Flow: {c.flow_level} | Cramps: {c.cramps_severity}/5{interval}")
    else:
        lines.append(" - No cycles logged yet.")

    lines.extend(["", "2. RECENT SYMPTOMS:"])
    if symptoms:
        for s in symptoms:
            lines.append(f" - {s.log_date}: {s.custom_label or s.symptom_type} (Severity {s.severity}/5) {s.notes}")
    else:
        lines.append(" - No symptoms logged yet.")

    lines.extend(["", "3. WELLNESS & SLEEP AVERAGES (RECENT CHECK-INS):"])
    if checkins:
        avg_sleep = round(sum(c.sleep_hours for c in checkins) / len(checkins), 1)
        avg_mood = round(sum(c.mood_score for c in checkins) / len(checkins), 1)
        avg_act = round(sum(c.activity_minutes for c in checkins) / len(checkins))
        lines.append(f" - Avg Sleep: {avg_sleep} hrs | Avg Mood: {avg_mood}/5 | Avg Activity: {avg_act} mins/day")
    else:
        lines.append(" - No daily check-ins logged yet.")

    lines.extend(["", "4. MEDICAL RECORDS SUMMARY:"])
    if records:
        for r in records:
            lines.append(f" - {r.report_date} [{r.report_type}]: {r.title} - {r.observations}")
    else:
        lines.append(" - No medical records uploaded yet.")

    pdf_bytes = build_simple_pdf("PCOS CARE+ AI - Personal Health Summary", lines)
    log_audit(db, user.id, "pdf_report_downloaded", "progress_report", str(user.id))
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="PCOS_CARE_Health_Summary.pdf"'},
    )


@router.get("/reminders")
def list_reminders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(Reminder).filter(Reminder.user_id == user.id).order_by(Reminder.schedule_time.asc()).all()
    return [
        {
            "id": r.id,
            "reminder_type": r.reminder_type,
            "title": r.title,
            "schedule_time": r.schedule_time,
            "frequency": r.frequency,
            "is_active": r.is_active,
            "notes": r.notes,
        }
        for r in items
    ]


@router.post("/reminders", status_code=status.HTTP_201_CREATED)
def create_reminder(payload: ReminderCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = Reminder(
        user_id=user.id,
        reminder_type=payload.reminder_type,
        title=payload.title.strip(),
        schedule_time=payload.schedule_time,
        frequency=payload.frequency,
        notes=payload.notes.strip(),
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return {"id": r.id, "title": r.title}


@router.patch("/reminders/{reminder_id}")
def update_reminder(reminder_id: int, payload: ReminderUpdateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.query(Reminder).filter(Reminder.id == reminder_id, Reminder.user_id == user.id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Reminder not found.")
    if payload.is_active is not None:
        r.is_active = payload.is_active
    if payload.schedule_time is not None:
        r.schedule_time = payload.schedule_time
    db.commit()
    return {"updated": True}


@router.delete("/reminders/{reminder_id}")
def delete_reminder(reminder_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.query(Reminder).filter(Reminder.id == reminder_id, Reminder.user_id == user.id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Reminder not found.")
    db.delete(r)
    db.commit()
    return {"deleted": True}

