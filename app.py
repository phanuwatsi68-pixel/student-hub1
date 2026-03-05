import streamlit as st
import google.generativeai as genai
from youtube_transcript_api import YouTubeTranscriptApi
from PyPDF2 import PdfReader
import re

# --- การตั้งค่าหน้าจอ ---
st.set_page_config(page_title="Intelligent Student Hub", page_icon="🎓", layout="wide")

# สไตล์แบบ "Vibe Coded" (Custom CSS)
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stButton>button { 
        width: 100%; 
        border-radius: 20px; 
        height: 3em; 
        background-image: linear-gradient(to right, #6a11cb 0%, #2575fc 100%); 
        color: white; 
        border: none; 
        font-weight: bold;
    }
    .stTextArea textarea { border-radius: 15px; }
    .result-box { 
        padding: 20px; 
        border-radius: 15px; 
        background-color: white; 
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# --- ส่วนการตั้งค่า AI ---
with st.sidebar:
    st.title("⚙️ การตั้งค่า (Settings)")
    st.markdown("---")
    api_key = st.text_input("ใส่ Gemini API Key ของคุณ:", type="password")
    if api_key:
        genai.configure(api_key=api_key)
    st.info("💡 นำเนื้อหาจาก PDF หรือ YouTube มาเปลี่ยนเป็นสรุปและควิซได้ทันที!")

# --- ฟังก์ชันช่วย (Helper Functions) ---
def extract_pdf_text(uploaded_file):
    reader = PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def get_yt_transcript(url):
    try:
        video_id = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url).group(1)
        transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=['th', 'en'])
        return " ".join([t['text'] for t in transcript])
    except Exception as e:
        return f"เกิดข้อผิดพลาด: ไม่สามารถดึงข้อความจาก YouTube ได้ (ลองตรวจดูว่าวิดีโอมีคำบรรยายหรือไม่)"

def call_gemini(prompt):
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error: {str(e)}"

# --- การจัดการ State (เก็บข้อมูลไม่ให้หาย) ---
if 'result' not in st.session_state:
    st.session_state.result = None

# --- หน้าจอหลัก (UI) ---
st.title("🎓 The Intelligent Student Support Hub")
st.markdown("### เปลี่ยนเนื้อหาที่น่าเบื่อ ให้เป็นเครื่องมือติวสอบสุดล้ำ")

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("### 📥 เลือกแหล่งข้อมูล")
    source_type = st.radio("ประเภทข้อมูล:", ["ไฟล์ PDF (ชีทเรียน)", "ลิงก์ YouTube"])
    
    content = ""
    if source_type == "ไฟล์ PDF (ชีทเรียน)":
        uploaded_file = st.file_uploader("อัปโหลดไฟล์ PDF ที่นี่", type="pdf")
        if uploaded_file: 
            content = extract_pdf_text(uploaded_file)
            st.success("อ่านไฟล์ PDF สำเร็จ!")
    else:
        url = st.text_input("วางลิงก์ YouTube ที่นี่")
        if url: 
            content = get_yt_transcript(url)
            if "เกิดข้อผิดพลาด" not in content:
                st.success("ดึงข้อมูลจากวิดีโอสำเร็จ!")

    mode = st.selectbox("เลือกรูปแบบที่ต้องการ:", [
        "สรุปเนื้อหาแบบเข้มข้น (Executive Summary)", 
        "ชุดข้อสอบ 5 ข้อ (Interactive Quiz)", 
        "บัตรคำศัพท์ดิจิทัล (Digital Flashcards)"
    ])
    
    if st.button("เริ่มประมวลผลด้วย AI ✨"):
        if not api_key:
            st.warning("กรุณาใส่ API Key ในแถบด้านซ้ายก่อนครับ!")
        elif content:
            with st.spinner("AI กำลังวิเคราะห์เนื้อหา..."):
                prompts = {
                    "สรุปเนื้อหาแบบเข้มข้น (Executive Summary)": f"สรุปเนื้อหาต่อไปนี้เป็นข้อๆ ให้เข้าใจง่าย และสรุปประเด็นสำคัญท้ายสุด: {content[:10000]}",
                    "ชุดข้อสอบ 5 ข้อ (Interactive Quiz)": f"สร้างข้อสอบปรนัย 5 ข้อ พร้อมเฉลย จากเนื้อหานี้: {content[:10000]}",
                    "บัตรคำศัพท์ดิจิทัล (Digital Flashcards)": f"สร้างบัตรคำศัพท์ (คำศัพท์: ความหมาย) 5 คู่ จากเนื้อหานี้: {content[:10000]}"
                }
                st.session_state.result = call_gemini(prompts[mode])
        else:
            st.error("กรุณาใส่ข้อมูล PDF หรือ ลิงก์ YouTube ก่อนกดปุ่มครับ")

with col2:
    st.markdown("### 🚀 ผลลัพธ์จาก AI")
    if st.session_state.result:
        st.markdown(f'<div class="result-box">{st.session_state.result}</div>', unsafe_allow_html=True)
        st.download_button("ดาวน์โหลดผลลัพธ์ (TXT)", st.session_state.result, file_name="study_notes.txt")
    else:
        st.info("ผลลัพธ์จะปรากฏตรงนี้หลังจากที่คุณกดปุ่มประมวลผล")

# --- Chat with Data (ฟีเจอร์แถม: ถามตอบกับเนื้อหา) ---
if st.session_state.result:
    st.markdown("---")
    with st.expander("💬 ถาม-ตอบ เพิ่มเติมเกี่ยวกับเนื้อหานี้"):
        user_q = st.text_input("พิมพ์คำถามของคุณที่นี่ (เช่น อธิบายส่วนที่ 2 เพิ่มเติมหน่อย):")
        if user_q:
            with st.spinner("กำลังหาคำตอบ..."):
                answer = call_gemini(f"อ้างอิงจากเนื้อหานี้: {content[:5000]} ช่วยตอบคำถามนี้ที: {user_q}")
                st.write(f"**AI ตอบ:** {answer}")
