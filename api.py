from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from moroccan_hilal_checker import MoroccanHilalChecker
from datetime import datetime, timedelta

app = FastAPI(title="Qamar API 🌙")

# 🌍 CORS - ضروري لضمان اتصال تطبيق Flutter بالسيرفر دون قيود
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# تعريف الـ Checker خارج الدوال لتحسين الأداء (يبقى في الذاكرة)
checker = MoroccanHilalChecker()

CITIES = ["Ceuta", "Tangier", "Lagouira", "Laayoune", "Figuig", "Oujda", "Rabat", "Casablanca"]

@app.get("/")
def root():
    return {"status": "ok", "message": "Qamar API 🌙 is running"}

@app.get("/predict")
def predict(
    type: str = Query(..., description="ramadan / fitr / adha"),
    year: int = Query(1447, ge=1300, le=1600),
    city: str = Query("Tangier")
):
    # 1. التحقق من المدينة
    if city not in CITIES:
        raise HTTPException(status_code=400, detail=f"City not supported. Use: {CITIES}")

    # 2. تحويل النوع إلى الشهر المقابل مع الرسالة المناسبة
    mapping = {
        "ramadan": ("Ramadan", "أول أيام رمضان سيكون يوم"),
        "fitr": ("Shawwal", "عيد الفطر سيكون يوم"),
        "adha": ("Dhu al-Hijjah", "عيد الأضحى سيكون يوم")
    }

    if type not in mapping:
        raise HTTPException(status_code=400, detail="Invalid type. Use: ramadan / fitr / adha")

    month_name, label = mapping[type]

    try:
        # 3. توقع تاريخ غرة الشهر (1 في الشهر الهجري)
        y, m, d, prob = checker.get_miladi_day_for_hilal(
            year, 
            month_name, 
            probability_threshold=0.8
        )

        date_obj = datetime(y, m, d)
        
        # 4. منطق خاص لعيد الأضحى (يجب أن يكون يوم 10 ذي الحجة)
        if type == "adha":
            date_obj = date_obj + timedelta(days=9)
            y, m, d = date_obj.year, date_obj.month, date_obj.day

        # 5. تحديد اسم اليوم بالعربية
        days_ar = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
        day_name = days_ar[date_obj.weekday()]
        
        # تنسيق التاريخ النهائي
        date_str = f"{y}-{m:02d}-{d:02d}"
        
        # تحديد مستوى الثقة
        confidence = "high" if prob >= 0.9 else "medium" if prob >= 0.8 else "low"

        # 6. الرد النهائي (تم إضافة حقل result ليتوافق مع كود Flutter لديك)
        full_message = f"{label} {day_name} {d}/{m}/{y}\nوالله أعلى وأعلم"
        
        return {
            "success": True,
            "type": type,
            "year": year,
            "city": city,
            "day": day_name,
            "date": date_str,
            "probability": round(prob, 3),
            "confidence": confidence,
            "result": full_message,  # هذا الحقل هو ما يقرأه تطبيق فلاتر
            "message": full_message
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calculation Error: {str(e)}")