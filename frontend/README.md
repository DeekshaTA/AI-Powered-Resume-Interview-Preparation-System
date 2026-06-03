# React Frontend - AI Resume & Interview POC

This is the React frontend for the AI Resume & Interview POC application.

## Installation

1. **Navigate to the frontend directory**
```bash
cd frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Configure API endpoint**
Edit `.env` and set your backend URL:
```
REACT_APP_API_BASE_URL=http://localhost:8501
```

4. **Start development server**
```bash
npm start
```

The application will open at `http://localhost:3000`

## Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable components
│   │   ├── Navigation.js    # Top navigation bar
│   │   ├── FileUpload.js    # File upload component
│   │   └── Card.js          # Card wrapper component
│   ├── pages/               # Page components
│   │   ├── Home.js          # Home page
│   │   ├── ResumeAnalysis.js
│   │   ├── ATSScore.js
│   │   └── MockInterview.js
│   ├── services/            # API services
│   │   └── api.js           # Axios API calls
│   ├── App.js               # Main app component
│   ├── index.js             # Entry point
│   └── index.css            # Global styles
├── public/
│   └── index.html
├── package.json
├── .env                     # Environment variables
└── README.md
```

## Features

### 1. Resume Analysis
- Upload resume and job description
- Get AI-powered match analysis
- Review improvement suggestions
- Accept/reject improvements
- Save improved resume

### 2. ATS Score Analysis
- Upload resume for ATS analysis
- Get compatibility score (0-100)
- View strengths and weaknesses
- Get keyword suggestions
- Identify formatting issues

### 3. Mock Interview
- Generate interview questions
- Answer questions in text format
- Get real-time feedback
- View comprehensive performance report
- Track progress

## Technologies Used

- **React** - UI framework
- **React Router** - Page routing
- **Axios** - HTTP client
- **Tailwind CSS** - Styling
- **Lucide React** - Icons

## Available Scripts

```bash
# Start development server
npm start

# Build for production
npm build

# Run tests
npm test
```

## Backend Integration

This frontend communicates with the Streamlit backend via REST API. Make sure the backend is running on the configured URL.

### API Endpoints

- `POST /api/resume/analyze` - Analyze resume vs JD
- `POST /api/ats/analyze` - Analyze ATS score
- `POST /api/interview/generate` - Generate interview questions
- `POST /api/interview/answer` - Submit interview answer

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Troubleshooting

### API Connection Issues
- Verify the backend is running
- Check `.env` file for correct API URL
- Clear browser cache and refresh

### Module Not Found
```bash
rm -rf node_modules
npm install
```

## Future Enhancements

- Voice answer recording for mock interviews
- Resume PDF preview
- Improved keyboard shortcuts
- Dark mode
- Progressive web app (PWA) support
