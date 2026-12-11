from datetime import date, timedelta
from sqlalchemy.orm import Session
from .models import (
    DailyCheckin,
    EducationalArticle,
    FAQItem,
    HealthGoal,
    HealthProfile,
    JournalEntry,
    MealPlan,
    MedicalRecord,
    MenstrualCycle,
    Reminder,
    SymptomLog,
    User,
    WorkoutLog,
)
from .security import hash_password


SEED_ARTICLES = [
    {
        "slug": "understanding-pcos-basics",
        "category": "understanding_pcos",
        "title_en": "Understanding PCOS: What Happens in Your Body",
        "title_mr": "पीसीओएस (PCOS) समजून घेणे: शरीरात नेमके काय होते?",
        "title_hi": "पीसीओएस (PCOS) को समझें: शरीर में क्या होता है?",
        "summary_en": "A calm, science-based overview of Polycystic Ovary Syndrome, hormonal balance, and why early awareness helps.",
        "summary_mr": "पॉलीसिस्टिक ओव्हरी सिंड्रोम (PCOS), हार्मोनल संतुलन आणि लवकर काळजी घेण्याचे महत्त्व यांची सोप्या भाषेत माहिती.",
        "summary_hi": "पॉलीसिस्टिक ओवरी सिंड्रोम (PCOS), हार्मोनल संतुलन और समय पर देखभाल की सरल, वैज्ञानिक जानकारी।",
        "body_en": "Polycystic Ovary Syndrome (PCOS) is a common hormonal condition affecting 1 in 5 women of reproductive age in India. It involves an imbalance in reproductive hormones, insulin sensitivity, and ovulation rhythm. Diagnosis is typically evaluated by a doctor using the Rotterdam criteria (at least two of: irregular periods, elevated androgen signs/labs, or polycystic ovarian appearance on ultrasound). PCOS is manageable with sustainable nutrition, regular movement, stress care, and individualized medical guidance.",
        "body_mr": "पीसीओएस (PCOS) ही प्रजनन वयातील अनेक महिलांमध्ये आढळणारी एक सामान्य हार्मोनल स्थिती आहे. यामध्ये स्त्रीबीज तयार होण्याची प्रक्रिया, इन्सुलिन संवेदनशीलता आणि हार्मोन्सचे संतुलन बदलते. डॉक्टर साधारणपणे रॉटरडॅम निकषांनुसार (अनियमित पाळी, अँड्रोजन वाढण्याची लक्षणे किंवा सोनोग्राफीतील निरीक्षण) निदान करतात. संतुलित भारतीय आहार, नियमित चालणे-व्यायाम, पुरेशी झोप आणि डॉक्टरांच्या सल्ल्याने PCOS चांगल्या प्रकारे नियंत्रणात ठेवता येतो.",
        "body_hi": "पीसीओएस (PCOS) प्रजनन आयु की महिलाओं में एक आम हार्मोनल स्थिति है। इसमें ओव्यूलेशन की लय, इंसुलिन संवेदनशीलता और हार्मोन संतुलन प्रभावित होता है। डॉक्टर आमतौर पर रॉटरडैम मानदंड (अनियमित पीरियड्स, एंड्रोजन के लक्षण/जांच, या अल्ट्रासाउंड) के आधार पर मूल्यांकन करते हैं। संतुलित भारतीय भोजन, नियमित व्यायाम, तनाव प्रबंधन और डॉक्टर की सलाह से इसे संभाला जा सकता है।",
        "is_myth_fact": False,
        "reviewed_by": "Dr. Priya Deshmukh, MD (OB-GYN)",
        "reviewed_at": "2026-10-20",
    },
    {
        "slug": "pcos-symptoms-overview",
        "category": "symptoms",
        "title_en": "Common PCOS Symptoms & Why They Vary",
        "title_mr": "पीसीओएसची सामान्य लक्षणे आणि ती प्रत्येक स्त्रीमध्ये वेगळी का असतात?",
        "title_hi": "पीसीओएस के सामान्य लक्षण और हर महिला में इनके अलग होने के कारण",
        "summary_en": "Irregular cycles, acne, hair fall, facial hair, fatigue, and mood shifts explained without stigma.",
        "summary_mr": "अनियमित पाळी, मुरुम, केस गळती, चेहऱ्यावरील केस, थकवा आणि मूड बदल यामागील वैज्ञानिक कारणे.",
        "summary_hi": "अनियमित पीरियड्स, मुंहासे, बाल झड़ना, चेहरे के बाल, थकान और मूड बदलाव की वैज्ञानिक समझ।",
        "body_en": "Not every woman with PCOS has the same symptoms. Some notice irregular or delayed periods (cycles longer than 35 days), while others experience hormonal acne along the jawline, scalp hair thinning, unwanted facial hair (hirsutism), bloating, fatigue, or sleep disturbances. Tracking symptoms over 2–3 months helps your doctor see clear patterns rather than guessing.",
        "body_mr": "प्रत्येक स्त्रीमध्ये PCOS ची लक्षणे सारखी नसतात. काहींना पाळी उशिरा येणे (३५ दिवसांपेक्षा जास्त अंतर), तर काहींना मुरुम, केस गळणे, चेहऱ्यावर केस वाढणे, पोट फुगणे, थकवा किंवा झोपेच्या समस्या जाणवतात. २–३ महिने लक्षणांची नोंद ठेवल्यास डॉक्टरांना नेमके निदान व उपचार ठरवणे सोपे जाते.",
        "body_hi": "हर महिला में PCOS के लक्षण एक जैसे नहीं होते। कुछ को 35 दिनों से अधिक के अंतराल पर पीरियड्स आते हैं, तो कुछ को मुंहासे, बाल पतले होना, चेहरे पर बाल, सूजन, थकान या नींद की समस्या होती है। 2–3 महीने लक्षण ट्रैक करने से डॉक्टर को सही पैटर्न समझने में मदद मिलती है।",
        "is_myth_fact": False,
        "reviewed_by": "Dr. Priya Deshmukh, MD (OB-GYN)",
        "reviewed_at": "2026-10-22",
    },
    {
        "slug": "hormonal-health-insulin",
        "category": "hormonal_health",
        "title_en": "Hormonal Health: Insulin, Androgens & Cortisol",
        "title_mr": "हार्मोनल आरोग्य: इन्सुलिन, अँड्रोजन आणि कॉर्टिसोल यांचा संबंध",
        "title_hi": "हार्मोनल स्वास्थ्य: इंसुलिन, एंड्रोजन और कोर्टिसोल का संबंध",
        "summary_en": "How blood sugar steadiness and stress hormones influence ovarian signaling.",
        "summary_mr": "रक्तातील साखर आणि तणाव हार्मोन यांचा अंडाशयाच्या कार्यावर कसा परिणाम होतो.",
        "summary_hi": "ब्लड शुगर संतुलन और तनाव हार्मोन अंडाशय के कामकाज को कैसे प्रभावित करते हैं।",
        "body_en": "In many women with PCOS, cells become slightly resistant to insulin. Higher circulating insulin can signal the ovaries to produce more androgens, which may delay ovulation. Chronic stress raises cortisol, further nudging insulin resistance. Pairing fiber-rich Indian grains (jowar, bajra, whole wheat) with protein (dal, sprouts, paneer, curd, eggs) helps flatten sharp glucose spikes.",
        "body_mr": "PCOS असलेल्या अनेक महिलांमध्ये इन्सुलिन रेझिस्टन्स दिसतो. रक्तातील वाढलेले इन्सुलिन अंडाशयाला जास्त अँड्रोजन तयार करण्यास प्रवृत्त करू शकते. तसेच सततच्या तणावामुळे कॉर्टिसोल वाढते. ज्वारी-बाजरीची भाकरी, मूग-मटकीची उसळ, डाळ, दही किंवा पनीर यांसारखे फायबर व प्रथिनेयुक्त अन्न घेतल्यास साखरेची पातळी स्थिर राहण्यास मदत होते.",
        "body_hi": "PCOS वाली कई महिलाओं में इंसुलिन रेजिस्टेंस देखा जाता है। बढ़ा हुआ इंसुलिन अंडाशय को अधिक एंड्रोजन बनाने का संकेत दे सकता है, जिससे ओव्यूलेशन में देरी होती है। ज्वार-बाजरा की रोटी, दाल, अंकुरित अनाज, दही और पनीर जैसे फाइबर व प्रोटीन युक्त भोजन से ब्लड शुगर स्थिर रखने में मदद मिलती है।",
        "is_myth_fact": False,
        "reviewed_by": "Dr. Anjali Kulkarni, Endocrinologist",
        "reviewed_at": "2026-10-25",
    },
    {
        "slug": "indian-nutrition-pcos",
        "category": "nutrition",
        "title_en": "Balanced Indian & Maharashtrian Meals for PCOS",
        "title_mr": "पीसीओएससाठी संतुलित भारतीय आणि महाराष्ट्रीयन आहार",
        "title_hi": "पीसीओएस के लिए संतुलित भारतीय और महाराष्ट्रीयन आहार",
        "summary_en": "Everyday home-cooked foods like bhakri, usal, dal, and sabzi—without extreme dieting.",
        "summary_mr": "भाकरी, उसळ, डाळ-भाजी यांसारख्या घरगुती जेवणातून संतुलित पोषण—कोणत्याही कठीण डाएटशिवाय.",
        "summary_hi": "भाकरी, उसल, दाल और सब्जी जैसे रोज़मर्रा के घर के खाने से संतुलित पोषण—बिना किसी कठोर डाइटिंग के।",
        "body_en": "You do not need expensive imported superfoods to support PCOS. Traditional Indian meals are naturally supportive when balanced: pair 1 jowar/bajra bhakri or 2 phulkas with a generous katori of usal or dal, seasonal sabzi (methi, palak, bhendi, dudhi), and fresh buttermilk (taak). Eat at regular intervals, stay hydrated, and avoid guilt around food.",
        "body_mr": "PCOS साठी महागड्या परदेशी पदार्थांची गरज नसते. आपले नेहमीचे घरगुती महाराष्ट्रीयन जेवण अत्यंत उपयुक्त आहे: ज्वारी किंवा बाजरीची भाकरी, भरपूर मटकी/मूग उसळ किंवा वरण, पालेभाजी किंवा फळभाजी आणि ताक यांचा समतोल राखा. जेवणाच्या वेळा नियमित ठेवा आणि कोणत्याही अन्नाबद्दल अपराधीपणा बाळगू नका.",
        "body_hi": "PCOS के लिए महंगे विदेशी सुपरफूड की जरूरत नहीं है। पारंपरिक भारतीय थाली—ज्वार/बाजरा की भाकरी या रोटी, दाल या अंकुरित उसल, हरी मौसमी सब्जी और छाछ—बेहद लाभकारी है। नियमित समय पर खाएं और भोजन को लेकर कोई गिल्ट न रखें।",
        "is_myth_fact": False,
        "reviewed_by": "Dt. Sneha Joshi, Clinical Nutritionist",
        "reviewed_at": "2026-10-28",
    },
    {
        "slug": "gentle-exercise-pcos",
        "category": "exercise",
        "title_en": "Movement That Supports Hormones: Walking, Yoga & Strength",
        "title_mr": "हार्मोन्ससाठी उपयुक्त व्यायाम: चालणे, योगासने आणि स्ट्रेंथ ट्रेनिंग",
        "title_hi": "हार्मोन संतुलन के लिए व्यायाम: वॉक, योग और स्ट्रेंथ ट्रेनिंग",
        "summary_en": "Why consistent, joyful movement beats exhausting over-exercising.",
        "summary_mr": "अतिश्रम करण्यापेक्षा नियमित व आनंददायी चालणे, योगासने आणि हलके स्ट्रेंथ व्यायाम का प्रभावी ठरतात.",
        "summary_hi": "अत्यधिक थकाने वाले वर्कआउट के बजाय नियमित वॉक, योग और हल्की स्ट्रेंथ ट्रेनिंग क्यों बेहतर है।",
        "body_en": "Moderate, consistent activity—such as 30 minutes of brisk walking, Surya Namaskar, Baddha Konasana, Setu Bandhasana, and twice-weekly bodyweight strength exercises—improves insulin sensitivity and mood without spiking stress hormones. Start gently and build gradually.",
        "body_mr": "दररोज ३० मिनिटे वेगाने चालणे, सूर्यनमस्कार, बद्धकोणासन, सेतुबंधासन आणि आठवड्यातून २ वेळा हलके स्ट्रेंथ व्यायाम केल्यास इन्सुलिन संवेदनशीलता व मूड सुधारतो. सुरुवात हळूहळू व आपल्या क्षमतेनुसार करा.",
        "body_hi": "रोज़ 30 मिनट तेज़ चलना, सूर्य नमस्कार, बद्धकोणासन, सेतुबंधासन और सप्ताह में 2 बार हल्की स्ट्रेंथ ट्रेनिंग करने से इंसुलिन संवेदनशीलता और मूड बेहतर होता है। शुरुआत हमेशा सहज गति से करें।",
        "is_myth_fact": False,
        "reviewed_by": "Dr. Priya Deshmukh, MD (OB-GYN)",
        "reviewed_at": "2026-10-18",
    },
    {
        "slug": "mental-wellness-pcos",
        "category": "mental_wellness",
        "title_en": "Mental Wellness, Sleep & Stress Care in PCOS",
        "title_mr": "पीसीओएसमध्ये मानसिक आरोग्य, झोप आणि तणाव व्यवस्थापन",
        "title_hi": "पीसीओएस में मानसिक स्वास्थ्य, नींद और तनाव प्रबंधन",
        "summary_en": "Caring for emotional fatigue, anxiety, and sleep quality with kindness.",
        "summary_mr": "भावनिक थकवा, चिंता आणि झोपेच्या गुणवत्तेची काळजी कशी घ्यावी.",
        "summary_hi": "भावनात्मक थकान, चिंता और नींद की गुणवत्ता की देखभाल कैसे करें।",
        "body_en": "Women with PCOS experience higher rates of anxiety and emotional fatigue due to hormonal shifts and social pressure. Prioritizing 7–8 hours of sleep, 5 minutes of slow breathing (4-7-8 or box breathing), journaling, and speaking openly with a trusted doctor or counselor can make a meaningful difference.",
        "body_mr": "हार्मोनल बदल आणि सामाजिक दबावामुळे PCOS असलेल्या महिलांना चिंता किंवा थकवा जाणवू शकतो. दररोज ७–८ तास शांत झोप, ५ मिनिटे दीर्घ श्वसन (प्राणायाम), डायरी लेखन आणि आवश्यकतेनुसार समुपदेशकांचा सल्ला घेणे खूप मदत करते.",
        "body_hi": "हार्मोनल बदलावों के कारण PCOS में चिंता और थकान महसूस होना आम है। रोज़ 7–8 घंटे की नींद, 5 मिनट गहरी सांस लेने का अभ्यास, जर्नलिंग और जरूरत पड़ने पर डॉक्टर या काउंसलर से बात करना बहुत मददगार होता है।",
        "is_myth_fact": False,
        "reviewed_by": "Dr. Meera Patwardhan, Psychologist",
        "reviewed_at": "2026-10-19",
    },
    {
        "slug": "medical-tests-diagnosis",
        "category": "medical_tests",
        "title_en": "Medical Tests & Diagnosis Explained Simply",
        "title_mr": "पीसीओएससाठीच्या वैद्यकीय तपासण्या आणि निदान समजून घ्या",
        "title_hi": "पीसीओएस की मेडिकल जांच और निदान को सरल भाषा में समझें",
        "summary_en": "What LH/FSH, TSH, prolactin, fasting insulin, and pelvic ultrasound look for.",
        "summary_mr": "LH/FSH, थायरॉईड (TSH), प्रोलॅक्टिन, फास्टिंग इन्सुलिन आणि सोनोग्राफी कशासाठी केले जातात.",
        "summary_hi": "LH/FSH, थायरॉइड (TSH), प्रोलैक्टिन, फास्टिंग इंसुलिन और अल्ट्रासाउंड जांच क्यों की जाती है।",
        "body_en": "Doctors often order blood tests (TSH, Prolactin, LH, FSH, Total/Free Testosterone, Fasting Glucose/Insulin, Lipid Profile, Vitamin D/B12) to rule out other conditions with similar symptoms and understand metabolic health. Always review lab values with your gynecologist or endocrinologist—never self-diagnose from a single number.",
        "body_mr": "डॉक्टर इतर हार्मोनल स्थिती तपासण्यासाठी TSH, प्रोलॅक्टिन, LH/FSH, टेस्टोस्टेरॉन, रक्तातील साखर/इन्सुलिन आणि व्हिटॅमिन D/B12 या तपासण्या सुचवू शकतात. केवळ एका रिपोर्टवरून स्वतः निष्कर्ष काढू नका; नेहमी डॉक्टरांशी चर्चा करा.",
        "body_hi": "डॉक्टर अन्य हार्मोनल स्थितियों को जांचने के लिए TSH, प्रोलैक्टिन, LH/FSH, टेस्टोस्टेरोन, फास्टिंग शुगर/इंसुलिन और विटामिन D/B12 टेस्ट लिख सकते हैं। केवल एक रिपोर्ट देखकर खुद निष्कर्ष न निकालें; हमेशा अपने डॉक्टर से चर्चा करें।",
        "is_myth_fact": False,
        "reviewed_by": "Dr. Anjali Kulkarni, Endocrinologist",
        "reviewed_at": "2026-10-21",
    },
    {
        "slug": "treatment-options-explained",
        "category": "treatment_options",
        "title_en": "Treatment Options Explained: Lifestyle & Medical Care",
        "title_mr": "पीसीओएस उपचार पर्याय: जीवनशैली आणि वैद्यकीय उपचार",
        "title_hi": "पीसीओएस उपचार विकल्प: जीवनशैली और चिकित्सकीय देखभाल",
        "summary_en": "An overview of first-line lifestyle support and doctor-prescribed medical options.",
        "summary_mr": "प्रथम टप्प्यातील जीवनशैलीतील बदल आणि डॉक्टरांच्या सल्ल्याने दिले जाणारे उपचार यांची माहिती.",
        "summary_hi": "जीवनशैली में बदलाव और डॉक्टर द्वारा सुझाए जाने वाले चिकित्सा विकल्पों की जानकारी।",
        "body_en": "First-line PCOS care starts with sustainable nutrition, regular physical activity, sleep, and stress support. Depending on your goals (cycle regulation, acne/hair care, metabolic support, or fertility), a doctor may prescribe targeted medications. Never start, stop, or alter prescription doses without consulting your doctor.",
        "body_mr": "PCOS व्यवस्थापनाची सुरुवात संतुलित आहार, नियमित व्यायाम आणि झोपेपासून होते. तुमच्या गरजेनुसार (पाळी नियमित करणे, त्वचा/केसांची काळजी किंवा गर्भधारणेचे नियोजन) डॉक्टर योग्य औषधे देऊ शकतात. डॉक्टरांच्या सल्ल्याशिवाय कोणतेही औषध सुरू किंवा बंद करू नका.",
        "body_hi": "PCOS देखभाल की शुरुआत संतुलित भोजन, नियमित व्यायाम और अच्छी नींद से होती है। आपकी स्वास्थ्य प्राथमिकताओं के अनुसार डॉक्टर उचित दवाएं लिख सकते हैं। डॉक्टर की सलाह के बिना कोई भी दवा शुरू, बंद या डोज़ में बदलाव न करें।",
        "is_myth_fact": False,
        "reviewed_by": "Dr. Priya Deshmukh, MD (OB-GYN)",
        "reviewed_at": "2026-10-24",
    },
    {
        "slug": "myth-fact-weight-only",
        "category": "myths_facts",
        "title_en": "Myth vs Fact: Does PCOS Only Affect Higher-Weight Women?",
        "title_mr": "गैरसमज आणि सत्य: पीसीओएस फक्त वजन जास्त असलेल्या महिलांनाच होतो का?",
        "title_hi": "मिथक बनाम तथ्य: क्या PCOS केवल अधिक वजन वाली महिलाओं को होता है?",
        "summary_en": "Busting weight stigma around PCOS.",
        "summary_mr": "पीसीओएस आणि वजनाबद्दलचे गैरसमज दूर करा.",
        "summary_hi": "PCOS और वजन से जुड़े मिथकों की सच्चाई।",
        "body_en": "PCOS affects women of all body sizes. Lean PCOS is well-documented medically. Focus on metabolic health, energy, and nourishment rather than body shaming.",
        "body_mr": "PCOS कोणत्याही शरीरयष्टीच्या स्त्रीला होऊ शकतो. बारीक शरीरयष्टी असलेल्या महिलांमध्येही (Lean PCOS) तो आढळतो.",
        "body_hi": "PCOS किसी भी शरीर के आकार की महिला को हो सकता है। दुबली महिलाओं में भी 'लीन PCOS' देखा जाता है।",
        "is_myth_fact": True,
        "myth_en": "Only women with higher body weight get PCOS, and losing weight is the only solution.",
        "myth_mr": "फक्त वजन जास्त असलेल्या महिलांनाच PCOS होतो आणि वजन कमी करणे हाच एकमेव उपाय आहे.",
        "myth_hi": "केवल अधिक वजन वाली महिलाओं को ही PCOS होता है और वजन घटाना ही एकमात्र उपाय है।",
        "fact_en": "Women of every body size can have PCOS. Sustainable nourishment, sleep, stress care, and medical guidance matter for everyone—without weight shaming.",
        "fact_mr": "कोणत्याही वजनाच्या महिलेला PCOS होऊ शकतो. सर्वांसाठीच संतुलित आहार, झोप, ताण नियंत्रण आणि डॉक्टरांचा सल्ला महत्त्वाचा असतो.",
        "fact_hi": "किसी भी वजन की महिला को PCOS हो सकता है। हर किसी के लिए संतुलित पोषण, नींद, तनाव देखभाल और डॉक्टर का मार्गदर्शन जरूरी है।",
        "reviewed_by": "Dr. Priya Deshmukh, MD (OB-GYN)",
        "reviewed_at": "2026-10-26",
    },
    {
        "slug": "myth-fact-pregnancy",
        "category": "myths_facts",
        "title_en": "Myth vs Fact: Can Women with PCOS Never Conceive?",
        "title_mr": "गैरसमज आणि सत्य: पीसीओएस असल्यास गर्भधारणा होऊ शकत नाही का?",
        "title_hi": "मिथक बनाम तथ्य: क्या PCOS होने पर गर्भधारण संभव नहीं है?",
        "summary_en": "Clarifying fertility facts with evidence-based reassurance.",
        "summary_mr": "प्रजनन क्षमतेबाबतचे शास्त्रीय सत्य जाणून घ्या.",
        "summary_hi": "प्रजनन स्वास्थ्य से जुड़ा वैज्ञानिक तथ्य जानें।",
        "body_en": "Many women with PCOS conceive naturally or with simple, doctor-guided ovulation support.",
        "body_mr": "PCOS असलेल्या अनेक महिला नैसर्गिकरीत्या किंवा डॉक्टरांच्या साध्या मार्गदर्शनाने आई होऊ शकतात.",
        "body_hi": "PCOS वाली कई महिलाएं प्राकृतिक रूप से या डॉक्टर की सरल देखभाल से गर्भधारण कर सकती हैं।",
        "is_myth_fact": True,
        "myth_en": "Having PCOS means you can never become pregnant.",
        "myth_mr": "PCOS असल्यास कधीही गर्भधारणा होऊ शकत नाही.",
        "myth_hi": "PCOS होने का मतलब है कि आप कभी माँ नहीं बन सकतीं।",
        "fact_en": "PCOS can make ovulation irregular, not impossible. Most women with PCOS can conceive with timely medical guidance and lifestyle support.",
        "fact_mr": "PCOS मध्ये स्त्रीबीज सुटण्याची प्रक्रिया अनियमित होऊ शकते, अशक्य नाही. योग्य वैद्यकीय मार्गदर्शनाने बहुतांश महिलांना गर्भधारणा होऊ शकते.",
        "fact_hi": "PCOS में ओव्यूलेशन अनियमित हो सकता है, असंभव नहीं। सही चिकित्सा मार्गदर्शन से अधिकांश महिलाएं गर्भधारण कर सकती हैं।",
        "reviewed_by": "Dr. Priya Deshmukh, MD (OB-GYN)",
        "reviewed_at": "2026-10-26",
    },
]

