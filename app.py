import math
import re
from collections import Counter
from pypdf import PdfReader
import streamlit as st


# --- 1. HELPER FUNCTIONS ---
def extract_text_from_pdf(uploaded_file):
    reader = PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    return text


def calculate_similarity(text1, text2):
    # Pure Python Cosine Similarity (replaces scikit-learn)
    words1 = Counter(clean_text(text1).split())
    words2 = Counter(clean_text(text2).split())

    common_words = set(words1.keys()) & set(words2.keys())
    numerator = sum(words1[w] * words2[w] for w in common_words)

    sum1 = sum(v**2 for v in words1.values())
    sum2 = sum(v**2 for v in words2.values())
    denominator = math.sqrt(sum1) * math.sqrt(sum2)

    if not denominator:
        return 0.0
    return numerator / denominator


def get_missing_keywords(resume_text, jd_text):
    stopwords = {
        "and",
        "the",
        "to",
        "of",
        "in",
        "for",
        "with",
        "a",
        "on",
        "is",
        "as",
        "are",
        "be",
        "or",
        "at",
        "by",
        "an",
        "this",
        "we",
        "you",
        "will",
        "have",
        "from",
        "that",
        "your",
        "our",
        "skills",
        "experience",
        "work",
        "role",
        "job",
    }

    resume_words = set(clean_text(resume_text).split()) - stopwords
    jd_words = set(clean_text(jd_text).split()) - stopwords

    missing = [
        word for word in (jd_words - resume_words) if len(word) > 2
    ]
    return sorted(missing)


# --- 2. STREAMLIT WEB UI ---
st.set_page_config(page_title="AI Resume Screener", page_icon="📄")
st.title("📄 AI Resume Screener & ATS Matcher")
st.write(
    "Upload your resume and paste a job description to check your ATS match score."
)

col1, col2 = st.columns(2)

with col1:
    uploaded_resume = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

with col2:
    job_description = st.text_area("Paste Job Description Here", height=200)

if st.button("Analyze Resume"):
    if uploaded_resume is not None and job_description.strip() != "":
        raw_resume = extract_text_from_pdf(uploaded_resume)

        # Calculate Match Score
        similarity_score = calculate_similarity(raw_resume, job_description)
        match_percentage = round(similarity_score * 100, 2)

        # Display Results
        st.divider()
        st.subheader("Analysis Results")
        st.metric(label="ATS Match Score", value=f"{match_percentage}%")
        st.progress(min(int(match_percentage), 100))

        if match_percentage >= 70:
            st.success("Great match! Your resume aligns well with this role.")
        elif match_percentage >= 40:
            st.warning(
                "Moderate match. Consider adding the missing keywords below."
            )
        else:
            st.error(
                "Low match. Tailor your skills and projects to fit the job description."
            )

        # Show Missing Keywords
        missing_words = get_missing_keywords(raw_resume, job_description)
        st.subheader("🔍 Suggested Keywords to Add")
        if missing_words:
            st.write(", ".join(missing_words[:25]))
        else:
            st.write("No major keywords missing!")
    else:
        st.warning("Please upload a PDF resume and paste a job description.")