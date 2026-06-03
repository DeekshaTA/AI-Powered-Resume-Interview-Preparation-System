# AI Resume & Interview POC

A comprehensive AI-powered application for resume analysis, ATS scoring, and mock interviews using Streamlit and Groq AI.

## Features

### 1. **Resume & JD Analysis**
- Parse resume and job description
- Calculate match score
- Extract skills and projects
- Identify missing skills/keywords
- Generate improvement suggestions
- Accept/reject improvements with live preview
- Rewrite bullet points for better impact
- Generate improved resume with tracked changes

### 2. **ATS Score Analysis**
- Analyze resume for ATS (Applicant Tracking System) compatibility
- Identify formatting issues
- Keyword optimization suggestions
- Score breakdown (0-100)
- Strengths and weaknesses analysis
- Formatting recommendations
- Save detailed ATS report

### 3. **Mock Interview**
- Generate interview questions based on experience level
- Mix of technical, behavioral, and scenario questions
- Accept voice or text answers
- AI evaluation of answers
- Score and feedback for each answer
- Performance breakdown by category
- Comprehensive interview report
- Generate improvement plan

### 4. **Additional Features**
- Learning roadmap for missing skills
- Portfolio project suggestions
- Communication tips based on performance
- Interview question generator
- Results storage and tracking
- Activity logging

## Project Structure

```
AI_POC/
├── main.py                 # Main Streamlit application
├── config/
│   └── settings.py        # Configuration settings
├── src/
│   ├── utils.py           # Utility functions (API calls, file handling)
│   ├── resume_analyzer.py # Resume & JD analysis
│   ├── ats_analyzer.py    # ATS score analysis
│   └── mock_interview.py  # Mock interview conduct & evaluation
├── frontend/              # React frontend (modern UI)
│   ├── src/
│   │   ├── components/    # Reusable UI components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API communication layer
│   │   └── App.js         # Main app component
│   ├── public/
│   │   └── index.html     # HTML entry point
│   └── package.json       # Frontend dependencies
├── uploads/               # Uploaded resume/JD files
├── results/               # Generated reports and results
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## Installation

### Prerequisites
- Python 3.8+
- Node.js 14+ (for React frontend)
- Groq API Key (get it from https://console.groq.com)

### Backend Setup (Python)

1. **Navigate to project directory**
```bash
cd AI_POC
```

2. **Create a virtual environment**
```bash
python -m venv venv
source venv/Scripts/activate  # On Windows
# or
source venv/bin/activate      # On macOS/Linux
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your Groq API key
GROQ_API_KEY=your_actual_groq_api_key
```

4. **Run the Streamlit application (optional)**
```bash
streamlit run main.py
```

The Streamlit app will open at `http://localhost:8501`

### Flask API Backend Setup (for React frontend)
1. **Install Flask dependencies**
```bash
pip install -r requirements.txt
```

2. **Run the Flask API**
```bash
python api.py
```

The Flask API will open at `http://localhost:5000`

### Frontend Setup (React)

For a modern web interface, set up the React frontend:

1. **Navigate to frontend directory**
```bash
cd frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Configure backend URL**
Edit `.env`:
```env
REACT_APP_API_BASE_URL=http://localhost:8501
```

4. **Start development server**
```bash
npm start
```

The React app will open at `http://localhost:3000`

⚠️ **Note**: The React frontend expects a REST API backend. Currently, the Streamlit backend serves the REST API requests directly. For production, consider setting up a dedicated REST API server (Flask/FastAPI).

## Usage Guide

### Using the Streamlit Interface

#### Resume & JD Analysis
1. Navigate to "Resume Analysis"
2. Upload your resume (PDF, DOCX, or TXT)
3. Upload the job description
4. Click "Analyze Resume vs JD"
5. Review each suggested improvement
6. Accept improvements to apply them (reject to skip)
7. Save the improved resume

**Output:** Improved resume with tracked changes in results folder