SEED_FAQS = [
    {
        "category": "platform",
        "question_en": "Is PCOS CARE+ AI really 100% free?",
        "question_mr": "PCOS CARE+ AI खरोखरच १००% मोफत आहे का?",
        "question_hi": "क्या PCOS CARE+ AI वास्तव में 100% मुफ्त है?",
        "answer_en": "Yes. Every feature—cycle tracking, symptom charts, Marathi/Hindi/English AI assistant, Indian diet planner, medical record vault, and PDF doctor summaries—is 100% free with no subscriptions or hidden paywalls.",
        "answer_mr": "होय! पाळी ट्रॅकर, लक्षणे तक्ता, मराठी/हिंदी/इंग्रजी AI सहाय्यक, भारतीय आहार नियोजन, मेडिकल रिपोर्ट व्हॉल्ट आणि डॉक्टर समरी PDF हे सर्व फिचर्स कायमचे १००% मोफत आहेत.",
        "answer_hi": "हाँ! पीरियड ट्रैकर, लक्षण चार्ट, मराठी/हिंदी/अंग्रेज़ी AI सहायक, भारतीय डाइट प्लानर, मेडिकल रिकॉर्ड और PDF डॉक्टर रिपोर्ट—सभी सुविधाएं हमेशा के लिए 100% मुफ्त हैं।",
        "sort_order": 1,
    },
    {
        "category": "medical_safety",
        "question_en": "Can the AI PCOS Assistant diagnose PCOS or prescribe medicines?",
        "question_mr": "AI सहाय्यक पीसीओएसचे निदान करू शकतो का किंवा औषधे लिहून देऊ शकतो का?",
        "question_hi": "क्या AI सहायक PCOS का निदान कर सकता है या दवाएं लिख सकता है?",
        "answer_en": "No. The AI Assistant provides educational information, helps you understand your tracked patterns, and prepares questions for your doctor. It never diagnoses diseases, prescribes medicines, or alters dosages.",
        "answer_mr": "नाही. AI सहाय्यक केवळ शैक्षणिक माहिती देतो, तुमच्या नोंदी समजून घेण्यास मदत करतो आणि डॉक्टरांसाठी प्रश्न तयार करतो. तो निदान करत नाही किंवा औषधे सुचवत नाही.",
        "answer_hi": "नहीं। AI सहायक केवल शैक्षिक जानकारी देता है, आपके रिकॉर्ड समझने में मदद करता है और डॉक्टर के लिए प्रश्न तैयार करता है। यह न तो निदान करता है और न ही दवाएं लिखता है।",
        "sort_order": 2,
    },
    {
        "category": "privacy",
        "question_en": "Who can see my menstrual cycle logs and medical reports?",
        "question_mr": "माझ्या पाळीच्या नोंदी आणि मेडिकल रिपोर्ट्स कोण पाहू शकते?",
        "question_hi": "मेरे पीरियड लॉग और मेडिकल रिपोर्ट कौन देख सकता है?",
        "answer_en": "Only you. Your health records are private to your authenticated account. Administrators cannot access your personal health logs or uploaded reports, and we never sell health data.",
        "answer_mr": "फक्त तुम्ही! तुमच्या आरोग्याच्या नोंदी आणि रिपोर्ट्स पूर्णपणे खाजगी आहेत. अ‍ॅडमिन सुद्धा तुमचे खाजगी रिपोर्ट्स पाहू शकत नाहीत.",
        "answer_hi": "केवल आप। आपके स्वास्थ्य रिकॉर्ड और मेडिकल रिपोर्ट पूरी तरह निजी हैं। एडमिन भी आपके निजी स्वास्थ्य डेटा को नहीं देख सकते।",
        "sort_order": 3,
    },
    {
        "category": "cycles",
        "question_en": "How accurate are future period predictions for PCOS?",
        "question_mr": "पीसीओएसमध्ये पुढील पाळीचा अंदाज किती अचूक असतो?",
        "question_hi": "PCOS में अगले पीरियड का अनुमान कितना सटीक होता है?",
        "answer_en": "In PCOS, cycle lengths naturally vary. Our tracker only shows an estimated window after you log at least two cycles, and clearly marks it as a statistical estimate—not a medical conclusion.",
        "answer_mr": "PCOS मध्ये पाळीची तारीख बदलू शकते. किमान २ पाळ्या नोंदवल्यानंतरच अ‍ॅप केवळ अंदाजित तारीख दाखवते आणि तो वैद्यकीय निष्कर्ष नसल्याचे स्पष्ट करते.",
        "answer_hi": "PCOS में साइकिल की लंबाई बदल सकती है। कम से कम 2 साइकिल लॉग करने के बाद ही ऐप एक अनुमानित तारीख दिखाता है और यह स्पष्ट करता है कि यह चिकित्सीय निष्कर्ष नहीं है।",
        "sort_order": 4,
    },
]


