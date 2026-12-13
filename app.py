import re
import joblib
import streamlit as st

model, vec = joblib.load("model.joblib")

URGENCY = ["abhi", "turant", "urgent", "immediately", "last warning", "24 ghante", "aaj raat", "block", "suspend", "expire"]
SENSITIVE = ["otp", "pin", "kyc", "password", "card number", "bank details", "aadhaar", "pan"]
SHORTENERS = ["bit.ly", "tinyurl", "cutt.ly", "t.co", "goo.gl"]

def red_flags(text):
    t = text.lower()
    flags = []
    if re.search(r"https?://|www\.|\b[\w-]+\.(in|xyz|co|com|net|ly|link|top|site|online)\b", t):
        flags.append("Message me link hai, kholne se pehle sochein")
    if any(s in t for s in SHORTENERS):
        flags.append("Shortened link: asli website chhupi hui hai")
    hits = [w for w in URGENCY if w in t]
    if hits:
        flags.append("Jaldbaazi ke shabd: " + ", ".join(hits))
    hits = [w for w in SENSITIVE if w in t]
    if hits:
        flags.append("Private jaankari maangi ja rahi hai: " + ", ".join(hits))
    return flags

st.title("Scam Message Detector")
st.write("Koi bhi SMS ya WhatsApp message paste karein (English, Hindi ya Hinglish).")

msg = st.text_area("Message yahan paste karein", height=150)

if st.button("Check karein") and msg.strip():
    X = vec.transform([msg])
    probs = dict(zip(model.classes_, model.predict_proba(X)[0]))
    pred = model.predict(X)[0]

    if pred == "scam":
        st.error(f"SCAM jaisa lag raha hai ({probs['scam']:.0%} confidence)")
    elif pred == "promo":
        st.warning("Promotional message lag raha hai")
    else:
        st.success(f"Safe lag raha hai ({probs.get('ham', 0):.0%} confidence)")

    flags = red_flags(msg)
    if flags:
        st.subheader("Red flags")
        for f in flags:
            st.write("- " + f)

    st.caption("Ye ek student project hai. Kisi bhi link par click ya paisa bhejne se pehle bank ya official app se confirm karein.")