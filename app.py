import os
import io
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

st.set_page_config(
    page_title="AI LinkedIn Post Generator",
    page_icon="✍️",
    layout="wide"
)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    try:
        API_KEY = st.secrets["GEMINI_API_KEY"]
    except Exception:
        API_KEY = None

if API_KEY:
    genai.configure(api_key=API_KEY)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0f172a, #111827);
    color: white;
}
.main-title {
    font-size: 46px;
    font-weight: 900;
    color: #38bdf8;
}
.sub-title {
    font-size: 18px;
    color: #cbd5e1;
}
.card {
    background-color: #1e293b;
    padding: 22px;
    border-radius: 18px;
    box-shadow: 0 4px 18px rgba(0,0,0,0.35);
    margin-bottom: 18px;
}
</style>
""", unsafe_allow_html=True)


def generate_linkedin_content(topic, audience, tone, post_type, word_limit, include_hashtags, include_first_comment):
    model = genai.GenerativeModel("gemini-2.5-flash")

    prompt = f"""
You are a professional LinkedIn content strategist.

Create a LinkedIn post based on the details below:

Topic: {topic}
Target Audience: {audience}
Tone: {tone}
Post Type: {post_type}
Word Limit: {word_limit}

Requirements:
- Use simple and professional language.
- Make the post engaging and easy to understand.
- Add a strong hook in the first line.
- Use proper spacing.
- Do not use fake claims.
- Make it suitable for LinkedIn.

Output Format:

## LinkedIn Post

## Hashtags
{"Add 8 to 12 relevant hashtags" if include_hashtags else "Do not add hashtags"}

## First Comment
{"Add one short first comment to increase engagement" if include_first_comment else "Do not add first comment"}

## Content Strategy
Explain why this post works.
"""

    response = model.generate_content(prompt)
    return response.text


def create_pdf(content):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 50

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(40, y, "AI LinkedIn Post Generator Report")

    y -= 35
    pdf.setFont("Helvetica", 10)

    lines = content.split("\n")

    for line in lines:
        if y < 50:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 10)

        clean_line = line.replace("#", "").replace("*", "")
        pdf.drawString(40, y, clean_line[:100])
        y -= 15

    pdf.save()
    buffer.seek(0)
    return buffer


st.sidebar.title("⚙️ Settings")

if API_KEY:
    st.sidebar.success("✅ Gemini API Loaded")
else:
    st.sidebar.error("❌ Gemini API Not Found")

tone = st.sidebar.selectbox(
    "Select Tone",
    [
        "Professional",
        "Motivational",
        "Educational",
        "Storytelling",
        "Simple and Clear",
        "Personal Branding"
    ]
)

post_type = st.sidebar.selectbox(
    "Post Type",
    [
        "Career Growth Post",
        "Project Showcase Post",
        "Internship Update Post",
        "Learning Journey Post",
        "Business Awareness Post",
        "Educational Explainer Post",
        "Achievement Post"
    ]
)

word_limit = st.sidebar.slider("Word Limit", 100, 500, 250)

include_hashtags = st.sidebar.checkbox("Include Hashtags", value=True)
include_first_comment = st.sidebar.checkbox("Include First Comment", value=True)

st.markdown("<div class='main-title'>✍️ AI LinkedIn Post Generator</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='sub-title'>Create professional LinkedIn posts, hashtags, first comments, and content strategy using Generative AI.</div>",
    unsafe_allow_html=True
)

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("<div class='card'><h3>🚀 Strong Hook</h3><p>Generate attention-grabbing LinkedIn openings.</p></div>", unsafe_allow_html=True)

with col2:
    st.markdown("<div class='card'><h3>📌 Hashtags</h3><p>Get relevant hashtags for better reach.</p></div>", unsafe_allow_html=True)

with col3:
    st.markdown("<div class='card'><h3>💬 First Comment</h3><p>Create a comment to improve engagement.</p></div>", unsafe_allow_html=True)

topic = st.text_area(
    "Enter Your LinkedIn Post Topic",
    placeholder="Example: I completed my AI Resume Analyzer project using Python, Streamlit, and Gemini AI.",
    height=140
)

audience = st.selectbox(
    "Target Audience",
    [
        "Students",
        "Freshers",
        "Recruiters",
        "Data Analysts",
        "Developers",
        "Business Professionals",
        "LinkedIn General Audience"
    ]
)

if st.button("🚀 Generate LinkedIn Post", use_container_width=True):
    if not API_KEY:
        st.error("Gemini API key not found. Add it in .env locally or Streamlit Secrets after deployment.")
    elif not topic.strip():
        st.error("Please enter a topic first.")
    else:
        try:
            with st.spinner("Generating LinkedIn content using AI..."):
                result = generate_linkedin_content(
                    topic,
                    audience,
                    tone,
                    post_type,
                    word_limit,
                    include_hashtags,
                    include_first_comment
                )

            st.success("✅ LinkedIn post generated successfully!")

            st.markdown("## 📄 Generated LinkedIn Content")
            st.markdown(result)

            pdf_file = create_pdf(result)

            st.download_button(
                label="📥 Download Text File",
                data=result,
                file_name="LinkedIn_Post_Content.txt",
                mime="text/plain",
                use_container_width=True
            )

            st.download_button(
                label="📄 Download PDF File",
                data=pdf_file,
                file_name="LinkedIn_Post_Content.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as e:
            st.error("Something went wrong while generating content.")
            st.exception(e)