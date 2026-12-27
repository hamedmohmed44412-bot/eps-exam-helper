import streamlit as st
from google import genai
from google.genai import types

# إعداد الصفحة
st.set_page_config(
    page_title="إبراهيم صبري | مساعد امتحانات الفرقة الأولى IT",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# تصميم عصري وأنيق (CSS)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');
    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif;
        direction: rtl;
        text-align: right;
    }
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        color: #f8fafc;
    }
    .hero-box {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 20px;
        padding: 2rem;
        text-align: center;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    }
    .dua-text {
        font-size: 1.35rem;
        font-weight: 700;
        color: #fde68a;
        margin-bottom: 0.6rem;
    }
    .brand-badge {
        display: inline-block;
        background: linear-gradient(90deg, #6366f1, #ec4899);
        color: white;
        padding: 0.3rem 1.4rem;
        border-radius: 999px;
        font-weight: 800;
        font-size: 1.05rem;
        margin-top: 0.3rem;
    }
    .stButton > button {
        width: 100%;
        border-radius: 14px;
        font-weight: 700;
        padding: 0.9rem 1rem;
        border: 1px solid rgba(255, 255, 255, 0.15);
        background: rgba(255, 255, 255, 0.07);
        color: white;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background: linear-gradient(90deg, #6366f1, #8b5cf6);
        border-color: transparent;
        transform: translateY(-2px);
    }
    .footer-sign {
        text-align: center;
        color: #94a3b8;
        font-size: 0.9rem;
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(255, 255, 255, 0.08);
    }
</style>
""", unsafe_allow_html=True)

# تفاصيل كل مادة (المنهج + الأقسام + تقدير الوقت للتقفيل و 80%)
SUBJECTS = {
    "Cybersecurity": {
        "icon": "🛡️",
        "desc": "الأمن السيبراني والتشفير",
        "full_time": "6 ساعات",
        "time_80": "3.5 ساعات",
        "parts": ["النظري الأول (CIA Triad والمفاهيم الأساسية)", "التشفيرات (Ciphers) والمسائل", "مراجعة وأسئلة امتحان شاملة"],
        "curriculum": "الجزء النظري: CIA Triad، الـ Exploit والـ Vulnerability، الـ Firewall والـ Malware وأنواع الهجمات (DoS / DDoS) والفرق بين Plain Text و Cipher Text. جزء التشفيرات: Caesar (Shift) Cipher و Jamal Cipher مع التشفير وفك التشفير."
    },
    "IT": {
        "icon": "💻",
        "desc": "أساسيات تكنولوجيا المعلومات",
        "full_time": "7 ساعات",
        "time_80": "4 ساعات",
        "parts": ["النظري والمكونات الأساسية (Hardware & Software)", "الشبكات والأنظمة", "أسئلة وتطبيقات امتحان"],
        "curriculum": "مكونات الكمبيوتر (Hardware & Software)، أنظمة التشغيل، أساسيات الشبكات، وحدات القياس والتحويلات، والمفاهيم الأساسية لتكنولوجيا المعلومات."
    },
    "Python": {
        "icon": "🐍",
        "desc": "البرمجة بلغة بايثون",
        "full_time": "8 ساعات",
        "time_80": "4.5 ساعات",
        "parts": ["الأساسيات والنظري", "الأكواد والعملي (Loops, Functions, Conditions)", "تتبع الأكواد (Output Tracing) وأسئلة"],
        "curriculum": "المتغيرات وأنواع البيانات، الجمل الشرطية (if/else)، الحلقات التكرارية (for/while)، الدوال (Functions)، القوائم (Lists)، وتتبع مخرجات الكود."
    },
    "Math": {
        "icon": "📐",
        "desc": "الرياضيات والتفاضل",
        "full_time": "9 ساعات",
        "time_80": "5 ساعات",
        "parts": ["القوانين والنظري الأول", "المسائل والتطبيقات (Derivatives)", "حل نماذج امتحان"],
        "curriculum": "قواعد الاشتقاق (Derivatives)، قاعدة القسمة والضرب، التبسيط الجبري، وتطبيقات التفاضل الأساسية."
    },
    "Physics": {
        "icon": "⚡",
        "desc": "الفيزياء التطبيقية",
        "full_time": "7.5 ساعات",
        "time_80": "4 ساعات",
        "parts": ["النظري والقوانين", "المسائل (الأبعاد والكهربية)", "مراجعة سريعة وحل شيتات"],
        "curriculum": "تحليل الأبعاد (Dimensional Analysis: L, M, T)، التحقق من صحة القوانين الفيزيائية، والثوابت عديمة الأبعاد، وأساسيات الكهربية."
    },
    "English": {
        "icon": "🇬🇧",
        "desc": "اللغة الإنجليزية",
        "full_time": "4 ساعات",
        "time_80": "2.5 ساعة",
        "parts": ["القواعد (Grammar)", "المصطلحات المهمة (Vocabulary)", "تدريبات وأسئلة امتحان"],
        "curriculum": "أهم قواعد الجرامر المقررة، المصطلحات التقنية المرتبطة بالتخصص، وطريقة الإجابة على أسئلة القطعة والاختياري."
    },
}

# الهيدر (الدعوة الحلوة + توقيع إبراهيم صبري)
st.markdown("""
<div class="hero-box">
    <div class="dua-text">«ربنا يوفقكم ويسهّل عليكم كل صعب، وبإذن الله تطلعوا من كل امتحان مجبورين الخاطر وفرحانين بالنتيجة» 🤲</div>
    <div class="brand-badge">توقيع: إبراهيم صبري</div>
    <p style="color:#cbd5e1; margin-top:0.8rem; font-size:0.95rem;">
        مساعدك الذكي لامتحانات الفرقة الأولى IT — اختار المادة وهنبدأ نذاكر مع بعض خطوة بخطوة جوه الشات
    </p>
</div>
""", unsafe_allow_html=True)

# مفتاح Gemini API
api_key = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not api_key:
    with st.sidebar:
        st.markdown("### ⚙️ إعدادات المطور")
        api_key = st.text_input("Gemini API Key", type="password", help="من Google AI Studio")

# تهيئة الحالة
if "selected_subject" not in st.session_state:
    st.session_state.selected_subject = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# اختيار المادة عبر كروت
st.markdown("### 📚 اختار المادة اللي عايز تبدأ فيها:")
cols = st.columns(3)
for idx, (subj, info) in enumerate(SUBJECTS.items()):
    with cols[idx % 3]:
        if st.button(f"{info['icon']}  {subj}\n\n{info['desc']}", key=f"btn_{subj}"):
            if st.session_state.selected_subject != subj:
                st.session_state.selected_subject = subj
                # رسالة ترحيب ذكية وتفاعلية تبدأ الشات تلقائياً
                parts_list = "\n".join([f"- {p}" for p in info["parts"]])
                welcome_msg = (
                    f"أهلاً بيك في مادة **{subj} ({info['desc']})**! 👋\n\n"
                    f"خلّينا نتفق الأول على الخطة قبل ما نبدأ:\n"
                    f"- لو عايز **تقفل المادة (100%)**: هتحتاج معانا حوالي **{info['full_time']}** مذاكرة مركّزة.\n"
                    f"- لو عايز تجيب **80% وتلم المهم**: هتحتاج حوالي **{info['time_80']}**.\n\n"
                    f"📌 **تقسيمة المنهج بتاعتنا:**\n{parts_list}\n\n"
                    f"قولي دلوقتي:\n"
                    f"1. **هدفك كام في المية؟** (تقفيل ولا 80%؟)\n"
                    f"2. **فاضل لك كام يوم على الامتحان؟**\n"
                    f"3. **تحب نبدأ بإيه الأول؟** (اكتبلي اختيارك وهنبدأ فوراً مثلاً بأول نص ساعة وبعدها راحة 10 دقايق!)"
                )
                st.session_state.messages = [{"role": "assistant", "content": welcome_msg}]

# منطقة الشات
if st.session_state.selected_subject:
    subj = st.session_state.selected_subject
    info = SUBJECTS[subj]
    st.divider()
    st.markdown(f"### 💬 شات المذاكرة — {info['icon']} **{subj}**")

    # عرض الرسائل
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # إدخال الطالب
    if user_input := st.chat_input(f"رد هنا أو اسأل أي حاجة في {subj}..."):
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            if not api_key:
                reply = "⚠️ من فضلك ضيف **GEMINI_API_KEY** في إعدادات Streamlit Secrets أو في القائمة الجانبية."
                st.warning(reply)
            else:
                try:
                    client = genai.Client(api_key=api_key)
                    system_prompt = (
                        f"أنت مدرس خصوصي ذكي وودود جداً خاص بطلاب الفرقة الأولى IT، "
                        f"بأسلوب وتوقيع: إبراهيم صبري. "
                        f"المادة الحالية هي: {subj} ({info['desc']}). "
                        f"محتوى المنهج اللي تلتزم بيه: {info['curriculum']}. "
                        f"طريقتك في الشرح والقيادة:\n"
                        f"1. اتكلم دايماً بالعامية المصرية البسيطة والمريحة، وخلي المصطلحات الإنجليزية المهمة مكتوبة بالإنجليزي مع معناها بالعربي.\n"
                        f"2. ما تبعتش الطالب لأي روابط خارجية أو جوجل درايف نهائياً، كل الشغل والأسئلة والشرح جوه الشات.\n"
                        f"3. قسم المذاكرة بوقت واستراحات واضحة (مثلاً: نبدأ بالنظري نص ساعة، وبعدها راحة 10 دقايق، وهكذا).\n"
                        f"4. اسأل الطالب باستمرار بعد كل جزء عشان تتأكد إنه فهم (أسئلة MCQ أو صح وغلط أو مقالي قصير)."
                    )
                    history_text = "\n".join(
                        [f"{'الطالب' if m['role']=='user' else 'المساعد'}: {m['content']}" for m in st.session_state.messages[-8:]]
                    )
                    with st.spinner("بجهزلك الشرح والخطة..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=history_text,
                            config=types.GenerateContentConfig(system_instruction=system_prompt)
                        )
                        reply = response.text
                        st.markdown(reply)
                except Exception as e:
                    reply = f"حصل خطأ في الاتصال: {e}"
                    st.error(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})

# تذييل الصفحة
st.markdown('<div class="footer-sign">صُمّم بحب لمساعدة الدفعة — توقيع: إبراهيم صبري © 2026</div>', unsafe_allow_html=True)