def seed_database(db: Session) -> None:
    if db.query(EducationalArticle).count() == 0:
        for item in SEED_ARTICLES:
            db.add(EducationalArticle(**item))
        db.commit()

    if db.query(FAQItem).count() == 0:
        for faq in SEED_FAQS:
            db.add(FAQItem(**faq))
        db.commit()

    admin = db.query(User).filter(User.email == "admin@pcoscare.in").first()
    if not admin:
        admin = User(
            email="admin@pcoscare.in",
            password_hash=hash_password("AdminCare@2026"),
            full_name="PCOS CARE+ Editorial Admin",
            role="admin",
            language="en",
            age_group="25-34",
            is_adult_confirmed=True,
            consent_health_data=True,
            consent_ai_context=False,
            onboarding_completed=True,
        )
        db.add(admin)
        db.commit()

    demo = db.query(User).filter(User.email == "asha@pcoscare.in").first()
    if not demo:
        demo = User(
            email="asha@pcoscare.in",
            password_hash=hash_password("AshaCare@2026"),
            full_name="Asha Patil",
            role="user",
            language="mr",
            age_group="25-34",
            is_adult_confirmed=True,
            consent_health_data=True,
            consent_ai_context=True,
            onboarding_completed=True,
        )
        db.add(demo)
        db.flush()

        today = date.today()
        db.add(
            HealthProfile(
                user_id=demo.id,
                age=26,
                weight_kg=58.5,
                average_cycle_length=34,
                last_period_start=today - timedelta(days=18),
                dietary_preference="veg",
                activity_level="beginner",
                primary_goals="Regularize cycle tracking,Manage fatigue & acne,Follow Maharashtrian balanced meals",
            )
        )

        # Seed 3 cycles
        db.add_all([
            MenstrualCycle(user_id=demo.id, start_date=today - timedelta(days=86), end_date=today - timedelta(days=81), flow_level="moderate", cramps_severity=3, pain_notes="Mild lower back ache on day 1"),
            MenstrualCycle(user_id=demo.id, start_date=today - timedelta(days=52), end_date=today - timedelta(days=47), flow_level="heavy", cramps_severity=4, pain_notes="Needed warm compress"),
            MenstrualCycle(user_id=demo.id, start_date=today - timedelta(days=18), end_date=today - timedelta(days=13), flow_level="moderate", cramps_severity=2, pain_notes="Better after regular walking"),
        ])

        # Seed 7 days of checkins
        for i in range(6, -1, -1):
            db.add(
                DailyCheckin(
                    user_id=demo.id,
                    checkin_date=today - timedelta(days=i),
                    mood_score=3 + (i % 3 == 0),
                    energy_score=3 + (i % 2),
                    stress_score=2 + (i % 2),
                    sleep_hours=7.0 + (0.5 if i % 2 == 0 else 0.0),
                    water_glasses=6 + (i % 3),
                    activity_minutes=25 + (i % 3) * 10,
                    notes="Morning walk and home-cooked lunch",
                )
            )

        # Seed symptoms
        db.add_all([
            SymptomLog(user_id=demo.id, log_date=today - timedelta(days=10), symptom_type="acne", severity=3, notes="Jawline breakouts"),
            SymptomLog(user_id=demo.id, log_date=today - timedelta(days=7), symptom_type="fatigue", severity=4, notes="Afternoon tiredness"),
            SymptomLog(user_id=demo.id, log_date=today - timedelta(days=4), symptom_type="bloating", severity=2, notes="Mild after dinner"),
            SymptomLog(user_id=demo.id, log_date=today - timedelta(days=2), symptom_type="hair_fall", severity=3, notes="During combing"),
            SymptomLog(user_id=demo.id, log_date=today - timedelta(days=1), symptom_type="acne", severity=2, notes="Improving"),
        ])

        # Seed meal plans
        db.add_all([
            MealPlan(user_id=demo.id, day_of_week="Monday", meal_slot="breakfast", dish_name="Kanda Poha with Peanuts & Curry Leaves", diet_type="veg", region_tag="Maharashtrian"),
            MealPlan(user_id=demo.id, day_of_week="Monday", meal_slot="lunch", dish_name="Jowar Bhakri + Matki Usal + Methi Sabzi + Taak", diet_type="veg", region_tag="Maharashtrian"),
            MealPlan(user_id=demo.id, day_of_week="Monday", meal_slot="snack", dish_name="Roasted Makhana & 1 Seasonal Guava", diet_type="veg", region_tag="Indian"),
            MealPlan(user_id=demo.id, day_of_week="Monday", meal_slot="dinner", dish_name="Moong Dal Khichdi + Cucumber Koshimbir", diet_type="veg", region_tag="Maharashtrian"),
        ])

        # Seed workouts
        db.add_all([
            WorkoutLog(user_id=demo.id, workout_date=today - timedelta(days=3), category="walking", title="Morning Brisk Walk", duration_minutes=30, intensity="moderate"),
            WorkoutLog(user_id=demo.id, workout_date=today - timedelta(days=1), category="yoga", title="PCOS Gentle Yoga & Surya Namaskar", duration_minutes=25, intensity="gentle"),
        ])

        # Seed journal
        db.add(
            JournalEntry(
                user_id=demo.id,
                entry_date=today - timedelta(days=1),
                mood="hopeful",
                stress_level=2,
                sleep_hours=7.5,
                title="Feeling steadier this week",
                content="Evening walks and regular dinner timing helped my sleep quality.",
            )
        )

        # Seed goals & reminders
        db.add_all([
            HealthGoal(user_id=demo.id, title="Walk 30 mins 5 days a week", category="fitness", target_value="5 days/week", current_value="3 days", status="active"),
            HealthGoal(user_id=demo.id, title="Drink 8 glasses of water daily", category="nutrition", target_value="8 glasses", current_value="7 glasses", status="active"),
        ])

        db.add_all([
            Reminder(user_id=demo.id, reminder_type="checkin", title="Evening Daily Health Check-in", schedule_time="20:30", frequency="daily"),
            Reminder(user_id=demo.id, reminder_type="water", title="Mid-day Hydration & Taak Reminder", schedule_time="13:00", frequency="daily"),
            Reminder(user_id=demo.id, reminder_type="appointment", title="Gynecologist Follow-up Visit", schedule_time="11:00", frequency="once", notes="Bring Smart Doctor Prep PDF"),
        ])

        db.add(
            MedicalRecord(
                user_id=demo.id,
                report_type="hormone",
                title="Baseline Thyroid & Hormone Panel",
                report_date=today - timedelta(days=45),
                observations="TSH 2.4 mIU/L, Fasting Insulin 11.2 uIU/mL, Vitamin D 22 ng/mL (discuss Vitamin D with doctor).",
                metrics_json='{"TSH":"2.4 mIU/L","Fasting Insulin":"11.2 uIU/mL","Vitamin D":"22 ng/mL"}',
            )
        )

        db.commit()

