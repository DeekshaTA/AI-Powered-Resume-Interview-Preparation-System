"""
Main Streamlit Application
AI POC for Resume Analysis, ATS Scoring, and Mock Interviews
"""
import streamlit as st
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import GROQ_API_KEY, UPLOAD_FOLDER, RESULTS_FOLDER
from src.utils import extract_text_from_file, extract_pdf_as_json, save_results
from src.resume_analyzer import ResumeAnalyzer, ResumeImprover
from src.ats_analyzer import ATSAnalyzer, QuickATSCheck
from src.mock_interview import MockInterview, InterviewFeedback

# Page configuration
st.set_page_config(
    page_title="AI Resume & Interview POC",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "jd_text" not in st.session_state:
    st.session_state.jd_text = ""
if "resume_analyzer" not in st.session_state:
    st.session_state.resume_analyzer = None
if "ats_analyzer" not in st.session_state:
    st.session_state.ats_analyzer = None
if "mock_interview" not in st.session_state:
    st.session_state.mock_interview = None
if "resume_improvements" not in st.session_state:
    st.session_state.resume_improvements = []
if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = {}

# Helper functions
def load_file(uploaded_file):
    """Load and extract text from uploaded file (handles PDF as JSON)"""
    if uploaded_file is not None:
        # Save uploaded file
        upload_path = Path(UPLOAD_FOLDER)
        upload_path.mkdir(exist_ok=True)
        file_path = upload_path / uploaded_file.name
        
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # For PDFs, extract as JSON for better structure
        if str(file_path).endswith('.pdf'):
            pdf_json = extract_pdf_as_json(str(file_path))
            if "error" not in pdf_json:
                # Convert PDF JSON to readable text for AI
                text = f"PDF Document ({pdf_json.get('num_pages', 0)} pages):\n\n"
                for page in pdf_json.get("pages", []):
                    text += f"--- Page {page['page_number']} ---\n"
                    text += page["text"] + "\n\n"
                return text
            else:
                return pdf_json.get("error", "Failed to extract PDF")
        else:
            # For other formats, use standard extraction
            text = extract_text_from_file(str(file_path))
            return text
    return None


def display_progress_bar(current, total):
    """Display progress bar"""
    progress = current / total if total > 0 else 0
    st.progress(progress)
    st.caption(f"Progress: {current}/{total}")


# Sidebar Navigation
st.sidebar.title("🎯 AI Resume & Interview POC")
st.sidebar.markdown("---")

pages = {
    "Home": "🏠",
    "Resume Analysis": "📊",
    "ATS Score": "⚡",
    "Mock Interview": "🎤",
    "Results": "📁"
}

selected_page = st.sidebar.radio("Navigation", list(pages.keys()), format_func=lambda x: f"{pages[x]} {x}")
st.session_state.current_page = selected_page

st.sidebar.markdown("---")
st.sidebar.info(
    """
    **Features:**
    - 📄 Resume & JD Analysis
    - ⚡ ATS Score Calculation
    - 🎤 Mock Interviews
    - 🎯 Improvement Suggestions
    - 📊 Detailed Reports
    """
)

# Main Content
if selected_page == "Home":
    st.title("🎯 AI Resume & Interview POC")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📄 Features")
        st.markdown("""
        1. **Resume Analysis**
           - Parse resume and JD
           - Calculate match score
           - Get improvement suggestions
           - Accept/reject improvements
           - Generate improved resume
        
        2. **ATS Score Analysis**
           - Analyze resume for ATS compatibility
           - Identify formatting issues
           - Suggest keyword improvements
           - Get score breakdown
        """)
    
    with col2:
        st.subheader("🎤 Advanced Features")
        st.markdown("""
        3. **Mock Interview**
           - Generate interview questions
           - Accept voice/text answers
           - Get AI evaluation
           - Generate improvement plan
           - Score performance
        
        4. **Learning Roadmap**
           - Get skill development path
           - Resource recommendations
           - Project suggestions
        """)
    
    st.markdown("---")
    st.subheader("🚀 Get Started")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Resume Analysis", key="btn_resume", use_container_width=True):
            st.session_state.current_page = "Resume Analysis"
            st.switch_page("pages/resume_analysis.py")
    
    with col2:
        if st.button("⚡ ATS Score", key="btn_ats", use_container_width=True):
            st.session_state.current_page = "ATS Score"
            st.switch_page("pages/ats_score.py")
    
    with col3:
        if st.button("🎤 Mock Interview", key="btn_interview", use_container_width=True):
            st.session_state.current_page = "Mock Interview"
            st.switch_page("pages/mock_interview.py")


elif selected_page == "Resume Analysis":
    st.title("📊 Resume & JD Analysis")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📄 Upload Resume")
        resume_file = st.file_uploader("Choose resume file", type=["pdf", "docx", "txt"], key="resume_upload")
        
        if resume_file:
            with st.spinner("Processing resume..."):
                st.session_state.resume_text = load_file(resume_file)
                st.success("Resume uploaded successfully!")
    
    with col2:
        st.subheader("📋 Upload Job Description")
        jd_file = st.file_uploader("Choose JD file", type=["pdf", "docx", "txt"], key="jd_upload")
        
        if jd_file:
            with st.spinner("Processing JD..."):
                st.session_state.jd_text = load_file(jd_file)
                st.success("JD uploaded successfully!")
    
    st.markdown("---")
    
    if st.session_state.resume_text and st.session_state.jd_text:
        st.subheader("🔍 Analysis Results")
        
        # Initialize analyzer
        if st.session_state.resume_analyzer is None:
            st.session_state.resume_analyzer = ResumeAnalyzer()
        
        analyzer = st.session_state.resume_analyzer
        # Only set resume/jd on analyzer when they differ to avoid resetting modified state on reruns
        if getattr(analyzer, 'resume_text', None) != st.session_state.resume_text:
            analyzer.set_resume(st.session_state.resume_text)
        if getattr(analyzer, 'jd_text', None) != st.session_state.jd_text:
            analyzer.set_jd(st.session_state.jd_text)
        
        # Analyze button
        if st.button("Analyze Resume vs JD", key="btn_analyze"):
            with st.spinner("Analyzing... This may take a moment..."):
                analysis = analyzer.analyze_jd_match()
                st.session_state.analysis_result = analysis
                st.session_state.resume_improvements = analyzer.generate_improvement_suggestions()
                st.session_state.analysis_done = True
        
        # Display results if analysis is done
        if st.session_state.analysis_done and st.session_state.analysis_result:
            analysis = st.session_state.analysis_result
            
            # Display metrics
            col1, col2, col3 = st.columns(3)
            
            with col1:
                match_score = analysis.get("match_score", 0)
                st.metric("Match Score", f"{match_score}%")
            
            with col2:
                matching_skills = len(analysis.get("matching_skills", []))
                st.metric("Matching Skills", matching_skills)
            
            with col3:
                missing_skills = len(analysis.get("missing_skills", []))
                st.metric("Missing Skills", missing_skills)
            
            st.markdown("---")
            
            # Improvements
            st.subheader("📝 Suggested Improvements")
            
            improvements = st.session_state.resume_improvements
            
            if improvements:
                for improvement in improvements:
                    with st.expander(
                        f"{'✅' if improvement.get('accepted') else '❌'} {improvement['category']} - {improvement['priority'].upper()}",
                        expanded=(improvement['priority'] == 'high')
                    ):
                        col1, col2 = st.columns([1, 1])
                        
                        with col1:
                            st.write("**Current:**")
                            st.code(improvement['current'])
                            st.write("**Reason:**")
                            st.write(improvement['reason'])
                        
                        with col2:
                            st.write("**Suggested:**")
                            st.code(improvement['suggested'])
                            
                            col_a, col_r = st.columns(2)
                            with col_a:
                                if st.button("✅ Accept", key=f"accept_{improvement['id']}", disabled=improvement.get('accepted', False)):
                                    st.session_state.resume_improvements[improvement['id']-1]['accepted'] = True
                                    analyzer.accept_improvement(improvement['id'])
                                    st.success("Improvement accepted!")
                            
                            with col_r:
                                if st.button("❌ Reject", key=f"reject_{improvement['id']}"):
                                    st.session_state.resume_improvements[improvement['id']-1]['accepted'] = False
                                    analyzer.reject_improvement(improvement['id'])
                                    st.info("Improvement rejected")
            
            # Summary
            st.markdown("---")
            summary = analyzer.get_improvement_summary()
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Improvements", summary.get('total_improvements', 0))
            with col2:
                st.metric("Accepted", summary.get('total_accepted', 0))
            with col3:
                st.metric("High Priority", summary.get('improvements_by_priority', {}).get('high', 0))
            with col4:
                st.metric("Pending", summary.get('total_pending', 0))
            
            # Save
            st.markdown("---")
            if st.button("💾 Save Improved Resume", key="save_resume"):
                file_path = analyzer.save_improved_resume()
                st.success(f"Resume saved: {file_path}")
    
    elif st.session_state.resume_text:
        st.info("Please upload a Job Description to compare with your resume.")


elif selected_page == "ATS Score":
    st.title("⚡ ATS Score Analysis")
    st.markdown("---")
    
    st.subheader("📄 Upload Resume")
    resume_file = st.file_uploader("Choose resume file", type=["pdf", "docx", "txt"], key="ats_resume_upload")
    
    if resume_file:
        with st.spinner("Processing resume..."):
            st.session_state.resume_text = load_file(resume_file)
            if st.session_state.resume_text and "Error" not in st.session_state.resume_text:
                st.success("Resume uploaded successfully!")
                # Show preview of extracted text
                with st.expander("📋 Preview extracted text"):
                    st.text_area("Extracted content:", st.session_state.resume_text, height=200, disabled=True)
            else:
                st.error(f"Failed to extract resume: {st.session_state.resume_text}")
    
    if st.session_state.resume_text and "Error" not in st.session_state.resume_text:
        st.markdown("---")
        
        # Validate resume content
        if len(st.session_state.resume_text.strip()) < 50:
            st.warning("⚠️ Resume content too short. Please upload a valid resume file.")
        else:
            # Initialize ATS analyzer
            if st.session_state.ats_analyzer is None:
                st.session_state.ats_analyzer = ATSAnalyzer()
            
            ats = st.session_state.ats_analyzer
            ats.set_resume(st.session_state.resume_text)
            
            # Analyze
            if st.button("Calculate ATS Score", key="btn_ats_analyze"):
                with st.spinner("Analyzing ATS compatibility..."):
                    analysis = ats.analyze_ats_score()
                    
                    # Check for errors
                    if "error" in analysis:
                        st.error(f"❌ Analysis failed: {analysis.get('error')}")
                        if "raw_response_preview" in analysis:
                            with st.expander("View API Response"):
                                st.code(analysis.get("raw_response_preview", ""))
                        if "api_response" in analysis:
                            with st.expander("View Raw API Error"):
                                st.code(analysis.get("api_response", ""))
                        st.stop()
                    
                    # Score display
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        score = analysis.get("ats_score", 0)
                        color = "🟢" if score >= 70 else "🟡" if score >= 40 else "🔴"
                        st.metric(f"{color} ATS Score", f"{score}/100")
                    with col2:
                        strengths = len(analysis.get("strengths", []))
                        st.metric("Strengths", strengths)
                    
                    with col3:
                        weaknesses = len(analysis.get("weaknesses", []))
                        st.metric("Weaknesses", weaknesses)
                    
                    with col4:
                        keywords = len(analysis.get("keywords_to_add", []))
                        st.metric("Keywords to Add", keywords)
                    
                    st.markdown("---")
                    
                    # Detailed breakdown
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("✅ Strengths")
                        for strength in analysis.get("strengths", []):
                            st.write(f"• {strength}")
                    
                    with col2:
                        st.subheader("⚠️ Weaknesses")
                        for weakness in analysis.get("weaknesses", []):
                            st.write(f"• {weakness}")
                    
                    st.markdown("---")
                    
                    # Keywords
                    st.subheader("🔑 Keywords to Add")
                    keywords = analysis.get("keywords_to_add", [])
                    st.write(", ".join(keywords) if keywords else "No additional keywords recommended")
                    
                    st.markdown("---")
                    
                    # Formatting issues
                    formatting_issues = ats.check_formatting_issues()
                    if formatting_issues:
                        st.subheader("⚙️ Formatting Issues")
                        for issue in formatting_issues:
                            st.warning(issue)
                    
                    st.markdown("---")
                    
                    # Improvements
                    st.subheader("💡 Improvements")
                    
                    improvements = ats.get_pending_improvements()
                    
                    if improvements:
                        for improvement in improvements:
                            col_accept, col_content = st.columns([0.15, 0.85])
                            
                            with col_content:
                                st.write(f"**{improvement['improvement']}**")
                                st.caption(f"Priority: {improvement['priority'].upper()}")
                            
                            with col_accept:
                                if st.button("✅", key=f"ats_accept_{improvement['id']}", help="Accept"):
                                    ats.accept_improvement(improvement['id'])
                                    st.success("Accepted!")
                                    st.rerun()
                    
                    # Save report
                    if st.button("💾 Save ATS Report", key="save_ats"):
                        file_path = ats.save_ats_report()
                        st.success(f"Report saved: {file_path}")


elif selected_page == "Mock Interview":
    st.title("🎤 Mock Interview")
    st.markdown("---")
    
    st.subheader("📄 Upload Resume (Optional)")
    resume_file = st.file_uploader("Choose resume", type=["pdf", "docx", "txt"], key="interview_resume_upload")
    
    if resume_file:
        with st.spinner("Processing resume..."):
            st.session_state.resume_text = load_file(resume_file)
            st.success("Resume uploaded!")
    
    st.markdown("---")
    
    # Initialize mock interview
    if st.session_state.mock_interview is None:
        st.session_state.mock_interview = MockInterview(st.session_state.resume_text)
    
    interview = st.session_state.mock_interview
    
    col1, col2 = st.columns(2)
    
    with col1:
        num_questions = st.slider("Number of Questions", 1, 10, 5, key="num_questions")
    
    with col2:
        experience_level = st.selectbox(
            "Experience Level",
            ["junior", "mid", "senior"],
            key="experience_level"
        )
    
    if st.button("🚀 Start Interview", key="btn_start_interview"):
        with st.spinner("Generating questions..."):
            interview.generate_questions(
                num_questions=num_questions,
                experience_level=experience_level
            )
            st.success("Questions generated! Let's start...")
            st.rerun()
    
    # Display interview flow
    if interview.questions:
        progress = interview.get_interview_progress()
        
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Progress", f"{progress['completed']}/{progress['total_questions']}")
        with col2:
            st.metric("Completion", f"{progress['completion_percentage']:.1f}%")
        with col3:
            st.metric("Current Score", f"{progress['average_score']:.1f}/10")
        
        display_progress_bar(progress['completed'], progress['total_questions'])
        
        st.markdown("---")
        
        if progress['completed'] < progress['total_questions']:
            # Display current question
            current_q = interview.get_current_question()
            
            st.subheader(f"Question {progress['completed'] + 1}/{progress['total_questions']}")
            st.write(f"**{current_q['question']}**")
            st.caption(f"Category: {current_q['category']} | Duration: {current_q.get('duration_expected', 'N/A')}")
            
            st.markdown("---")
            
            # Answer input
            st.subheader("Your Answer")
            
            answer_type = st.radio("Answer Type", ["Text", "Text with Voice"], key=f"answer_type_{progress['completed']}")
            
            if answer_type == "Text":
                answer_text = st.text_area("Type your answer:", height=150, key=f"answer_{progress['completed']}")
            else:
                st.info("🎙️ Voice input: Speak your answer (coming soon - use text for now)")
                answer_text = st.text_area("Type or describe your answer:", height=150, key=f"answer_voice_{progress['completed']}")
            
            if st.button("✅ Submit Answer", key=f"submit_{progress['completed']}"):
                if answer_text.strip():
                    with st.spinner("Evaluating your answer..."):
                        result = interview.submit_answer(answer_text)
                        
                        st.markdown("---")
                        st.subheader("📊 Evaluation")
                        
                        evaluation = result.get("evaluation", {})
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            score = evaluation.get("score", 0)
                            st.metric("Score", f"{score}/10")
                        
                        with col2:
                            clarity = evaluation.get("clarity_score", 0)
                            st.metric("Clarity", f"{clarity}/10")
                        
                        with col3:
                            completeness = evaluation.get("completeness_score", 0)
                            st.metric("Completeness", f"{completeness}/10")
                        
                        st.markdown("---")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write("**Strengths:**")
                            for strength in evaluation.get("strengths", []):
                                st.write(f"✅ {strength}")
                        
                        with col2:
                            st.write("**Areas for Improvement:**")
                            for improvement in evaluation.get("areas_for_improvement", []):
                                st.write(f"📝 {improvement}")
                        
                        st.markdown("---")
                        
                        st.write("**Feedback:**")
                        st.info(evaluation.get("feedback", "No feedback available"))
                        
                        st.markdown("---")
                        
                        if result["next_question_id"]:
                            st.success("Moving to next question...")
                            st.rerun()
                        else:
                            st.info("Interview completed! Click 'Finish Interview' to see your report.")
                else:
                    st.error("Please provide an answer before submitting.")
        
        else:
            # Interview completed
            st.success("✅ Interview Completed!")
            
            if st.button("📊 Generate Final Report", key="btn_final_report"):
                with st.spinner("Generating comprehensive report..."):
                    report = interview.end_interview()
                    
                    st.markdown("---")
                    st.subheader("📈 Interview Report")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Overall Score", f"{interview.get_average_score():.1f}/10")
                    
                    with col2:
                        st.metric("Performance", report.get("performance_level", "N/A"))
                    
                    with col3:
                        st.metric("Technical", len(report.get("key_strengths", [])))
                    
                    with col4:
                        ready = "✅ Yes" if report.get("ready_for_role") else "⚠️ No"
                        st.metric("Ready for Role", ready)
                    
                    st.markdown("---")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Key Strengths:**")
                        for strength in report.get("key_strengths", []):
                            st.write(f"✅ {strength}")
                    
                    with col2:
                        st.write("**Areas for Improvement:**")
                        for area in report.get("areas_needing_improvement", []):
                            st.write(f"📝 {area}")
                    
                    st.markdown("---")
                    
                    st.write("**Recommendations:**")
                    for rec in report.get("recommendations", []):
                        st.write(f"• {rec}")
                    
                    st.markdown("---")
                    
                    if st.button("💾 Save Interview Results", key="save_interview"):
                        file_path = interview.save_interview_results()
                        st.success(f"Results saved: {file_path}")


elif selected_page == "Results":
    st.title("📁 Results & Reports")
    st.markdown("---")
    
    results_path = Path(RESULTS_FOLDER)
    results_path.mkdir(exist_ok=True)
    
    result_files = list(results_path.glob("*"))
    
    if result_files:
        st.subheader(f"Found {len(result_files)} result files")
        
        col1, col2 = st.columns([0.7, 0.3])
        
        with col1:
            for result_file in sorted(result_files, reverse=True):
                st.write(f"📄 {result_file.name}")
        
        with col2:
            if st.button("🔄 Refresh"):
                st.rerun()
    
    else:
        st.info("No results yet. Complete an analysis or interview to generate results.")


# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; padding: 20px;'>
        <p>🤖 AI Resume & Interview POC | Powered by Groq AI</p>
        <p style='font-size: 12px; color: #666;'>Built with Streamlit</p>
    </div>
    """,
    unsafe_allow_html=True
)
