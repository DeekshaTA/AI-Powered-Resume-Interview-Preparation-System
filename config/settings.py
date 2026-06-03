"""
Configuration settings for AI POC
"""
import os
from dotenv import load_dotenv

# Load .env file (if present) so environment variables are available locally
load_dotenv()

# Groq API Configuration
# Set your API key in a `.env` file or as the environment variable `GROQ_API_KEY`
# Do NOT commit your actual key to source control. `.env` is ignored by .gitignore.
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "mixtral-8x7b-32768")  # You can change this to other Groq models

# Application Settings
UPLOAD_FOLDER = "uploads"
RESULTS_FOLDER = "results"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Feature Flags
ENABLE_VOICE_INPUT = True
ENABLE_RESUME_FIXES = True
ENABLE_LEARNING_ROADMAP = True

# Interview Settings
INTERVIEW_QUESTION_COUNT = 5
MOCK_INTERVIEW_TIMEOUT = 300  # 5 minutes per question

# Resume Analysis Settings
MIN_ATS_SCORE = 40
GOOD_ATS_SCORE = 70
EXCELLENT_ATS_SCORE = 85
