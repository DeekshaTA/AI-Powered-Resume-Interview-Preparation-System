"""
Resume and JD Analyzer Module
Handles resume parsing, JD analysis, matching, and improvement suggestions
"""
import json
import re
from src.utils import call_groq_api, parse_json_response, save_results, create_prompt_for_analysis


class ResumeAnalyzer:
    def __init__(self):
        self.resume_text = ""
        self.jd_text = ""
        self.extracted_skills = {}
        self.improvements = []
        self.accepted_improvements = []
        self.modified_resume = ""
    
    def set_resume(self, resume_text):
        """Set the resume text"""
        self.resume_text = resume_text
        self.modified_resume = resume_text
    
    def set_jd(self, jd_text):
        """Set the job description text"""
        self.jd_text = jd_text
    
    def extract_skills_and_projects(self):
        """Extract skills and projects from resume"""
        prompt = create_prompt_for_analysis(self.resume_text, task="extract_skills")
        response = call_groq_api(prompt)
        
        self.extracted_skills = parse_json_response(response)
        return self.extracted_skills
    
    def analyze_jd_match(self):
        """Analyze how well resume matches the JD"""
        if not self.jd_text:
            raise ValueError("JD text not set")
        
        prompt = create_prompt_for_analysis(self.resume_text, self.jd_text, task="jd_match")
        response = call_groq_api(prompt)
        
        analysis = parse_json_response(response)
        self.improvements = analysis.get("improvements", [])
        
        return analysis
    
    def generate_improvement_suggestions(self):
        """Generate detailed improvement suggestions for the resume"""
        if not self.improvements:
            self.analyze_jd_match()
        
        suggestions = []
        # Preserve any existing 'accepted' state returned by the analysis or set when user accepts/rejects
        for idx, improvement in enumerate(self.improvements, 1):
            suggestion = {
                "id": idx,
                "category": improvement.get("category", ""),
                "current": improvement.get("current", ""),
                "suggested": improvement.get("suggested", ""),
                "priority": improvement.get("priority", "medium"),
                "reason": improvement.get("reason", ""),
                "accepted": improvement.get("accepted", False)
            }
            suggestions.append(suggestion)
        
        return suggestions
    
    def accept_improvement(self, improvement_id):
        """Accept and apply an improvement to the resume"""
        improvement = self.improvements[improvement_id - 1]
        
        # Replace in resume
        current_text = improvement.get("current", "")
        suggested_text = improvement.get("suggested", "")
        
        if current_text and suggested_text:
            self.modified_resume = self.modified_resume.replace(current_text, suggested_text)
        
        # Mark as accepted
        improvement["accepted"] = True
        self.accepted_improvements.append(improvement)
        
        return True
    
    def reject_improvement(self, improvement_id):
        """Reject an improvement"""
        if improvement_id - 1 < len(self.improvements):
            self.improvements[improvement_id - 1]["accepted"] = False
            return True
        return False
    
    def get_pending_improvements(self):
        """Get list of improvements not yet reviewed"""
        # Consider an improvement pending if it is not explicitly accepted
        return [imp for imp in self.improvements if not imp.get("accepted", False)]
    
    def generate_rewritten_bullet_points(self):
        """Generate better bullet points for the resume"""
        prompt = f"""
        Review the following resume and rewrite the bullet points to be more impactful and ATS-friendly.
        Focus on:
        1. Adding action verbs
        2. Quantifying achievements
        3. Including relevant keywords
        4. Improving clarity
        
        Resume:
        {self.modified_resume}
        
        Provide the rewritten bullet points with explanations.
        """
        
        response = call_groq_api(prompt)
        return response
    
    def save_improved_resume(self, filename="improved_resume.txt"):
        """Save the improved resume to results folder"""
        content = {
            "original_resume": self.resume_text,
            "improved_resume": self.modified_resume,
            "accepted_improvements": self.accepted_improvements,
            "total_improvements": len(self.improvements),
            "total_accepted": len(self.accepted_improvements)
        }
        
        file_path = save_results(filename, content, file_format="txt")
        return file_path
    
    def get_improvement_summary(self):
        """Get summary of all improvements"""
        summary = {
            "total_improvements": len(self.improvements),
            "total_accepted": len(self.accepted_improvements),      # Fixed: was "accepted"
            "total_pending": len(self.get_pending_improvements()),   # Fixed: was "pending"
            "improvements_by_priority": {
                "high": len([imp for imp in self.improvements if imp.get("priority") == "high"]),
                "medium": len([imp for imp in self.improvements if imp.get("priority") == "medium"]),
                "low": len([imp for imp in self.improvements if imp.get("priority") == "low"])
            }
        }
        return summary


class ResumeImprover:
    def __init__(self, resume_text):
        self.resume_text = resume_text
    
    def generate_learning_roadmap(self, missing_skills):
        """Generate a learning roadmap for missing skills"""
        skills_str = ", ".join(missing_skills)
        
        prompt = f"""
        Create a comprehensive learning roadmap to acquire these skills:
        {skills_str}
        
        For each skill, provide:
        1. Why it's important
        2. Prerequisites
        3. Learning resources (online courses, books, etc.)
        4. Estimated time to learn
        5. Practical projects to build
        6. How to demonstrate on resume/portfolio
        
        Format as a detailed guide.
        """
        
        response = call_groq_api(prompt)
        return response
    
    def generate_interview_questions(self, skills):
        """Generate potential interview questions based on resume skills"""
        skills_str = ", ".join(skills)
        
        prompt = f"""
        Generate 10 potential interview questions for a candidate with these skills:
        {skills_str}
        
        Include:
        1. Technical questions (40%)
        2. Behavioral questions (40%)
        3. Scenario-based questions (20%)
        
        For each question, provide:
        - The question
        - What skills/qualities it assesses
        - Example good answer structure
        """
        
        response = call_groq_api(prompt)
        return response
    
    def suggest_portfolio_projects(self, skills):
        """Suggest portfolio projects to showcase skills"""
        skills_str = ", ".join(skills)
        
        prompt = f"""
        Suggest 5 portfolio projects that would showcase these skills:
        {skills_str}
        
        For each project, provide:
        1. Project name and description
        2. Technologies to use
        3. Key features to implement
        4. Why it's impressive for hiring managers
        5. How to present it (GitHub, live demo, etc.)
        """
        
        response = call_groq_api(prompt)
        return response