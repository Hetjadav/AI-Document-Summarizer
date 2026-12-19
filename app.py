import io
import re
from collections import Counter

import psycopg
import streamlit as st
from docx import Document
from pypdf import PdfReader
from transformers import pipeline
from werkzeug.security import generate_password_hash, check_password_hash

LIMIT = 15
st.set_page_config(page_title="Document Summarizer", page_icon="📄")


def connect():
    return psycopg.connect(st.secrets["DATABASE_URL"], sslmode="require", connect_timeout=15)


def get_user(user_id):
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, username, trials_used FROM public.users WHERE id=%s", (user_id,))
        return cur.fetchone()


def register(username, password):
    with connect() as conn, conn.cursor() as cur:
        cur.execute("INSERT INTO public.users (username, password_hash) VALUES (%s, %s)",
                    (username, generate_password_hash(password)))


def authenticate(username, password):
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, password_hash FROM public.users WHERE username=%s", (username,))
        row = cur.fetchone()
    return row[0] if row and check_password_hash(row[1], password) else None


def consume_trial(user_id):
    with connect() as conn, conn.cursor() as cur:
        cur.execute("UPDATE public.users SET trials_used=trials_used+1 WHERE id=%s AND trials_used<%s RETURNING trials_used", (user_id, LIMIT))
        return cur.fetchone() is not None


def extract_text(file):
    content = file.getvalue()
    if file.name.lower().endswith(".pdf"):
        return " ".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(content)).pages)
    if file.name.lower().endswith(".docx"):
        doc = Document(io.BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs)
    if file.name.lower().endswith(".txt"):
        return content.decode("utf-8-sig")
    raise ValueError("Unsupported file type")


def keywords(text):
    stop = set("the and that this with from were have will your about into which their there would could should been they them then than when where what also some more most very just only after before under over".split())
    words = re.findall(r"[a-z]{4,}", text.lower())
    return [word for word, _ in Counter(w for w in words if w not in stop).most_common(5)]


@st.cache_resource(show_spinner="Loading T5-Base model...")
def model():
    return pipeline("summarization", model="t5-base", device=-1)


def summarize(text):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) < 30:
        return text
    summarizer = model()
    tokenizer = summarizer.tokenizer
    ids = tokenizer.encode(text, add_special_tokens=False)
    if len(ids) > 13500:
        raise ValueError("Document is too long (limit: approximately 13,500 tokens).")
    parts = []
    for i in range(0, len(ids), 450):
        chunk = tokenizer.decode(ids[i:i + 450], skip_special_tokens=True)
        result = summarizer("summarize: " + chunk, max_new_tokens=150,
                            min_length=20, num_beams=4, do_sample=False,
                            truncation=True)
        parts.append(result[0]["summary_text"].strip())
    return "\n\n".join(parts)


if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "result" not in st.session_state:
    st.session_state.result = None

st.title("📄 AI Document Summarizer")

if st.session_state.user_id is None:
    login_tab, register_tab = st.tabs(["Login", "Register"])
    with login_tab:
        with st.form("login"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_clicked = st.form_submit_button("Login")
        if login_clicked:
            try:
                uid = authenticate(username.strip(), password)
                if uid is None:
                    st.error("Invalid username or password.")
                else:
                    st.session_state.user_id = uid
                    st.rerun()
            except psycopg.Error:
                st.error("Database unavailable. Try again later.")
    with register_tab:
        with st.form("register"):
            new_username = st.text_input("Choose username")
            new_password = st.text_input("Choose password (8+ characters)", type="password")
            register_clicked = st.form_submit_button("Register")
        if register_clicked:
            if not new_username.strip() or len(new_password) < 8:
                st.error("Enter a username and a password of at least 8 characters.")
            else:
                try:
                    register(new_username.strip(), new_password)
                    st.success("Registered! Now log in.")
                except psycopg.errors.UniqueViolation:
                    st.error("Username already exists.")
                except psycopg.Error:
                    st.error("Database unavailable. Try again later.")
    st.stop()

try:
    user = get_user(st.session_state.user_id)
except psycopg.Error:
    st.error("Cannot reach PostgreSQL. Please retry later.")
    st.stop()
if user is None:
    st.session_state.user_id = None
    st.rerun()

st.sidebar.write(f"Logged in: **{user[1]}**")
st.sidebar.metric("Trials remaining", max(0, LIMIT - user[2]))
if st.sidebar.button("Logout"):
    st.session_state.user_id = None
    st.session_state.result = None
    st.rerun()

with st.form("summarize_form", clear_on_submit=True):
    text_input = st.text_area("Enter text", height=180)
    upload = st.file_uploader("Or upload PDF, DOCX, TXT", type=["pdf", "docx", "txt"])
    st.caption("Entered text takes priority over uploaded files. Scanned PDFs require OCR.")
    submitted = st.form_submit_button("Generate summary", disabled=user[2] >= LIMIT)

if user[2] >= LIMIT:
    st.warning("You have used all 15 free trials.")

if submitted:
    try:
        source = text_input.strip() if text_input.strip() else extract_text(upload) if upload else ""
        if not source.strip():
            st.warning("Please enter text or upload a readable file.")
        else:
            with st.spinner("Summarizing..."):
                summary = summarize(source)
            if not summary:
                st.error("No summary generated.")
            elif consume_trial(st.session_state.user_id):
                st.session_state.result = (summary, keywords(summary))
                st.rerun()
            else:
                st.warning("Trial limit reached.")
    except (ValueError, UnicodeDecodeError) as exc:
        st.error(f"Cannot process document: {exc}")
    except psycopg.Error:
        st.error("Could not update your trial count. Please retry later.")
    except Exception:
        st.error("Summarization failed. Check the document and try again.")

if st.session_state.result:
    summary, key_list = st.session_state.result
    st.subheader("Summary")
    st.write(summary)
    st.subheader("Keywords")
    st.write(", ".join(key_list) if key_list else "None")
    st.download_button("Download summary", summary, file_name="summary.txt", mime="text/plain")

st.caption("Documents and summaries are not stored in PostgreSQL. The latest result remains in this browser session until logout or session end.")
