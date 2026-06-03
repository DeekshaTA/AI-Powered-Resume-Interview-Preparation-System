"""
Mock Interview Module
Conducts interactive mock interviews with questions and evaluations
"""
import json
from datetime import datetime
from src.utils import call_groq_api, parse_json_response, save_results


class MockInterview:
    def __init__(self, resume_text=""):
        self.resume_text = resume_text
        self.questions = []
        self.answers = []
        self.evaluations = []
        self.current_question_index = 0
        self.interview_data = {
            "start_time": datetime.now().isoformat(),
            "questions": [],
            "answers": [],
            "evaluations": [],
            "overall_score": 0
        }
    
    def set_resume(self, resume_text):
        """Set candidate's resume for context"""
        self.resume_text = resume_text
    
    def generate_questions(self, num_questions=5, skills=None, experience_level="mid"):
        """Generate interview questions"""
        skill_context = ""
        if skills:
            skill_context = f"The candidate has skills in: {', '.join(skills)}"
        
        prompt = f"""
        Generate {num_questions} interview questions for a {experience_level}-level candidate.
        {skill_context}
        
        Mix of:
        - 2 Technical questions
        - 2 Behavioral questions
        - 1 Scenario-based question
        
        Make questions specific and professional. Return as JSON array with format:
        [
            {{
                "id": 1,
                "question": "<question>",
                "category": "<technical/behavioral/scenario>",
                "expected_skills": [<list>],
                "duration_expected": "<duration>"
            }}
        ]
        
        {f'Resume context: {self.resume_text[:500]}' if self.resume_text else ''}
        """
        
        response = call_groq_api(prompt)
        parsed = parse_json_response(response)

        if isinstance(parsed, list) and parsed:
            self.questions = parsed
        else:
            fallback_message = '[WARNING] AI question generation failed or returned an invalid result. Using fallback questions.'
            print(fallback_message)
            self.questions = self._generate_fallback_questions(num_questions, skills, experience_level)

        return self.questions

    def _generate_fallback_questions(self, num_questions, skills=None, experience_level="mid"):
        """Generate a simple fallback set of interview questions quickly."""
        skill_text = ', '.join(skills) if skills else 'general technical skills'
        templates = [
            {
                'category': 'technical',
                'question': f'Explain a challenging technical problem you solved that involved {skill_text}.',
                'expected_skills': skills or ['problem solving', 'technical knowledge'],
                'duration_expected': '2-3 minutes'
            },
            {
                'category': 'technical',
                'question': f'Describe a project where you used {skill_text} to deliver a successful result.',
                'expected_skills': skills or ['project execution', 'collaboration'],
                'duration_expected': '2-3 minutes'
            },
            {
                'category': 'behavioral',
                'question': 'Tell me about a time when you had to work through a difficult team conflict.',
                'expected_skills': ['communication', 'teamwork', 'conflict resolution'],
                'duration_expected': '2-3 minutes'
            },
            {
                'category': 'behavioral',
                'question': 'Describe how you prioritize your tasks when faced with competing deadlines.',
                'expected_skills': ['time management', 'organization'],
                'duration_expected': '2-3 minutes'
            },
            {
                'category': 'scenario',
                'question': 'How would you handle a situation where a key project requirement changed at the last minute?',
                'expected_skills': ['adaptability', 'decision making', 'stakeholder management'],
                'duration_expected': '2-3 minutes'
            }
        ]
        return [
            {**templates[i % len(templates)], 'id': i + 1}
            for i in range(num_questions)
        ]
    
    def get_current_question(self):
        """Get the current question"""
        if self.current_question_index < len(self.questions):
            return self.questions[self.current_question_index]
        return None
    
    def submit_answer(self, answer_text, answer_audio=None):
        """Submit answer to current question"""
        if self.current_question_index >= len(self.questions):
            return {"status": "error", "message": "No more questions"}
        
        current_question = self.questions[self.current_question_index]
        
        answer_record = {
            "question_id": current_question.get("id"),
            "question": current_question.get("question"),
            "answer_text": answer_text,
            "answer_audio": answer_audio is not None,
            "submitted_at": datetime.now().isoformat()
        }
        
        self.answers.append(answer_record)
        self.interview_data["answers"].append(answer_record)
        
        # Evaluate the answer
        evaluation = self.evaluate_answer(current_question, answer_text)
        self.evaluations.append(evaluation)
        self.interview_data["evaluations"].append(evaluation)
        
        # Move to next question
        self.current_question_index += 1
        
        return {
            "status": "success",
            "evaluation": evaluation,
            "next_question_id": self.current_question_index + 1 if self.current_question_index < len(self.questions) else None,
            "progress": f"{self.current_question_index}/{len(self.questions)}"
        }
    
    def evaluate_answer(self, question, answer_text):
        """Evaluate a single answer"""
        expected_skills = ", ".join(question.get("expected_skills", []))
        
        prompt = f"""
        Evaluate this interview answer based on the question asked.
        
        Question: {question.get("question")}
        Category: {question.get("category")}
        Expected Skills: {expected_skills}
        
        Answer: {answer_text}
        
        Provide evaluation in JSON format:
        {{
            "score": <1-10>,
            "strengths": [<list of 3-4 strengths>],
            "areas_for_improvement": [<list of 2-3 improvements>],
            "feedback": "<detailed feedback>",
            "skills_demonstrated": [<list>],
            "clarity_score": <1-10>,
            "completeness_score": <1-10>,
            "confidence_indicators": [<list>]
        }}
        """
        
        response = call_groq_api(prompt)
        evaluation = parse_json_response(response)
        
        return evaluation
    
    def get_interview_progress(self):
        """Get current interview progress"""
        return {
            "total_questions": len(self.questions),
            "completed": self.current_question_index,
            "pending": len(self.questions) - self.current_question_index,
            "completion_percentage": (self.current_question_index / len(self.questions) * 100) if self.questions else 0,
            "average_score": self.get_average_score()
        }
    
    def get_average_score(self):
        """Calculate average score from evaluations"""
        if not self.evaluations:
            return 0
        
        scores = [eval.get("score", 0) for eval in self.evaluations]
        return sum(scores) / len(scores) if scores else 0
    
    def end_interview(self):
        """End the interview and generate report"""
        if self.current_question_index < len(self.questions):
            self.interview_data["end_time"] = datetime.now().isoformat()
            self.interview_data["status"] = "incomplete"
        else:
            self.interview_data["end_time"] = datetime.now().isoformat()
            self.interview_data["status"] = "completed"
        
        overall_score = self.get_average_score()
        self.interview_data["overall_score"] = overall_score
        
        return self.generate_report()
    
    def generate_report(self):
        """Generate comprehensive interview report"""
        overall_score = self.get_average_score()

        prompt = f"""
        Generate a comprehensive interview report based on these evaluations:

        {json.dumps(self.evaluations, indent=2)}

        Provide JSON format:
        {{
            "overall_score": {overall_score},
            "performance_level": "<excellent/good/average/below_average>",
            "key_strengths": [<top 5 strengths>],
            "areas_needing_improvement": [<top 5 areas>],
            "technical_assessment": "<assessment>",
            "communication_skills": "<assessment>",
            "problem_solving_approach": "<assessment>",
            "recommendations": [<list of recommendations>],
            "ready_for_role": <true/false>,
            "suggested_focus_areas": [<list>]
        }}
        """

        response = call_groq_api(prompt)
        report = parse_json_response(response)

        if not isinstance(report, dict):
            report = {}

        report.setdefault('overall_score', overall_score)
        report.setdefault('performance_level', self._performance_level(overall_score))
        report.setdefault('feedback', 'The AI report could not be generated fully; review answer evaluations for improvement suggestions.')
        report.setdefault('strengths', self._aggregate_report_items('strengths'))
        report.setdefault('areas_for_improvement', self._aggregate_report_items('areas_for_improvement'))
        report.setdefault('technical_assessment', report.get('technical_assessment', 'Review your technical responses and clarify your approach.'))
        report.setdefault('communication_skills', report.get('communication_skills', 'Focus on clarity, structure, and concise communication.'))
        report.setdefault('problem_solving_approach', report.get('problem_solving_approach', 'Highlight how you analyze problems and decide on solutions.'))
        report.setdefault('recommendations', report.get('recommendations', ['Practice structured answers and emphasize clear examples.']))
        report.setdefault('ready_for_role', report.get('ready_for_role', False))
        report.setdefault('suggested_focus_areas', report.get('suggested_focus_areas', ['Answer clarity', 'Relevant examples', 'Confidence']))

        return report

    def _performance_level(self, score):
        if score >= 8:
            return 'excellent'
        if score >= 6:
            return 'good'
        if score >= 4:
            return 'average'
        return 'below_average'

    def _aggregate_report_items(self, key):
        items = []
        for evaluation in self.evaluations:
            if isinstance(evaluation, dict) and evaluation.get(key):
                value = evaluation.get(key)
                if isinstance(value, list):
                    items.extend(value)
                elif isinstance(value, str):
                    items.append(value)
        # Deduplicate while preserving order
        seen = set()
        result = []
        for item in items:
            if item and item not in seen:
                seen.add(item)
                result.append(item)
        return result[:5]

    def save_interview_results(self, filename="interview_results.txt"):
        """Save interview results"""
        report = self.generate_report()

        content = {
            "INTERVIEW_SUMMARY": {
                "Total Questions": len(self.questions),
                "Completed": self.current_question_index,
                "Overall Score": self.get_average_score(),
                "Status": self.interview_data.get("status", "in_progress"),
                "Date": self.interview_data.get("start_time")
            },
            "DETAILED_REPORT": report,
            "QUESTION_BREAKDOWN": [
                {
                    "Question": q.get("question"),
                    "Answer": self.answers[idx].get("answer_text") if idx < len(self.answers) else "Not answered",
                    "Evaluation": self.evaluations[idx] if idx < len(self.evaluations) else {}
                }
                for idx, q in enumerate(self.questions)
            ]
        }

        file_path = save_results(filename, content, file_format="txt")
        return file_path
    
    def get_score_breakdown(self):
        """Get score breakdown by category"""
        categories = {}
        
        for question, evaluation in zip(self.questions, self.evaluations):
            category = question.get("category", "unknown")
            score = evaluation.get("score", 0)
            
            if category not in categories:
                categories[category] = []
            categories[category].append(score)
        
        breakdown = {}
        for category, scores in categories.items():
            breakdown[category] = {
                "average": sum(scores) / len(scores),
                "count": len(scores)
            }
        
        return breakdown


class InterviewFeedback:
    """Generate detailed feedback for interview performance"""
    
    @staticmethod
    def generate_improvement_plan(evaluations, skills_to_develop):
        """Generate personalized improvement plan"""
        prompt = f"""
        Based on these interview evaluations and skills to develop:
        
        Evaluations: {json.dumps(evaluations[:3], indent=2)}
        Skills to develop: {', '.join(skills_to_develop)}
        
        Create a detailed improvement plan including:
        1. Immediate actions (this week)
        2. Short-term goals (1 month)
        3. Long-term goals (3 months)
        4. Resources and learning materials
        5. Practice exercises
        
        Make it specific and actionable.
        """
        
        response = call_groq_api(prompt)
        return response
    
    @staticmethod
    def get_communication_tips(evaluation_score):
        """Get communication tips based on performance"""
        prompt = f"""
        The candidate scored {evaluation_score}/10 on their interview.
        
        Provide 5 specific communication tips to improve their interview performance.
        Focus on: clarity, confidence, pacing, technical explanation, and engagement.
        """
        
        response = call_groq_api(prompt)
        return response
