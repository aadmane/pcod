from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
IMG_HERO = ROOT / "frontend" / "images" / "village_women_hero.jpg"
IMG_BA = ROOT / "frontend" / "images" / "before_after_progress.jpg"
OUT_PPT = ROOT / "PCOS_CARE_AI_Marathi_Presentation.pptx"

C_PRIMARY = RGBColor(0x76, 0x56, 0xC8)
C_PRIMARY_DARK = RGBColor(0x5D, 0x3F, 0xA9)
C_SECONDARY = RGBColor(0xD9, 0xC7, 0xFA)
C_SOFT = RGBColor(0xF3, 0xEE, 0xFC)
C_BG = RGBColor(0xFA, 0xF9, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_ACCENT = RGBColor(0x2C, 0x9C, 0x8A)
C_ACCENT_SOFT = RGBColor(0xE6, 0xF6, 0xF3)
C_TEXT = RGBColor(0x25, 0x22, 0x38)
C_MUTED = RGBColor(0x5C, 0x57, 0x75)
C_WARN_BG = RGBColor(0xFF, 0xF9, 0xEC)

FONT_NAME = "Noto Sans Devanagari"


def set_bg(slide, color=C_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title_text, tag_text=""):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_PRIMARY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.18), Inches(9.8), Inches(0.7))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = FONT_NAME
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    if tag_text:
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.5), Inches(0.28), Inches(2.35), Inches(0.48))
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_ACCENT
        pill.line.fill.background()
        ptf = pill.text_frame
        pp = ptf.paragraphs[0]
        pp.text = tag_text
        pp.alignment = PP_ALIGN.CENTER
        pp.font.name = FONT_NAME
        pp.font.size = Pt(12)
        pp.font.bold = True
        pp.font.color.rgb = C_WHITE


def add_card(slide, left, top, width, height, title, bullets, bg_color=C_WHITE, border_color=C_SECONDARY, title_color=C_PRIMARY_DARK):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.5)

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.16), Inches(width - 0.44), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = FONT_NAME
    p0.font.size = Pt(16)
    p0.font.bold = True
    p0.font.color.rgb = title_color
    p0.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"• {b}"
        p.font.name = FONT_NAME
        p.font.size = Pt(13.5)
        p.font.color.rgb = C_TEXT
        p.space_after = Pt(5)


