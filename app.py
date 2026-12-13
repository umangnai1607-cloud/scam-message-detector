import re
import html
import joblib
import streamlit as st

st.set_page_config(page_title="Scam Message Detector", page_icon="🛡️", layout="centered")

model, vec = joblib.load("model.joblib")

URGENCY = ["abhi", "turant", "urgent", "immediately", "last warning", "24 ghante", "aaj raat", "block", "suspend", "expire"]
SENSITIVE = ["otp", "pin", "kyc", "password", "card number", "bank details", "aadhaar", "pan"]
SHORTENERS = ["bit.ly", "tinyurl", "cutt.ly", "t.co", "goo.gl"]

EXAMPLES = {
    "KYC scam": "Aapka SBI account aaj raat block ho jayega. Abhi KYC update karein: bit.ly/sbi-kyc",
    "Lottery": "Congratulations! Aapne 25 lakh ki lottery jeeti hai. Claim karne ke liye bank details bhejein",
    "Safe": "Bhai kal 5 baje meeting hai, time par aa jana",
    "Offer": "Flat 50% off on all fashion items this weekend only. Shop now",
}

st.markdown("""
<style>
.hero {padding: 1.5rem; border-radius: 16px; margin-bottom: 1rem;
       background: linear-gradient(135deg, #4f46e5, #9333ea); color: white;}
.hero h1 {margin: 0; font-size: 2rem; color: white;}
.hero p {margin: .3rem 0 0 0; opacity: .9;}
.card {padding: 1.2rem 1.4rem; border-radius: 14px; margin: 1rem 0; border-left: 8px solid;}
.card h2 {margin: 0; font-size: 1.5rem;}
.card p {margin: .2rem 0 0 0;}
.scam {background: rgba(239,68,68,.12); border-color: #ef4444;}
.promo {background: rgba(245,158,11,.12); border-color: #f59e0b;}
.safe {background: rgba(34,197,94,.12); border-color: #22c55e;}
.msgbox {padding: .8rem 1rem; border-radius: 10px; background: rgba(128,128,128,.12); line-height: 1.7;}
mark {background: #fde047; color: #111; padding: 0 4px; border-radius: 4px;}
</style>
<div class="hero">
  <h1>🛡️ Scam Message Detector</h1>
  <p>SMS ya WhatsApp message paste karein. English, Hindi ya Hinglish, sab chalega.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Kaise kaam karta hai?")
    st.write("1. Message ko machine learning model check karta hai.")
    st.write("2. Jaldbaazi, link aur private jaankari ke red flags dhoondhe jaate hain.")
    st.write("3. Result confidence ke saath dikhta hai.")
    st.divider()
    st.header("Safety tips")
    st.write("- Bank kabhi SMS par OTP/PIN nahi maangta")
    st.write("- Anjaan link par click na karein")
    st.write("- Shak ho to bank ke official app se confirm karein")
    st.caption("Student project, 100% sahi hone ki guarantee nahi.")

def red_flags(text):
    t = text.lower()
    flags = []
    if re.search(r"https?://|www\.|\b[\w-]+\.(in|xyz|co|com|net|ly|link|top|site|online)\b", t):
        flags.append("🔗 Message me link hai, kholne se pehle sochein")
    if any(s in t for s in SHORTENERS):
        flags.append("⚠️ Shortened link: asli website chhupi hui hai")
    hits = [w for w in URGENCY if w in t]
    if hits:
        flags.append("⏰ Jaldbaazi ke shabd: " + ", ".join(hits))
    hits = [w for w in SENSITIVE if w in t]
    if hits:
        flags.append("🔐 Private jaankari maangi ja rahi hai: " + ", ".join(hits))
    return flags

def highlight(text):
    safe = html.escape(text)
    for w in sorted(URGENCY + SENSITIVE + SHORTENERS, key=len, reverse=True):
        safe = re.sub(f"(?i)({re.escape(w)})", r"<mark>\1</mark>", safe)
    return safe

def set_example(text):
    st.session_state["msg"] = text

if "msg" not in st.session_state:
    st.session_state["msg"] = ""

st.write("**Example try karein:**")
cols = st.columns(len(EXAMPLES))
for col, (name, text) in zip(cols, EXAMPLES.items()):
    col.button(name, on_click=set_example, args=(text,), use_container_width=True)

msg = st.text_area("Message yahan paste karein", key="msg", height=140)

if st.button("🔍 Check karein", type="primary", use_container_width=True) and msg.strip():
    X = vec.transform([msg])
    probs = dict(zip(model.classes_, model.predict_proba(X)[0]))
    pred = model.predict(X)[0]
    scam_p = probs.get("scam", 0)

    if pred == "scam":
        st.markdown(f'<div class="card scam"><h2>🚨 SCAM jaisa lag raha hai</h2><p>Confidence: {scam_p:.0%}</p></div>', unsafe_allow_html=True)
    elif pred == "promo":
        st.markdown('<div class="card promo"><h2>📢 Promotional message</h2><p>Vigyapan lagta hai, fraud nahi, par link dhyan se kholein.</p></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="card safe"><h2>✅ Safe lag raha hai</h2><p>Confidence: {probs.get("ham", 0):.0%}</p></div>', unsafe_allow_html=True)

    st.write("**Scam risk meter**")
    st.progress(int(scam_p * 100))

    st.write("**Message me risky shabd**")
    st.markdown(f'<div class="msgbox">{highlight(msg)}</div>', unsafe_allow_html=True)

    flags = red_flags(msg)
    if flags:
        st.subheader("Red flags")
        for f in flags:
            st.write(f)
    else:
        st.info("Koi clear red flag nahi mila, phir bhi savdhaan rahein.")
