import streamlit as st
import hashlib
import json
import os
import pandas as pd
from datetime import datetime

# ====================== ফন্ট সেটিং ======================
st.markdown("""
<style>
    @import url('https://fonts.maateen.me/kalpurush/font.css');
    
    .stApp {
        font-family: 'Kalpurush', 'Times New Roman', serif !important;
    }
    
    h1, h2, h3, .stSubheader, .stMarkdown, p, label, .stRadio label, 
    .stTextInput label, .stNumberInput label, .stSelectbox label {
        font-family: 'Kalpurush', 'Times New Roman', serif !important;
    }
    
    .stSuccess, .stMarkdown code, input[type="text"], input[type="number"] {
        font-family: 'Times New Roman', serif !important;
    }
    
    button, .stButton button {
        font-family: 'Kalpurush', 'Times New Roman', serif !important;
    }
</style>
""", unsafe_allow_html=True)

st.set_page_config(page_title="DSS ইউনিক আইডি জেনারেটর", page_icon="🆔", layout="centered")

st.title("🆔 সমাজসেবা অধিদপ্তর")
st.subheader("ইউনিক আইডি জেনারেটর সিস্টেম")
st.markdown("**ফরম্যাট:** CYYSSSSBBH (১০ ডিজিট) | ৯ম ও ১০ম গ্রেড সম্পূর্ণ আলাদা")

# ফাইল পাথ
DB_FILE = "dss_id_database.json"
RECORD_FILE = "dss_officer_records.csv"

def load_database():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_database(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

def get_next_serial(year, is_promotee):
    y_str = str(year)
    db = load_database()
    if y_str not in db:
        db[y_str] = {"promotee_next": 1, "direct_next": 5001}
    
    if is_promotee:
        serial = db[y_str]["promotee_next"]
        db[y_str]["promotee_next"] += 1
    else:
        serial = db[y_str]["direct_next"]
        db[y_str]["direct_next"] += 1
    
    save_database(db)
    return f"{serial:04d}"

def generate_hash(birth_ddmm, nid, name, father_name, mother_name, prl_date):
    data = f"{birth_ddmm}{nid}{name.upper().replace(' ', '')}{father_name.upper().replace(' ', '')}{mother_name.upper().replace(' ', '')}{prl_date}"
    hash_obj = hashlib.sha256(data.encode('utf-8'))
    return str(int(hash_obj.hexdigest()[-1], 16) % 10)

# ফর্ম
with st.form("id_form"):
    col1, col2 = st.columns(2)
    with col1:
        year = st.number_input("যোগদান/পদোন্নতির বছর", value=2025, min_value=1950, max_value=2100)
        birth_year = st.number_input("জন্মসাল", value=1985, min_value=1950, max_value=2010)
    with col2:
        entry_grade = st.radio("এন্ট্রি গ্রেড", 
                               ["৯ম ও তদূর্ধ্ব গ্রেডে শুরু (C=0)", "১০ গ্রেডে শুরু (C=1)"], 
                               horizontal=True)
        c_code = "0" if "৯ম" in entry_grade else "1"
        
        is_promotee = st.radio("ধরন", ["পদোন্নতিপ্রাপ্ত (জ্যেষ্ঠ)", "সরাসরি যোগদান"], horizontal=True)
        is_promotee_flag = is_promotee == "পদোন্নতিপ্রাপ্ত (জ্যেষ্ঠ)"
    
    birth_ddmm = st.text_input("জন্ম তারিখ-মাস (DDMM)", placeholder="1503", max_chars=4)
    nid = st.text_input("এনআইডি নম্বর", max_chars=17)
    name = st.text_input("পূর্ণ নাম")
    father_name = st.text_input("পিতার নাম")
    mother_name = st.text_input("মাতার নাম")
    prl_date = st.text_input("পিআরএল তারিখ (YYYYMMDD)", placeholder="20351231", max_chars=8)
    
    submitted = st.form_submit_button("🚀 আইডি জেনারেট করুন", type="primary", use_container_width=True)

if submitted:
    if not all([birth_ddmm, nid, name, father_name, mother_name, prl_date]):
        st.error("সব তথ্য পূরণ করুন")
    else:
        yy = str(year)[-2:]
        ssss = get_next_serial(year, is_promotee_flag)
        bb = str(birth_year)[-2:]
        h = generate_hash(birth_ddmm, nid, name, father_name, mother_name, prl_date)
        
        unique_id = f"{c_code}{yy}{ssss}{bb}{h}"
        
        st.success("✅ আপনার ইউনিক আইডি সফলভাবে তৈরি হয়েছে!")
        st.markdown(f"### 🆔 **{unique_id}**")
        
        new_record = {
            "আইডি": unique_id,
            "বছর": year,
            "এন্ট্রি গ্রেড": "৯ম ও তদূর্ধ্ব গ্রেড" if c_code == "0" else "১০ম গ্রেড",
            "ধরন": "পদোন্নতিপ্রাপ্ত" if is_promotee_flag else "সরাসরি যোগদান",
            "জন্মসাল": birth_year,
            "নাম": name,
            "এনআইডি": nid,
            "তৈরির তারিখ": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        if os.path.exists(RECORD_FILE):
            df = pd.read_csv(RECORD_FILE, encoding="utf-8")
            df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
        else:
            df = pd.DataFrame([new_record])
        
        df.to_csv(RECORD_FILE, index=False, encoding="utf-8")
        
        st.download_button(
            label="📥 সম্পূর্ণ রেকর্ড ডাউনলোড করুন (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="dss_officer_records.csv",
            mime="text/csv"
        )

st.info("📁 সব রেকর্ড সংরক্ষিত হয়েছে: **dss_officer_records.csv** এবং **dss_id_database.json**")
st.caption("৯ম ও ১০ম গ্রেডের আইডি এখন সম্পূর্ণ আলাদা। কোনো সমস্যা হলে জানান।")