def add_notes(slide, text):
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1: Title Slide
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_SOFT)
    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(0.8), Inches(4.6), Inches(0.48))
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_ACCENT
    badge.line.fill.background()
    bp = badge.text_frame.paragraphs[0]
    bp.text = "१००% मोफत • मराठी • हिंदी • English"
    bp.alignment = PP_ALIGN.CENTER
    bp.font.name = FONT_NAME
    bp.font.size = Pt(13)
    bp.font.bold = True
    bp.font.color.rgb = C_WHITE

    tb1 = s1.shapes.add_textbox(Inches(0.7), Inches(1.55), Inches(6.6), Inches(4.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.text = "PCOS CARE+ AI"
    p.font.name = FONT_NAME
    p.font.size = Pt(42)
    p.font.bold = True
    p.font.color.rgb = C_PRIMARY_DARK

    p2 = tf1.add_paragraph()
    p2.text = "गावातील आणि शहरातील प्रत्येक महिलेसाठी\nसोपा, सुरक्षित आणि मराठीतला आरोग्य सोबती"
    p2.font.name = FONT_NAME
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = C_TEXT
    p2.space_before = Pt(12)

    p3 = tf1.add_paragraph()
    p3.text = "\nसादरकर्ता: महिला आरोग्य व तंत्रज्ञान प्रकल्प (PCOS CARE+ AI)"
    p3.font.name = FONT_NAME
    p3.font.size = Pt(14)
    p3.font.color.rgb = C_MUTED

    if IMG_HERO.exists():
        s1.shapes.add_picture(str(IMG_HERO), Inches(7.55), Inches(1.1), width=Inches(5.15))

    add_notes(s1, "नमस्कार! मी आज तुमच्यासमोर 'PCOS CARE+ AI' हा प्रकल्प सादर करत आहे. ही केवळ एक वेबसाईट नाही, तर आपल्या गावातील आणि शहरातील लाखो बहिणींच्या आरोग्यासाठी बनवलेला एक मोफत मराठी सोबती आहे.")

    # SLIDE 2: Story
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header(s2, "एक खरी कथा: आशा ताईचा प्रवास", "समस्या समजून घ्या")
    add_card(s2, 0.7, 1.45, 5.8, 5.3, "गावच्या आशा ताईची अडचण (वय २४)", [
        "मागील ३–४ महिन्यांपासून पाळी अनियमित येत आहे.",
        "चेहऱ्यावर मुरुम, केस गळणे आणि दिवसभर थकवा जाणवतो.",
        "घरात कामाचा व्याप आणि गावात स्त्रीरोगतज्ज्ञ दूर आहेत.",
        "मोबाईलवरची आरोग्य अ‍ॅप्स इंग्रजीत व महागड्या फीची आहेत.",
        "काय खावे, कोणता व्यायाम करावा आणि डॉक्टरांना काय सांगावे हे कळत नाही."
    ], bg_color=C_WARN_BG, border_color=C_PRIMARY)
    add_card(s2, 6.85, 1.45, 5.8, 5.3, "याचा परिणाम काय होतो?", [
        "भीती, गोंधळ आणि मानसिक ताण वाढतो.",
        "गैरसमजांमुळे घरगुती उपचार किंवा चुकीचे सल्ले घेतले जातात.",
        "डॉक्टरांकडे गेल्यावर मागच्या ३ महिन्यांच्या तारखा आठवत नाहीत.",
        "वेळेवर निदान न झाल्यामुळे मधुमेह आणि हार्मोनल त्रास वाढतो."
    ], bg_color=C_WHITE, border_color=C_ACCENT, title_color=C_ACCENT)
    add_notes(s2, "कल्पना करा आशा ताईची — महाराष्ट्रातील एका गावातील २४ वर्षांची तरुणी. तिला पाळी उशिरा येते, थकवा येतो, पण इंग्रजी अ‍ॅप्स तिला समजत नाहीत आणि महागडे प्लॅन परवडत नाहीत. ही एकटी आशा ताईची नाही, तर कोट्यवधी महिलांची गोष्ट आहे.")

    # SLIDE 3: Evidence & Research
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header(s3, "ही समस्या खरी आणि गंभीर आहे: वैज्ञानिक पुरावे", "WHO & ICMR डेटा")
    add_card(s3, 0.7, 1.45, 3.8, 4.3, "जागतिक आरोग्य संघटना (WHO)", [
        "जगातील १०% ते १३% महिलांना PCOS आहे.",
        "सुमारे ७०% महिलांचे वेळेवर निदानच होत नाही!",
        "दक्षिण-पूर्व आशियात हे प्रमाण ~१४.३% आहे."
    ], bg_color=C_WHITE, border_color=C_PRIMARY)
    add_card(s3, 4.75, 1.45, 3.8, 4.3, "भारत व ICMR संशोधन", [
        "भारतात ३.८% ते २५%+ महिलांमध्ये PCOS आढळतो.",
        "७०% ते ८०% महिलांमध्ये इन्सुलिन रेझिस्टन्स दिसतो.",
        "ताण, बदललेली जीवनशैली आणि माहितीचा अभाव हे मुख्य कारण आहे."
    ], bg_color=C_SOFT, border_color=C_PRIMARY)
    add_card(s3, 8.8, 1.45, 3.85, 4.3, "आपली खरी गरज", [
        "मातृभाषेत (मराठी/हिंदी) सोपे मार्गदर्शन.",
        "कोणतीही फी न घेणारे मोफत साधन.",
        "भारतीय घरगुती आहारावर आधारित उपाय."
    ], bg_color=C_ACCENT_SOFT, border_color=C_ACCENT, title_color=C_ACCENT)

    foot3 = s3.shapes.add_textbox(Inches(0.7), Inches(6.15), Inches(12.0), Inches(0.6))
    fp3 = foot3.text_frame.paragraphs[0]
    fp3.text = "स्रोत: World Health Organization (WHO) PCOS Fact Sheet & Indian Council of Medical Research (ICMR) Task Force Studies."
    fp3.font.name = FONT_NAME
    fp3.font.size = Pt(12)
    fp3.font.color.rgb = C_MUTED
    add_notes(s3, "हा प्रश्न केवळ भावनेचा नाही तर विज्ञानाचा आहे. WHO च्या अहवालानुसार १० ते १३ टक्के महिलांना PCOS आहे आणि ७० टक्के महिलांचे निदानच होत नाही. ICMR च्या अभ्यासानुसार भारतात ३.८% ते २५% पर्यंत महिलांना हा त्रास होतो.")

    # SLIDE 4: Solution Overview
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header(s4, "आमचे उत्तर: PCOS CARE+ AI (३ सोपे टप्पे)", "१००% मोफत")
    add_card(s4, 0.7, 1.6, 3.8, 4.8, "१. रोजची सोपी नोंद", [
        "फक्त एका बटणावर: 'छान / ठीक / त्रास'.",
        "पाळीची तारीख आणि लक्षणे सोप्या मराठीत लिहा.",
        "कमी-जास्त आकडे नाहीत — साधे शब्द!"
    ])
    add_card(s4, 4.75, 1.6, 3.8, 4.8, "२. त्रासानुसार घरगुती उपाय", [
        "लक्षण नोंदवताच त्यानुसार भारतीय आहार आपोआप सुचवला जातो.",
        "प्रत्येक त्रासासाठी योगासनाचा फोटो व सोपी पद्धत.",
        "मराठी AI ताईला कधीही प्रश्न विचारा."
    ], bg_color=C_SOFT)
    add_card(s4, 8.8, 1.6, 3.85, 4.8, "३. प्रगती आणि डॉक्टर कागद", [
        "आठवड्याची प्रगती पट्टी आणि आलेख.",
        "त्रास कमी होत आहे का ते स्वतः पहा.",
        "एका क्लिकवर डॉक्टरांसाठी PDF रिपोर्ट तयार."
    ], bg_color=C_ACCENT_SOFT, border_color=C_ACCENT, title_color=C_ACCENT)
    add_notes(s4, "यावर उपाय म्हणून आम्ही PCOS CARE+ AI तयार केले आहे. यात फक्त तीन सोपे टप्पे आहेत: रोजची नोंद, त्रासानुसार घरगुती आहार व योगा फोटो, आणि डॉक्टरांकडे जाताना एका क्लिकवर PDF रिपोर्ट!")

    # SLIDE 5: Comparison Table (Why Best)
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header(s5, "बाकी अ‍ॅप्सपेक्षा PCOS CARE+ AI सर्वोत्तम का आहे?", "तुलना")
    rows, cols = 7, 3
    table_shape = s5.shapes.add_table(rows, cols, Inches(0.7), Inches(1.4), Inches(11.9), Inches(5.4))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(3.2)
    tbl.columns[1].width = Inches(4.2)
    tbl.columns[2].width = Inches(4.5)

    headers = ["वैशिष्ट्य", "इतर प्रचलित अ‍ॅप्स", "PCOS CARE+ AI (आमची वेबसाईट)"]
    data = [
        ["भाषा", "प्रामुख्याने इंग्रजी (ग्रामीण भागात अवघड)", "पूर्ण मराठी + हिंदी + English"],
        ["किंमत", "₹५००–₹२,०००/महिना पेड प्लॅन", "कायमचे १००% मोफत (कोणतीही फी नाही)"],
        ["आहार नियोजन", "परदेशी व महागडे पदार्थ", "भाकरी, उसळ, पोहे, डाळ, ताक (महाराष्ट्रीयन)"],
        ["लक्षण → आहार व योगा", "फक्त नोंद ठेवतात, उपाय नाही", "लक्षण जोडताच आहार + योगा फोटो मिळतो"],
        ["AI सहाय्यक", "महागड्या प्लॅनमध्ये किंवा इंग्रजीत", "मराठी-प्रथम RAG AI ताई (सुरक्षित सल्ल्यासह)"],
        ["गोपनीयता", "जाहिराती व डेटा शेअरिंगची भीती", "पूर्ण खाजगी — अ‍ॅडमिनलाही रिपोर्ट्स दिसत नाहीत"],
    ]
    for c_idx, h in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_PRIMARY_DARK if c_idx == 2 else C_PRIMARY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_NAME
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = C_WHITE

    for r_idx, row in enumerate(data, start=1):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_ACCENT_SOFT if c_idx == 2 else (C_WHITE if r_idx % 2 == 1 else C_SOFT)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_NAME
            p.font.size = Pt(13)
            p.font.bold = (c_idx == 2 or c_idx == 0)
            p.font.color.rgb = C_TEXT
    add_notes(s5, "इतर अ‍ॅप्सपेक्षा आमचे अ‍ॅप का वेगळे आहे? कारण इतर अ‍ॅप्स इंग्रजीत असतात, पैसे घेतात आणि परदेशी डाएट सांगतात. आमचे PCOS CARE+ AI पूर्ण मराठीत आहे, १००% मोफत आहे, भाकरी-उसळसारखा घरगुती आहार देते आणि त्रासानुसार योगा फोटो सुद्धा दाखवते.")

    # SLIDE 6: Symptom -> Diet & Yoga
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header(s6, "लक्षणानुसार खास भारतीय आहार आणि योगा फोटो", "स्मार्ट काळजी")
    add_card(s6, 0.7, 1.45, 5.8, 2.5, "✨ मुरुम / चेहऱ्यावर केस", [
        "आहार: ज्वारीची भाकरी + मटकी उसळ + मेथी भाजी + ताक",
        "योगा: भुजंगासन व बद्धकोणासन (रोज १० मिनिटे)"
    ])
    add_card(s6, 6.85, 1.45, 5.8, 2.5, "😴 थकवा आणि वजन बदल", [
        "आहार: शेंगदाणे-लिंबू कांदा पोहे + बाजरीची भाकरी + डाळ",
        "योगा: सेतुबंधासन + ३० मिनिटे सकाळचे चालणे"
    ], bg_color=C_SOFT)
    add_card(s6, 0.7, 4.25, 5.8, 2.5, "🫧 पोट फुगणे / अपचन", [
        "आहार: मूग डाळीची खिचडी + काकडी कोशिंबीर + जिरे ताक",
        "योगा: पवनमुक्तासन (पचनासाठी अत्यंत उपयुक्त)"
    ], bg_color=C_ACCENT_SOFT, border_color=C_ACCENT, title_color=C_ACCENT)
    add_card(s6, 6.85, 4.25, 5.8, 2.5, "😟 झोपेची समस्या आणि ताण", [
        "आहार: दुधी भाजी + पोळी + रात्री कोमट हळद दूध",
        "योगा: बालासन + ४-७-८ श्वसन व्यायाम"
    ])
    add_notes(s6, "जसे लक्षण असेल तसा उपाय! युजरने लक्षण जोडले की लगेच त्या त्रासानुसार घरगुती आहार आणि योगासनाचा फोटो समोर येतो.")

    # SLIDE 7: Visual Progress (Before & After)
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header(s7, "प्रगतीचा दृश्य प्रवास: आधी आणि नंतर", "परिवर्तन")
    if IMG_BA.exists():
        s7.shapes.add_picture(str(IMG_BA), Inches(0.7), Inches(1.35), width=Inches(7.3))
    add_card(s7, 8.25, 1.35, 4.4, 2.6, "⬅️ आधी (काळजी घेण्यापूर्वी)", [
        "थकवा, अनियमित पाळी आणि ताण",
        "अयोग्य किंवा अनियमित जेवण",
        "डॉक्टरांकडे जाताना कोणतीच नोंद नाही"
    ], bg_color=C_WARN_BG)
    add_card(s7, 8.25, 4.15, 4.4, 2.75, "➡️ नंतर (PCOS CARE+ AI सह)", [
        "आठवड्याची प्रगती पट्टी व लक्षणांचा आलेख",
        "संतुलित घरगुती जेवण व नियमित चालणे",
        "डॉक्टरांसाठी डाउनलोड करता येणारा PDF रिपोर्ट"
    ], bg_color=C_ACCENT_SOFT, border_color=C_ACCENT, title_color=C_ACCENT)
    add_notes(s7, "महिलेला तिची स्वतःची प्रगती दिसली तर तिचा आत्मविश्वास वाढतो. मुख्य पानावर प्रगती पट्टी, लक्षणांचा आलेख आणि आधी-नंतरचा प्रवास दिसतो.")

    # SLIDE 8: Tech Stack
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header(s8, "वापरलेले तंत्रज्ञान, भाषा आणि टूल्स (Tech Stack)", "टेक्नॉलॉजी")
    add_card(s8, 0.7, 1.45, 3.8, 5.3, "Frontend व 3D UI", [
        "HTML5 आणि Modern CSS3",
        "Vanilla JavaScript (ES6+ SPA)",
        "3D Interactive Canvas (scene3d.js)",
        "SVG Charts आणि Yoga Pose Diagrams",
        "Inter & Noto Sans Devanagari Fonts",
        "मराठी, हिंदी आणि English (i18n)"
    ])
    add_card(s8, 4.75, 1.45, 3.8, 5.3, "Backend व Database", [
        "Python 3 + FastAPI Framework",
        "Pydantic Validation & Uvicorn Server",
        "SQLAlchemy ORM (15 Tables)",
        "SQLite (Local) / PostgreSQL (Prod)",
        "Pure-Python PDF 1.4 Generator",
        "Multipart Private File Upload"
    ], bg_color=C_SOFT)
    add_card(s8, 8.8, 1.45, 3.85, 5.3, "AI, Security आणि Hosting", [
        "Multilingual RAG (Retrieval-Augmented Generation) AI",
        "Doctor-Reviewed Medical Knowledge Base",
        "scrypt Password Hashing + Signed Bearer Tokens",
        "RBAC (User vs Admin) & Audit Logs",
        "Git, GitHub आणि Render Cloud (Free)"
    ], bg_color=C_ACCENT_SOFT, border_color=C_ACCENT, title_color=C_ACCENT)
    add_notes(s8, "हा प्रकल्प आधुनिक तंत्रज्ञानावर उभा आहे: Frontend ला HTML5, CSS3, JavaScript आणि 3D Canvas; Backend ला Python FastAPI आणि SQLAlchemy; AI साठी RAG तंत्रज्ञान; आणि सुरक्षिततेसाठी scrypt encryption व Render Cloud होस्टिंग.")

    # SLIDE 9: Privacy & Medical Safety
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_header(s9, "गोपनीयता आणि वैद्यकीय सुरक्षितता (Privacy & Ethics)", "विश्वास")
    add_card(s9, 0.7, 1.5, 5.8, 5.1, "डेटा सुरक्षा व अधिकार", [
        "१८+ वय खात्री आणि स्पष्ट संमती (Explicit Consent).",
        "मेडिकल रिपोर्ट्स फक्त लॉग-इन केलेल्या महिलेलाच दिसतात.",
        "अ‍ॅडमिनला फक्त एकूण संख्या दिसते — खाजगी नोंदी कधीच दिसत नाहीत.",
        "संपूर्ण डेटा डाउनलोड (JSON) आणि खाते कायमचे बंद करण्याचा हक्क."
    ])
    add_card(s9, 6.85, 1.5, 5.8, 5.1, "वैद्यकीय जबाबदारी (Safety Guardrails)", [
        "AI सहाय्यक कधीही आजाराचे निदान करत नाही.",
        "कोणतेही औषध किंवा डोस बदलण्याचा सल्ला देत नाही.",
        "पाळीची तारीख ही केवळ अंदाज असते, वैद्यकीय निष्कर्ष नाही.",
        "प्रत्येक ठिकाणी डॉक्टरांचा सल्ला घेण्याचे स्पष्ट मार्गदर्शन."
    ], bg_color=C_WARN_BG)
    add_notes(s9, "महिलांच्या आरोग्याची माहिती अत्यंत संवेदनशील असते. म्हणूनच आम्ही मजबूत सुरक्षा नियम ठेवले आहेत: अ‍ॅडमिन सुद्धा युजरचे खाजगी रिपोर्ट पाहू शकत नाही, आणि AI कधीही डॉक्टरांची जागा घेत नाही.")

    # SLIDE 10: Conclusion
    s10 = prs.slides.add_slide(blank)
    set_bg(s10, C_PRIMARY)
    tb10 = s10.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(11.3), Inches(4.8))
    tf10 = tb10.text_frame
    tf10.word_wrap = True
    p = tf10.paragraphs[0]
    p.text = "“जेव्हा गावातील एका ताईला स्वतःचे आरोग्य समजते,\nतेव्हा संपूर्ण कुटुंब निरोगी राहते!”"
    p.alignment = PP_ALIGN.CENTER
    p.font.name = FONT_NAME
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    p2 = tf10.add_paragraph()
    p2.text = "\nPCOS CARE+ AI — मोफत • सुरक्षित • मराठी-प्रथम"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.name = FONT_NAME
    p2.font.size = Pt(22)
    p2.font.color.rgb = C_SECONDARY

    p3 = tf10.add_paragraph()
    p3.text = "\nGitHub: https://github.com/aadmane/pcod\nधन्यवाद! आपले काही प्रश्न असल्यास नक्की विचारा."
    p3.alignment = PP_ALIGN.CENTER
    p3.font.name = FONT_NAME
    p3.font.size = Pt(18)
    p3.font.color.rgb = C_WHITE

    add_notes(s10, "शेवटी एवढेच सांगेन की, तंत्रज्ञान जर गावातील सामान्य महिलेच्या भाषेत आणि मोफत पोहोचले, तरच ते खरे यश आहे. धन्यवाद! आता तुमचे काही प्रश्न असतील तर नक्की विचारा.")

    prs.save(str(OUT_PPT))
    print(f"SAVED PPT: {OUT_PPT}")


if __name__ == "__main__":
    build_presentation()
