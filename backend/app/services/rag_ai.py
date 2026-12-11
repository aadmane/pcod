import re
from datetime import date
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from ..models import DailyCheckin, MedicalRecord, MenstrualCycle, SymptomLog, User


VERIFIED_KB = [
    {
        "id": "kb-pcod-vs-pcos",
        "keywords": ["difference", "pcod vs pcos", "फरक", "अंतर", "same", "सारखे", "एक ही"],
        "source": "PCOS CARE+ Medical Knowledge Base",
        "en": "PCOD and PCOS are closely related hormonal conditions. PCOD (Polycystic Ovarian Disease) is often milder and linked to lifestyle and ovarian eggs maturing partially, while PCOS (Polycystic Ovary Syndrome) is a broader metabolic and endocrine syndrome. In both, balanced home food, regular walking, sleep, and timely medical guidance help greatly.",
        "mr": "PCOD आणि PCOS या दोन्ही स्त्रियांमधील हार्मोनल स्थिती आहेत. PCOD मध्ये अंडाशयातील स्त्रीबीज अर्धवट तयार होतात आणि जीवनशैलीत बदल करून तो लवकर आटोक्यात येतो; तर PCOS मध्ये हार्मोन्स व इन्सुलिनवर अधिक परिणाम होतो. दोन्हींवर घरगुती आहार, रोज चालणे आणि डॉक्टरांचा सल्ला खूप उपयोगी ठरतो.",
        "hi": "PCOD और PCOS दोनों हार्मोनल स्थितियां हैं। PCOD अक्सर जीवनशैली में बदलाव से जल्दी संभल जाता है, जबकि PCOS में मेटाबॉलिक व हार्मोनल असर अधिक होता है। दोनों में संतुलित घर का खाना, रोज़ चलना और डॉक्टर की सलाह मददगार है।",
    },
    {
        "id": "kb-when-doctor",
        "keywords": ["doctor", "gynecologist", "clinic", "डॉक्टर", "दवाखाना", "कधी जावे", "कब जाएं", "hospital", "pain", "heavy", "bleeding"],
        "source": "PCOS CARE+ Clinical Guidance",
        "en": "Please visit a gynecologist if your periods are delayed beyond 45 days, if bleeding lasts more than 7 days or is unusually heavy, if cramps are severe, or if acne/hair fall/fatigue continues despite home care. Carry your PCOS CARE+ AI Personal Health Summary PDF to help your doctor.",
        "mr": "जर पाळी ४५ दिवसांपेक्षा जास्त उशिरा येत असेल, ७ दिवसांपेक्षा जास्त किंवा खूप जास्त रक्तस्त्राव होत असेल, पोटात असह्य दुखत असेल किंवा घरगुती काळजी घेऊनही थकवा/मुरुम कायम असतील तर नक्की स्त्रीरोगतज्ज्ञांना (Gynecologist) भेटा. जाताना तुमचा आरोग्य सारांश PDF कागद सोबत न्या.",
        "hi": "यदि पीरियड 45 दिनों से अधिक लेट हो, 7 दिनों से ज्यादा भारी ब्लीडिंग हो, या तेज दर्द व लगातार थकान रहे, तो कृपया स्त्रीरोग विशेषज्ञ (Gynecologist) से मिलें और अपनी PDF रिपोर्ट साथ ले जाएं।",
    },
    {
        "id": "kb-recover-manage-pcos",
        "keywords": ["recover", "cure", "reduce", "control", "कमी", "बरा", "नियंत्रण", "उपाय", "ठीक", "कम कैसे", "ठीक कैसे"],
        "source": "PCOS CARE+ Evidence-Based Recovery & Management Guide (Reviewed by Dr. Priya Deshmukh, MD)",
        "en": "While PCOS cannot be 'cured overnight', its symptoms can be significantly reduced and cycles regularized with 4 steady daily habits + medical care: (1) Balanced home meals (jowar/bajra bhakri, dal, usal, vegetables) with less sugar and deep-fried snacks; (2) 30 minutes of brisk walking or yoga daily to improve insulin sensitivity; (3) 7–8 hours of regular sleep and 5 minutes of breathing to lower stress; (4) Taking your tracked PDF summary to a gynecologist for personalized medical treatment.",
        "mr": "PCOS एका रात्रीत नाहीसा होत नसला तरी योग्य सवयी आणि डॉक्टरांच्या उपचारांनी तो खूप मोठ्या प्रमाणात नियंत्रणात आणता येतो व लक्षणे कमी होतात: (१) रोजच्या जेवणात ज्वारी-बाजरी भाकरी, उसळ, डाळ, पालेभाज्या वाढवा व साखर-तळलेले कमी करा; (२) रोज ३० मिनिटे चालणे किंवा योगासने करा — यामुळे पाळी नियमित होण्यास मदत होते; (३) रात्री ७–८ तास शांत झोप घ्या व ताण कमी ठेवा; (४) तुमच्या नोंदींचा PDF कागद घेऊन स्त्रीरोगतज्ज्ञ डॉक्टरांचा सल्ला व औषधे वेळेवर घ्या.",
        "hi": "PCOS एक दिन में खत्म नहीं होता, लेकिन सही दिनचर्या और डॉक्टर की देखभाल से इसके लक्षण बहुत हद तक कम हो सकते हैं: (1) घर का संतुलित खाना (ज्वार/बाजरा रोटी, दाल, उसल, हरी सब्जी) खाएं और मीठा-तला कम करें; (2) रोज़ 30 मिनट तेज़ चलना या योग करें; (3) 7–8 घंटे की नींद और तनाव कम रखें; (4) अपनी PDF रिपोर्ट के साथ डॉक्टर से मिलकर सही इलाज लें।",
    },
    {
        "id": "kb-what-is-pcos",
        "keywords": ["pcos", "pcod", "what is", "ovary", "syndrome", "पीसीओएस", "काय आहे", "क्या है", "रोटरडॅम", "rotterdam"],
        "source": "PCOS CARE+ Medical Knowledge Base (Reviewed by Dr. Priya Deshmukh, MD OB-GYN)",
        "en": "PCOS (Polycystic Ovary Syndrome) is a common hormonal condition affecting ovulation, androgen balance, and insulin sensitivity. Doctors evaluate it using criteria like irregular cycles, androgen signs/labs, or ultrasound findings. With steady nutrition, movement, sleep, and medical guidance, symptoms can be managed calmly.",
        "mr": "पीसीओएस (PCOS) ही एक सामान्य हार्मोनल स्थिती आहे ज्यामध्ये स्त्रीबीज सुटण्याची लय, अँड्रोजन हार्मोन्स आणि इन्सुलिन संवेदनशीलता यावर परिणाम होतो. संतुलित घरगुती आहार, नियमित चालणे-व्यायाम, पुरेशी झोप आणि डॉक्टरांच्या मार्गदर्शनाने PCOS चांगल्या प्रकारे नियंत्रणात ठेवता येतो.",
        "hi": "पीसीओएस (PCOS) एक आम हार्मोनल स्थिति है जो ओव्यूलेशन, एंड्रोजन संतुलन और इंसुलिन संवेदनशीलता को प्रभावित करती है। संतुलित भोजन, नियमित व्यायाम, अच्छी नींद और डॉक्टर की सलाह से इसे अच्छी तरह संभाला जा सकता है।",
    },
    {
        "id": "kb-cycles-irregular",
        "keywords": ["period", "cycle", "irregular", "late", "missed", "पाळी", "मासिक", "पीरियड", "अनियमित", "उशिरा", "देरी"],
        "source": "ACOG & Indian Gynecological Guidance (Reviewed 2026-10)",
        "en": "Irregular or delayed periods (>35 days apart) are common in PCOS because ovulation may occur less predictably. Tracking start dates, flow, and cramps over 2–3 months gives your gynecologist clear data. Note that app cycle predictions are statistical estimates, not medical conclusions.",
        "mr": "PCOS मध्ये स्त्रीबीज वेळेवर न सुटल्यामुळे पाळी उशिरा येऊ शकते किंवा अनियमित होऊ शकते (३५ दिवसांपेक्षा जास्त अंतर). २–३ महिने पाळीच्या तारखा, रक्तस्त्राव आणि वेदनांची नोंद ठेवल्यास डॉक्टरांना अचूक माहिती मिळते. अ‍ॅपमधील पुढील तारीख ही केवळ अंदाज असते, वैद्यकीय निष्कर्ष नाही.",
        "hi": "PCOS में ओव्यूलेशन अनियमित होने के कारण पीरियड्स देर से (35 दिनों से अधिक अंतर) आ सकते हैं। 2–3 महीने तक तारीख, फ्लो और दर्द ट्रैक करने से डॉक्टर को सही पैटर्न दिखता है। ऐप का अनुमान केवल एक सांख्यिकीय संकेत है, चिकित्सीय निष्कर्ष नहीं।",
    },
    {
        "id": "kb-diet-maharashtrian",
        "keywords": ["diet", "food", "eat", "meal", "bhakri", "poha", "usal", "rice", "sugar", "आहार", "जेवण", "भाकरी", "पोहे", "खानपान", "डाइट"],
        "source": "PCOS CARE+ Indian Nutrition Guide (Reviewed by Dt. Sneha Joshi)",
        "en": "A PCOS-friendly Indian plate balances complex carbs with protein and fiber: e.g. 1 jowar or bajra bhakri (or 2 whole-wheat phulkas) + 1 katori matki/moong usal or dal + leafy sabzi + taak (buttermilk). Eat regular meals, stay hydrated, and avoid extreme crash diets or food guilt.",
        "mr": "PCOS साठी घरगुती महाराष्ट्रीयन जेवण उत्तम ठरते: ज्वारी किंवा बाजरीची भाकरी (किंवा २ पोळ्या) + १ वाटी मटकी/मूग उसळ किंवा वरण + पालेभाजी + ताक. वेळच्या वेळी जेवा, पाणी भरपूर प्या आणि कठीण डाएट किंवा अन्नाबद्दल अपराधीपणा टाळा.",
        "hi": "PCOS के लिए संतुलित भारतीय थाली सबसे अच्छी है: ज्वार/बाजरा की रोटी या 2 फुल्के + 1 कटोरी दाल या अंकुरित उसल + हरी सब्जी + छाछ। समय पर खाएं, पर्याप्त पानी पिएं और क्रैश डाइटिंग से बचें।",
    },
    {
        "id": "kb-symptoms-acne-hair",
        "keywords": ["acne", "pimple", "hair", "facial", "bloating", "fatigue", "मुरुम", "केस", "थकवा", "मुंहासे", "बाल", "थकान"],
        "source": "PCOS Symptom Care Guide (Reviewed 2026-10)",
        "en": "Acne, scalp hair fall, unwanted facial hair, bloating, and fatigue are linked to androgen sensitivity, insulin fluctuations, or nutrient gaps (like Vitamin D, B12, or iron). Logging severity weekly helps you and your doctor see what improves with lifestyle or medical care.",
        "mr": "मुरुम, केस गळणे, चेहऱ्यावर केस येणे, पोट फुगणे आणि थकवा हे हार्मोनल बदल, इन्सुलिन चढ-उतार किंवा व्हिटॅमिन D/B12 व लोहाच्या कमतरतेशी संबंधित असू शकतात. दर आठवड्याला लक्षणांची तीव्रता नोंदवल्यास डॉक्टरांशी चर्चा करणे सोपे जाते.",
        "hi": "मुंहासे, बाल झड़ना, चेहरे के बाल, सूजन और थकान एंड्रोजन संवेदनशीलता, इंसुलिन उतार-चढ़ाव या विटामिन D/B12 व आयरन की कमी से जुड़े हो सकते हैं। लक्षणों की तीव्रता लॉग करने से डॉक्टर को सही मूल्यांकन में मदद मिलती है।",
    },
    {
        "id": "kb-exercise-yoga",
        "keywords": ["exercise", "walk", "yoga", "workout", "strength", "व्यायाम", "चालणे", "योग", "व्यायाम", "वॉक"],
        "source": "PCOS Movement & Activity Guide (Reviewed 2026-10)",
        "en": "30 minutes of brisk walking, gentle yoga (Surya Namaskar, Baddha Konasana, Setu Bandhasana), and 2 days/week of light strength training support insulin sensitivity and mood without stressing your body.",
        "mr": "दररोज ३० मिनिटे वेगाने चालणे, हलके योगासन (सूर्यनमस्कार, बद्धकोणासन, सेतुबंधासन) आणि आठवड्यातून २ दिवस साधे स्ट्रेंथ व्यायाम केल्यास इन्सुलिन संवेदनशीलता व ऊर्जा सुधारते.",
        "hi": "रोज़ 30 मिनट तेज़ चलना, हल्का योग (सूर्य नमस्कार, बद्धकोणासन, सेतुबंधासन) और सप्ताह में 2 बार हल्की स्ट्रेंथ ट्रेनिंग इंसुलिन और मूड दोनों के लिए लाभकारी है।",
    },
    {
        "id": "kb-mental-sleep",
        "keywords": ["stress", "sleep", "mood", "anxiety", "sad", "तणाव", "झोप", "मूड", "तनाव", "नींद", "चिंता"],
        "source": "PCOS Mental Wellness Guide (Reviewed by Dr. Meera Patwardhan)",
        "en": "Sleep (7–8 hours) and stress care directly support hormonal balance. Try 5 minutes of 4-7-8 breathing, short evening walks, and writing in your wellness journal. If low mood persists, please speak with a doctor or counselor.",
        "mr": "७–८ तासांची शांत झोप आणि तणाव कमी ठेवणे हार्मोन्ससाठी खूप महत्त्वाचे आहे. ५ मिनिटे ४-७-८ श्वसन व्यायाम, संध्याकाळचे चालणे आणि जर्नल लेखन करून पहा. सतत अस्वस्थ वाटल्यास डॉक्टरांशी किंवा समुपदेशकांशी बोला.",
        "hi": "7–8 घंटे की नींद और तनाव नियंत्रण हार्मोन संतुलन के लिए जरूरी है। 5 मिनट 4-7-8 ब्रीदिंग, शाम की वॉक और जर्नलिंग आज़माएं। लगातार उदासी या चिंता होने पर डॉक्टर या काउंसलर से बात करें।",
    },
    {
        "id": "kb-tests-reports",
        "keywords": ["test", "report", "tsh", "ultrasound", "insulin", "hormone", "तपासणी", "रिपोर्ट", "सोनोग्राफी", "जांच", "अल्ट्रासाउंड"],
        "source": "PCOS Diagnostic & Lab Guide (Reviewed by Dr. Anjali Kulkarni)",
        "en": "Common PCOS-related evaluations include TSH, Prolactin, LH/FSH, Testosterone, Fasting Glucose/Insulin, Lipid Profile, Vitamin D/B12, and pelvic ultrasound. Always interpret results with your doctor alongside your symptoms.",
        "mr": "PCOS मध्ये डॉक्टर TSH, प्रोलॅक्टिन, LH/FSH, टेस्टोस्टेरॉन, फास्टिंग शुगर/इन्सुलिन, व्हिटॅमिन D/B12 आणि पेल्विक सोनोग्राफी तपासतात. रिपोर्टचा अर्थ नेहमी तुमच्या डॉक्टरांकडूनच समजून घ्या.",
        "hi": "PCOS जांच में आमतौर पर TSH, प्रोलैक्टिन, LH/FSH, टेस्टोस्टेरोन, फास्टिंग शुगर/इंसुलिन, विटामिन D/B12 और पेल्विक अल्ट्रासाउंड शामिल होते हैं। रिपोर्ट की व्याख्या हमेशा अपने डॉक्टर से ही कराएं।",
    },
]

