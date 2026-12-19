# 📄 AI Document Summarizer

An AI-powered document summarization web application built using
Python, Streamlit, Hugging Face Transformers, and PostgreSQL.

The application allows users to summarize text and documents
using the T5-Base language model.

## 🚀 Features

- User registration and login
- Secure password hashing
- AI-powered text summarization
- PDF, DOCX, and TXT document support
- Automatic keyword extraction
- 15 free summarization trials per user
- PostgreSQL database integration
- Automatic input clearing
- Downloadable summaries
- User-specific trial tracking

## 🛠️ Technologies Used

- Python
- Streamlit
- PostgreSQL
- Supabase
- Hugging Face Transformers
- T5-Base
- PyTorch
- PyPDF
- python-docx
- psycopg

## 📁 Project Structure

AI-Document-Summarizer/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── .streamlit/
    └── secrets.toml  (Local only, never upload)

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Document-Summarizer.git
```

### 2. Navigate to the project

```bash
cd AI-Document-Summarizer
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

For Git Bash on Windows:

```bash
source .venv/Scripts/activate
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure PostgreSQL

Create:

`.streamlit/secrets.toml`

Add:

```toml
DATABASE_URL = "YOUR_SUPABASE_POSTGRESQL_CONNECTION_URI"
```

Never commit database credentials to GitHub.

### 7. Run the application

```bash
python -m streamlit run app.py
```

Open:

http://localhost:8501

## 🗄️ Database Structure

The application uses Supabase PostgreSQL.

Table: `public.users`

| Column | Description |
|--------|-------------|
| id | Unique user identifier |
| username | Registered username |
| password_hash | Securely hashed password |
| trials_used | Number of summaries generated |

The database stores only user account information and trial counts.

Uploaded documents, original text, generated summaries,
and keywords are not stored in PostgreSQL.

## 🎁 Free Trial System

Each registered user receives 15 free summarization trials.

- Every successful summarization consumes one trial.
- Remaining trials are displayed in the application.
- Trial usage persists across logins.
- Summarization is disabled after 15 trials.

The limit applies per account.

## 🌐 Deployment

The application is designed for deployment using
Streamlit Community Cloud.

1. Push the project to GitHub.
2. Open Streamlit Community Cloud.
3. Select the GitHub repository.
4. Configure DATABASE_URL in Streamlit Secrets.
5. Deploy the application.

Note: T5-Base may require more memory than free hosting provides.

## 🔒 Security and Privacy

- Passwords are stored as hashes.
- Database credentials are stored in Streamlit Secrets.
- Uploaded documents are processed in memory.
- Document contents and summaries are not saved to PostgreSQL.
- This project uses starter authentication and requires additional
  security measures before production use.

## 👨‍💻 Author

Het Jadav

## 📌 Project Status

Development completed locally.

Cloud deployment and production testing are pending.
