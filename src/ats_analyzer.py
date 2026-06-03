"""
ATS Score Analyzer Module
Analyzes resume for ATS compatibility and general improvements
"""
from src.utils import call_groq_api, parse_json_response, save_results, create_prompt_for_analysis


class ATSAnalyzer:
    def __init__(self):
        self.resume_text = ""
        self.ats_score = 0
        self.analysis_results = {}
        self.improvements = []
        self.modified_resume = ""
        self.accepted_improvements = []
    
    def set_resume(self, resume_text):
        """Set the resume text for analysis"""
        self.resume_text = resume_text
        self.modified_resume = resume_text
    
    def analyze_ats_score(self):
        """Analyze resume for ATS compatibility"""
        prompt = create_prompt_for_analysis(self.resume_text, task="ats_score")
        response = call_groq_api(prompt)
        
        # Check if response is an error JSON string
        if response.startswith('{"error"'):
            print(f"[ERROR] API returned error: {response}")
            self.analysis_results = {"error": "API call failed", "api_response": response}
            return self.analysis_results
        
        self.analysis_results = parse_json_response(response)
        
        # Check if parsing resulted in an error
        if "error" in self.analysis_results:
            print(f"[ERROR] Parse error: {self.analysis_results}")
            return self.analysis_results
        
        self.ats_score = self.analysis_results.get("ats_score", 0)
        
        # Convert improvements to structured format
        improvements_list = self.analysis_results.get("improvements", [])
        self.improvements = [
            {
                "id": idx + 1,
                "improvement": imp,
                "priority": self._calculate_priority(idx),
                "accepted": False
            }
            for idx, imp in enumerate(improvements_list)
        ]
        
        return self.analysis_results
    
    def _calculate_priority(self, index):
        """Calculate priority based on position"""
        if index < 2:
            return "high"
        elif index < 4:
            return "medium"
        else:
            return "low"
    
    def get_ats_score_details(self):
        """Get detailed breakdown of ATS score"""
        if not self.analysis_results:
            self.analyze_ats_score()
        
        return {
            "ats_score": self.ats_score,
            "strengths": self.analysis_results.get("strengths", []),
            "weaknesses": self.analysis_results.get("weaknesses", []),
            "keywords_to_add": self.analysis_results.get("keywords_to_add", []),
            "formatting_issues": self.analysis_results.get("formatting_issues", []),
            "overall_status": self._get_score_status(self.ats_score)
        }
    
    def _get_score_status(self, score):
        """Determine score status"""
        if score >= 85:
            return "Excellent"
        elif score >= 70:
            return "Good"
        elif score >= 40:
            return "Fair"
        else:
            return "Poor"
    
    def get_pending_improvements(self):
        """Get improvements not yet reviewed"""
        return [imp for imp in self.improvements if not imp.get("accepted")]
    
    def accept_improvement(self, improvement_id):
        """Accept an improvement suggestion"""
        for improvement in self.improvements:
            if improvement["id"] == improvement_id:
                improvement["accepted"] = True
                self.accepted_improvements.append(improvement)
                
                # Apply the improvement to resume
                # For ATS score, improvements are suggestions rather than exact replacements
                return True
        return False
    
    def reject_improvement(self, improvement_id):
        """Reject an improvement suggestion"""
        for improvement in self.improvements:
            if improvement["id"] == improvement_id:
                improvement["accepted"] = False
                return True
        return False
    
    def generate_detailed_recommendations(self):
        """Generate detailed recommendations for improvement"""
        prompt = f"""
        Based on the following resume with ATS score of {self.ats_score}, provide detailed recommendations:
        
        Resume:
        {self.resume_text}
        
        Provide specific, actionable recommendations including:
        1. Formatting improvements
        2. Keyword optimization
        3. Section restructuring
        4. Content enhancement
        5. ATS-friendly features to add
        
        Be very specific and practical.
        """
        
        response = call_groq_api(prompt)
        return response
    
    def check_formatting_issues(self):
        """Check for common ATS formatting issues"""
        issues = []
        
        # Check for common formatting problems
        if any(symbol in self.resume_text for symbol in ['•', '○', '◆']):
            issues.append("Uses special bullet characters - ATS may not parse correctly")
        
        if "###" in self.resume_text or "---" in self.resume_text:
            issues.append("Contains special dividers that ATS may not handle")
        
        if self.resume_text.count("\n") < 5:
            issues.append("Very few line breaks - might indicate formatting issues")
        
        if any(word.isupper() for word in self.resume_text.split() if len(word) > 5):
            issues.append("Multiple words in all caps - reduce for better readability")
        
        return issues
    
    def extract_keywords_density(self):
        """Analyze keyword density in resume"""
        # List of important job-related keywords
        important_keywords = [
            "python", "java", "javascript", "sql", "aws", "azure", "gcp",
            "project management", "leadership", "communication", "problem solving",
            "agile", "machine learning", "data analysis", "devops", "ci/cd"
        ]
        
        resume_lower = self.resume_text.lower()
        keyword_density = {}
        
        for keyword in important_keywords:
            count = resume_lower.count(keyword)
            if count > 0:
                keyword_density[keyword] = count
        
        return keyword_density
    
    def save_ats_report(self, filename="ats_report.txt"):
        """Save ATS analysis report"""
        content = {
            "ATS_SCORE": self.ats_score,
            "STATUS": self._get_score_status(self.ats_score),
            "ANALYSIS": self.analysis_results,
            "IMPROVEMENTS_SUGGESTED": len(self.improvements),
            "IMPROVEMENTS_ACCEPTED": len(self.accepted_improvements),
            "FORMATTING_ISSUES": self.check_formatting_issues(),
            "KEYWORD_DENSITY": self.extract_keywords_density()
        }
        
        file_path = save_results(filename, content, file_format="txt")
        return file_path
    
    def get_improvement_summary(self):
        """Get summary of improvements"""
        return {
            "total_improvements": len(self.improvements),
            "accepted": len(self.accepted_improvements),
            "pending": len(self.get_pending_improvements()),
            "ats_score": self.ats_score,
            "status": self._get_score_status(self.ats_score)
        }


class QuickATSCheck:
    """Quick ATS check for specific resume issues"""
    
    @staticmethod
    def check_resume(resume_text):
        """Quick check of resume"""
        prompt = f"""
        Give a quick ATS compatibility assessment of this resume.
        
        Resume:
        {resume_text}
        
        Provide in JSON format:
        {{
            "critical_issues": [<list of critical issues>],
            "quick_wins": [<list of quick improvements that will boost score>],
            "estimated_score": <number>,
            "top_3_actions": [<list>]
        }}
        """
        
        response = call_groq_api(prompt)
        return parse_json_response(response)
