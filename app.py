import streamlit as st
from moroccan_hilal_checker import MoroccanHilalChecker
from hijri_converter import convert
from datetime import datetime, timedelta
import pandas as pd
import io

# إعداد الصفحة مع جعل الاتجاه يدعم العربية (بشكل غير مباشر عبر التنسيق)
st.set_page_config(
    page_title="Qamar 🌙",
    page_icon="🌙",
    layout="wide"
)

# الثوابت
LOW_CONFIDENCE_THRESHOLD = 0.8
HIGH_CONFIDENCE_THRESHOLD = 0.9

HIJRI_MONTH_TO_NUMBER = {
    "Muharram": 1,
    "Safar": 2,
    "Rabi' al-awwal": 3,
    "Rabi' al-thani": 4,
    "Jumada al-awwal": 5,
    "Jumada al-thani": 6,
    "Rajab": 7,
    "Sha'ban": 8,
    "Ramadan": 9,
    "Shawwal": 10,
    "Dhu al-Qidah": 11,
    "Dhu al-Hijjah": 12
}

# الحصول على السنة الهجرية الحالية بشكل آمن
current_date = datetime.now()
try:
    month_hijri = convert.Gregorian(current_date.year, current_date.month, current_date.day).to_hijri()
    current_year = month_hijri.year
except:
    current_year = 1447

# دالة مساعدة لتسمية الأيام بالعربية
def get_arabic_day(date_obj):
    days_ar = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
    return days_ar[date_obj.weekday()]

# توليد التوقعات السنوية
def generate_predictions_for_year(hijri_year):
    checker = MoroccanHilalChecker()
    predictions = []

    for month_name in HIJRI_MONTH_TO_NUMBER.keys():
        try:
            y, m, d, prob = checker.get_miladi_day_for_hilal(
                hijri_year,
                month_name,
                probability_threshold=HIGH_CONFIDENCE_THRESHOLD
            )

            date_obj = datetime(y, m, d)
            
            # تصحيح خاص لعيد الأضحى (10 ذي الحجة)
            if month_name == "Dhu al-Hijjah":
                date_obj = date_obj + timedelta(days=9)
                y, m, d = date_obj.year, date_obj.month, date_obj.day
                event_name = "عيد الأضحى المبارك"
            else:
                event_name = f"غرة شهر {month_name}"

            predictions.append({
                'الشهر الهجري': month_name,
                'المناسبة': event_name,
                'التاريخ المتوقع': f"{d:02d}/{m:02d}/{y:04d}",
                'اليوم': get_arabic_day(date_obj),
                'نسبة الثقة': f"{prob * 100:.2f}%"
            })

        except Exception as e:
            predictions.append({
                'الشهر الهجري': month_name,
                'المناسبة': 'خطأ في الحساب',
                'التاريخ المتوقع': '-',
                'اليوم': '-',
                'نسبة الثقة': str(e)
            })

    return pd.DataFrame(predictions)

# التطبيق الرئيسي
def main():
    # تنسيق CSS بسيط لجعل النصوص من اليمين لليسار
    st.markdown("""
        <style>
        .main { text-align: right; direction: rtl; }
        div.stButton > button:first-child { width: 100%; }
        </style>
    """, unsafe_allow_whitespace=True)

    st.title("🌙 تطبيق قمر")
    st.markdown("### 🔭 مرصد هلال المغرب بالذكاء الاصطناعي")

    st.markdown(
        """
        هذا التطبيق يساعدك على توقع بداية الأشهر الهجرية والمناسبات الدينية في المغرب  
        اعتماداً على نموذج ذكاء اصطناعي لرصد إمكانية رؤية الهلال.
        """
    )

    st.info("⚠️ هذه مجرد توقعات فلكية مبنية على معايير رؤية الهلال بالمغرب وليست إعلاناً رسمياً")

    # المدخلات في أعمدة
    col1, col2 = st.columns(2)
    
    with col1:
        hijri_year = st.number_input(
            "📅 السنة الهجرية",
            min_value=1300,
            max_value=1600,
            value=current_year
        )

    with col2:
        hijri_months = list(HIJRI_MONTH_TO_NUMBER.keys())
        hijri_month_name = st.selectbox(
            "🌙 اختر الشهر الهجري لبدايته أو مناسبته",
            hijri_months,
            index=8 # افتراضياً على رمضان
        )

    # زر التوقع
    if st.button("🔍 عرض التوقعات"):
        with st.spinner("جاري حساب رؤية الهلال..."):
            checker = MoroccanHilalChecker()
            try:
                y, m, d, prob = checker.get_miladi_day_for_hilal(
                    hijri_year,
                    hijri_month_name,
                    probability_threshold=LOW_CONFIDENCE_THRESHOLD
                )

                date_obj = datetime(y, m, d)
                is_adha = (hijri_month_name == "Dhu al-Hijjah")
                
                if is_adha:
                    date_obj = date_obj + timedelta(days=9)
                    y, m, d = date_obj.year, date_obj.month, date_obj.day

                day_name = get_arabic_day(date_obj)

                if LOW_CONFIDENCE_THRESHOLD <= prob < HIGH_CONFIDENCE_THRESHOLD:
                    ny, nm, nd, np = checker.get_miladi_day_for_hilal(
                        hijri_year,
                        hijri_month_name,
                        probability_threshold=HIGH_CONFIDENCE_THRESHOLD
                    )
                    next_date_obj = datetime(ny, nm, nd)
                    if is_adha: next_date_obj = next_date_obj + timedelta(days=9)
                    
                    st.warning(
                        f"""
                        ⚠️ **النتائج تحتمل تاريخين (الرؤية غير واضحة تماماً):**
                        
                        1️⃣ **الاحتمال الأول:** يوم {get_arabic_day(date_obj)} {d:02d}/{m:02d}/{y:04d} (ثقة: {prob * 100:.1f}%)  
                        2️⃣ **الاحتمال الثاني:** يوم {get_arabic_day(next_date_obj)} {next_date_obj.day:02d}/{next_date_obj.month:02d}/{next_date_obj.year:04d} (ثقة: {np * 100:.1f}%)
                        """
                    )
                else:
                    label = "عيد الأضحى المبارك" if is_adha else f"غرة شهر {hijri_month_name}"
                    st.success(
                        f"""
                        ✅ **التوقع لـ {label} لعام {hijri_year}:**
                        
                        ➡️ **يوم {day_name} الموافق لـ {d:02d}/{m:02d}/{y:04d}**
                        
                        📊 نسبة الثقة في الرؤية: {prob * 100:.2f}%
                        """
                    )

            except Exception as e:
                st.error(f"❌ تعذر الحساب لهذه السنة: {e}")

    # تحميل التقارير
    st.markdown("---")
    st.subheader("📥 استخراج تقرير سنوي")
    if st.button("توليد ملف Excel لجميع شهور السنة"):
        with st.spinner("جاري تحضير البيانات..."):
            df = generate_predictions_for_year(hijri_year)
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                df.to_excel(writer, sheet_name='توقعات قمر', index=False)
            
            st.download_button(
                label="⬇️ تحميل التوقعات (Excel)",
                data=output.getvalue(),
                file_name=f"qamar_predictions_{hijri_year}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

if __name__ == "__main__":
    main()