### ATS Score Analysis
1. Navigate to "ATS Score"
2. Upload your resume
3. Click "Calculate ATS Score"
4. Review score (0-100) and breakdown
5. Accept suggested improvements
6. View formatting issues and keyword recommendations
7. Save ATS report

**Output:** Detailed ATS report with metrics in results folder

### Mock Interview
1. Navigate to "Mock Interview"
2. Optionally upload your resume for context
3. Select number of questions and experience level
4. Click "Start Interview"
5. Answer each question via text or voice
6. Get immediate AI evaluation for each answer
7. Complete all questions
8. View comprehensive report

**Output:** Interview report with scores and recommendations in results folder

## Configuration

Edit `config/settings.py` to customize:

```python
# Groq Model
GROQ_MODEL = "mixtral-8x7b-32768"

# Score Thresholds
MIN_ATS_SCORE = 40
GOOD_ATS_SCORE = 70
EXCELLENT_ATS_SCORE = 85

# Interview Settings
INTERVIEW_QUESTION_COUNT = 5
MOCK_INTERVIEW_TIMEOUT = 300
```

## API Features

### Resume Analyzer
```python
from src.resume_analyzer import ResumeAnalyzer

analyzer = ResumeAnalyzer()
analyzer.set_resume(resume_text)
analyzer.set_jd(jd_text)
analysis = analyzer.analyze_jd_match()
```

### ATS Analyzer
```python
from src.ats_analyzer import ATSAnalyzer

ats = ATSAnalyzer()
ats.set_resume(resume_text)
results = ats.analyze_ats_score()
```

### Mock Interview
```python
from src.mock_interview import MockInterview

interview = MockInterview(resume_text)
interview.generate_questions(num_questions=5)
questions = interview.questions
```

## Environment Variables

Create `.env` file with:

```
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=mixtral-8x7b-32768  # Optional, defaults to mixtral
```

## Models Available on Groq

- `mixtral-8x7b-32768` - Fast, multi-purpose model
- `llama2-70b-4096` - Powerful language model
- `llama3-8b-8192` - Compact, fast model

## Output Formats

All results are saved in the `results/` folder with timestamps:

1. **Improved Resume** - Text file with original, improved, and tracked changes
2. **ATS Report** - Detailed analysis with scores and metrics
3. **Interview Report** - Comprehensive evaluation with recommendations
4. **Activity Log** - JSON log of all activities for debugging

## Error Handling

The app handles:
- Missing API keys
- File upload failures
- Invalid file formats
- API rate limits
- Large file processing

Check `results/activity_log.json` for detailed error logs.

## Performance Tips

1. Use smaller resume/JD files for faster processing
2. Reduce number of interview questions for quicker responses
3. Allow 2-3 seconds between API calls
4. Close other browser tabs to free up memory
5. Check your Groq API rate limits

## Troubleshooting

### "API key not found"
- Ensure .env file exists with GROQ_API_KEY set
- Restart the Streamlit app after setting environment variables

### "File upload failed"
- Check file format (PDF, DOCX, or TXT)
- Ensure file size < 10MB
- Try uploading again

### "No response from API"
- Check internet connection
- Verify Groq API status
- Check rate limits on your API account

## Future Enhancements

- [ ] Voice input for mock interviews
- [ ] Resume parsing with computer vision
- [ ] LinkedIn profile integration
- [ ] Real-time ATS score prediction
- [ ] Job market analysis
- [ ] Salary negotiation tips
- [ ] Video interview recording and analysis
- [ ] Database for tracking progress

## Support

For issues or questions:
1. Check the error log: `results/activity_log.json`
2. Verify all dependencies are installed
3. Ensure Groq API key is valid
4. Clear Streamlit cache: `streamlit cache clear`

## License

This project is provided as-is for educational and professional development purposes.

## Credits

- Built with [Streamlit](https://streamlit.io/)
- Powered by [Groq AI](https://groq.com/)
- Document processing with PyPDF2 and python-docx

---

**Last Updated:** May 28, 2026