DISCLAIMERS = {
    "en": "Educational support only: PCOS CARE+ AI does not diagnose diseases, prescribe medicines, or change dosages. Please consult a qualified gynecologist or doctor for medical decisions.",
    "mr": "केवळ शैक्षणिक माहिती: PCOS CARE+ AI आजाराचे निदान करत नाही किंवा औषधे सुचवत नाही. वैद्यकीय निर्णयांसाठी नेहमी पात्र डॉक्टरांचा सल्ला घ्या.",
    "hi": "केवल शैक्षिक जानकारी: PCOS CARE+ AI किसी बीमारी का निदान नहीं करता, न ही दवा लिखता या डोज़ बदलता है। चिकित्सकीय सलाह के लिए कृपया योग्य डॉक्टर से मिलें।",
}

MEDICATION_GUARD_WORDS = ["prescribe", "dosage", "dose", "metformin", "pill", "tablet", "medicine", "औषध", "गोळी", "दवा", "डोज़"]


def _build_personal_context(db: Session, user: User, lang: str) -> str:
    cycles = db.query(MenstrualCycle).filter(MenstrualCycle.user_id == user.id).order_by(MenstrualCycle.start_date.desc()).limit(3).all()
    symptoms = db.query(SymptomLog).filter(SymptomLog.user_id == user.id).order_by(SymptomLog.log_date.desc()).limit(5).all()
    checkins = db.query(DailyCheckin).filter(DailyCheckin.user_id == user.id).order_by(DailyCheckin.checkin_date.desc()).limit(3).all()

    parts = []
    hp = user.health_profile
    if hp and (hp.age or hp.weight_kg):
        age_txt = f"{hp.age} वर्षे" if hp.age else ""
        wt_txt = f"{hp.weight_kg} kg" if hp.weight_kg else ""
        if lang == "mr":
            parts.append(f"प्रोफाइल माहिती: {('वय ' + age_txt) if age_txt else ''} {('वजन ' + wt_txt) if wt_txt else ''}".strip() + ".")
        elif lang == "hi":
            parts.append(f"प्रोफ़ाइल: {('आयु ' + str(hp.age) + ' वर्ष') if hp.age else ''} {('वजन ' + wt_txt) if wt_txt else ''}".strip() + ".")
        else:
            parts.append(f"Profile: {('Age ' + str(hp.age)) if hp.age else ''} {('Weight ' + wt_txt) if wt_txt else ''}".strip() + ".")

    if cycles:
        latest = cycles[0]
        days_ago = (date.today() - latest.start_date).days
        if lang == "mr":
            parts.append(f"तुमच्या नोंदीनुसार शेवटची पाळी {latest.start_date} ({days_ago} दिवसांपूर्वी) सुरू झाली होती.")
        elif lang == "hi":
            parts.append(f"आपके रिकॉर्ड के अनुसार पिछला पीरियड {latest.start_date} ({days_ago} दिन पहले) शुरू हुआ था।")
        else:
            parts.append(f"Your tracked logs show your last period started on {latest.start_date} ({days_ago} days ago).")

    if symptoms:
        top_syms = ", ".join(sorted({s.symptom_type.replace("_", " ") for s in symptoms}))
        if lang == "mr":
            parts.append(f"नुकतीच नोंदवलेली लक्षणे: {top_syms}.")
        elif lang == "hi":
            parts.append(f"हाल ही में लॉग किए गए लक्षण: {top_syms}.")
        else:
            parts.append(f"Recently logged symptoms: {top_syms}.")

    if checkins:
        avg_sleep = round(sum(c.sleep_hours for c in checkins) / len(checkins), 1)
        if lang == "mr":
            parts.append(f"सरासरी झोप: {avg_sleep} तास.")
        elif lang == "hi":
            parts.append(f"औसत नींद: {avg_sleep} घंटे.")
        else:
            parts.append(f"Recent average sleep: {avg_sleep} hours.")

    return " ".join(parts)


