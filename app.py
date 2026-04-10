import streamlit as st
from moroccan_hilal_checker import MoroccanHilalChecker
from hijri_converter import convert
from datetime import datetime, timedelta
import pandas as pd
import io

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

current_date = datetime.now()
try:
    month_hijri = convert.Gregorian(current_date.year, current_date.month, current_date.day).to_hijri()
except:
    # في حال وجود خطأ في التحويل نستخدم قيم افتراضية
    class DefaultHijri: year=1447; month=1
    month_hijri = DefaultHijri()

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
            
            # تصحيح خاص لعيد الأضحى في التقرير السنوي
            if month_name == "Dhu al-Hijjah":
                date_obj = date_obj + timedelta(days=9)
                y, m, d = date_obj.year, date_obj.month, date_obj.day
                event_name = "Eid al-Adha"
            else:
                event_name = f"1st of {month_name}"

            predictions.append({
                'الشهر الهجري': month_name,
                'المناسبة': event_name,
                'التاريخ المتوقع': f"{y:04d}-{m:02d}-{d:02d}",
                'اليوم': get_arabic_day(date_obj),
                'نسبة الثقة': f"{prob * 100:.2f}%"
            })

        except Exception as e:
            predictions.append({
                'الشهر الهجري': month_name,
                'المناسبة': 'Error',
                'التاريخ المتوقع': 'Error',
                'اليوم': '-',
                'نسبة الثقة': str(e)
            })

    return pd.DataFrame(predictions)

# التطبيق الرئيسي
def main():
    st.title("🌙 Qamar")
    st.markdown("### 🔭 مرصد هلال المغرب بالذكاء الاصطناعي")

    st.markdown(
        """
        هذا التطبيق يساعدك على توقع بداية الأشهر الهجرية والمناسبات الدينية في المغرب  
        اعتماداً على نموذج ذكاء اصطناعي لرصد إمكانية رؤية الهلال.
        """
    )

    st.info("⚠️ هذه مجرد توقعات فلكية وليست إعلاناً رسمياً")

    # المدخلات
    col1, col2 = st.columns(2)
    
    with col1:
        hijri_year = st.number_input(
            "📅 السنة الهجرية",
            min_value=1300,
            max_value=1600,
            value=int(hijri_year_val if 'hijri_year_val' in locals() else 1447)
        )

    with col2:
        hijri_months = list(HIJRI_MONTH_TO_NUMBER.keys())
        hijri_month_name = st.selectbox(
            "🌙 اختر الشهر الهجري",
            hijri_months,
            index=month_hijri.month - 1
        )

    # زر التوقع
    if st.button("🔍 توقع بداية الشهر"):
        with st.spinner("جاري الحساب..."):
            checker = MoroccanHilalChecker()
            try:
                y, m, d, prob = checker.get_miladi_day_for_hilal(
                    hijri_year,
                    hijri_month_name,
                    probability_threshold=LOW_CONFIDENCE_THRESHOLD
                )

                date_obj = datetime(y, m, d)
                
                # إضافة تنبيه خاص لعيد الأضحى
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
                        ⚠️ **النتيجة غير مؤكدة تماماً:**
                        
                        * **الاحتمال الأول:** {get_arabic_day(date_obj)} {date_obj.strftime('%d/%m/%Y')} (ثقة: {prob * 100:.2f}%)
                        * **الاحتمال الثاني:** {get_arabic_day(next_date_obj)} {next_date_obj.strftime('%d/%m/%Y')} (ثقة: {np * 100:.2f}%)
                        """
                    )
                else:
                    label = "عيد الأضحى" if is_adha else f"بداية {hijri_month_name}"
                    st.success(
                        f"""
                        ✅ **النتيجة المتوقعة لـ {label} لعام {hijri_year}:**
                        
                        ➡️ **يوم {day_name} الموافق لـ {d:02d}/{m:02d}/{y:04d}**
                        
                        📊 نسبة الثقة: {prob * 100:.2f}%
                        """
                    )

            except Exception as e:
                st.error(f"❌ وقع خطأ في الحسابات: {e}")

    # التحميل
    st.markdown("---")
    if st.button("📥 تحميل جميع التوقعات السنوية"):
        with st.spinner("جاري معالجة البيانات..."):
            df = generate_predictions_for_year(hijri_year)
            output = io.BytesIO()
            # استخدام ExcelWriter مع xlsxwriter
            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                df.to_excel(writer, sheet_name='التوقعات', index=False)
            
            st.download_button(
                label="⬇️ تحميل ملف Excel",
                data=output.getvalue(),
                file_name=f"qamar_predictions_{hijri_year}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

if __name__ == "__main__":
    main()