def answer_pcos_question(db: Session, user: User, message: str, lang: str, include_context: bool = True) -> Dict:
    q_lower = message.lower()
    is_med_query = any(w in q_lower for w in MEDICATION_GUARD_WORDS)

    scored = []
    for entry in VERIFIED_KB:
        score = sum(1 for kw in entry["keywords"] if kw in q_lower)
        if score > 0:
            scored.append((score, entry))
    scored.sort(key=lambda x: x[0], reverse=True)

    if not scored:
        top_entries = [VERIFIED_KB[0], VERIFIED_KB[2]]
    else:
        top_entries = [item[1] for item in scored[:2]]

    answer_parts = [entry[lang] for entry in top_entries]
    sources = [entry["source"] for entry in top_entries]

    if is_med_query:
        if lang == "mr":
            answer_parts.insert(0, "महत्त्वाची सूचना: मी कोणतीही औषधे सुचवू शकत नाही किंवा डोस बदलू शकत नाही. कृपया तुमच्या डॉक्टरांशी याबद्दल चर्चा करा.")
        elif lang == "hi":
            answer_parts.insert(0, "महत्वपूर्ण सुरक्षा नोट: मैं कोई दवा नहीं लिख सकता और न ही डोज़ बदल सकता हूँ। कृपया अपने डॉक्टर से परामर्श करें।")
        else:
            answer_parts.insert(0, "Important safety note: I cannot recommend, prescribe, or change any medication or dosage. Please discuss medication questions directly with your doctor.")

    context_summary = ""
    if include_context and user.consent_ai_context:
        context_summary = _build_personal_context(db, user, lang)

    suggested_questions = {
        "en": [
            "Based on my cycle dates, what hormonal or nutrient tests (like TSH, Vitamin D, or fasting insulin) should I discuss?",
            "What gentle lifestyle steps fit my current daily routine?",
            "When should I schedule my next follow-up?",
        ],
        "mr": [
            "माझ्या पाळीच्या नोंदीनुसार कोणती तपासणी (उदा. TSH, व्हिटॅमिन D, इन्सुलिन) करावी लागेल का?",
            "माझ्या दैनंदिन वेळापत्रकानुसार कोणते आहार व व्यायामाचे बदल उपयुक्त ठरतील?",
            "पुढील फॉलो-अपसाठी मी कधी यावे?",
        ],
        "hi": [
            "मेरे साइकिल रिकॉर्ड के अनुसार क्या मुझे TSH, विटामिन D या इंसुलिन जैसी जांच करानी चाहिए?",
            "मेरी दिनचर्या के अनुसार कौन से भोजन और व्यायाम बदलाव मददगार रहेंगे?",
            "अगली फॉलो-अप विज़िट कब रखनी चाहिए?",
        ],
    }

    return {
        "reply": "\n\n".join(answer_parts),
        "personal_context": context_summary,
        "sources": sources,
        "suggested_doctor_questions": suggested_questions.get(lang, suggested_questions["en"]),
        "disclaimer": DISCLAIMERS.get(lang, DISCLAIMERS["en"]),
    }


def generate_doctor_prep(db: Session, user: User, lang: str, visit_reason: str) -> Dict:
    cycles = db.query(MenstrualCycle).filter(MenstrualCycle.user_id == user.id).order_by(MenstrualCycle.start_date.desc()).limit(6).all()
    symptoms = db.query(SymptomLog).filter(SymptomLog.user_id == user.id).order_by(SymptomLog.log_date.desc()).limit(15).all()
    records = db.query(MedicalRecord).filter(MedicalRecord.user_id == user.id).order_by(MedicalRecord.report_date.desc()).limit(5).all()

    cycle_summary = []
    for idx, c in enumerate(cycles):
        length_str = ""
        if idx + 1 < len(cycles):
            diff = (c.start_date - cycles[idx + 1].start_date).days
            length_str = f" (Cycle interval: {diff} days)"
        cycle_summary.append(f"{c.start_date} | Flow: {c.flow_level} | Cramps: {c.cramps_severity}/5{length_str}")

    symptom_counts: Dict[str, List[int]] = {}
    for s in symptoms:
        label = s.custom_label or s.symptom_type.replace("_", " ").title()
        symptom_counts.setdefault(label, []).append(s.severity)

    symptom_summary = [
        f"{name}: logged {len(vals)}x (avg severity {round(sum(vals)/len(vals), 1)}/5)"
        for name, vals in symptom_counts.items()
    ]

    record_summary = [f"{r.report_date} - {r.title} ({r.report_type}): {r.observations or 'Uploaded'}" for r in records]

    questions = {
        "en": [
            "Do my recent cycle intervals and symptoms suggest any specific lab follow-up?",
            "Are there any nutrient deficiencies (Vitamin D, B12, Iron) we should check?",
            "What realistic 3-month goals should I focus on before my next visit?",
        ],
        "mr": [
            "माझ्या पाळीचे अंतर आणि लक्षणे पाहता काही विशेष तपासण्या करण्याची गरज आहे का?",
            "व्हिटॅमिन D, B12 किंवा लोहाची तपासणी करावी का?",
            "पुढील ३ महिन्यांसाठी मी कोणत्या मुख्य आरोग्य ध्येयांवर लक्ष केंद्रित करावे?",
        ],
        "hi": [
            "मेरे हालिया साइकिल अंतराल और लक्षणों के आधार पर क्या कोई विशेष जांच जरूरी है?",
            "क्या विटामिन D, B12 या आयरन की जांच करानी चाहिए?",
            "अगले 3 महीनों के लिए मुझे किन मुख्य स्वास्थ्य लक्ष्यों पर ध्यान देना चाहिए?",
        ],
    }

    return {
        "visit_reason": visit_reason,
        "patient_name": user.full_name,
        "generated_on": str(date.today()),
        "cycle_summary": cycle_summary,
        "symptom_summary": symptom_summary,
        "recent_reports": record_summary,
        "questions_for_doctor": questions.get(lang, questions["en"]),
        "disclaimer": DISCLAIMERS.get(lang, DISCLAIMERS["en"]),
    }


def summarize_medical_record(record: MedicalRecord, lang: str) -> Dict:
    obs = record.observations.strip() if record.observations else "No manual observations entered."
    if lang == "mr":
        summary = f"रिपोर्ट: {record.title} ({record.report_date}). नोंदवलेली निरीक्षणे: {obs}. कृपया प्रत्येक लॅब व्हॅल्यूचा अर्थ तुमच्या डॉक्टरांकडून समजावून घ्या."
    elif lang == "hi":
        summary = f"रिपोर्ट: {record.title} ({record.report_date}). दर्ज विवरण: {obs}. कृपया हर लैब मान का अर्थ अपने डॉक्टर से समझें।"
    else:
        summary = f"Report: {record.title} ({record.report_date}). Recorded observations: {obs}. Discuss reference ranges and next steps with your qualified doctor."

    return {
        "record_id": record.id,
        "title": record.title,
        "report_type": record.report_type,
        "report_date": str(record.report_date),
        "summary": summary,
        "disclaimer": DISCLAIMERS.get(lang, DISCLAIMERS["en"]),
    }

