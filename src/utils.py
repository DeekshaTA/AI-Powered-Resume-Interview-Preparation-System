"""
Utility functions for AI POC
"""
import json
import os
import re
from datetime import datetime
from pathlib import Path
import pdfplumber
import docx
from groq import Groq

from config.settings import GROQ_API_KEY, RESULTS_FOLDER, UPLOAD_FOLDER

# Initialize Groq client
if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found! Please set GROQ_API_KEY in .env file or as environment variable."
    )

client = Groq(api_key=GROQ_API_KEY)


def extract_text_from_pdf(file_path):
    """Extract text from PDF file"""
    try:
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text
    except Exception as e:
        return f"Error reading PDF: {str(e)}"


def extract_text_from_docx(file_path):
    """Extract text from DOCX file"""
    try:
        doc = docx.Document(file_path)
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        return text
    except Exception as e:
        return f"Error reading DOCX: {str(e)}"


def extract_pdf_as_json(file_path):
    """Extract PDF content as structured JSON with pages and basic metadata"""
    try:
        data = {
            "file": str(file_path),
            "num_pages": 0,
            "pages": []
        }
        with pdfplumber.open(file_path) as pdf:
            data["num_pages"] = len(pdf.pages)
            for i, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text() or ""
                data["pages"].append({
                    "page_number": i,
                    "text": page_text
                })

        return data
    except Exception as e:
        return {"error": f"Error extracting PDF: {str(e)}"}


def extract_text_from_file(file_path):
    """Extract text from PDF or DOCX file"""
    if file_path.endswith('.pdf'):
        return extract_text_from_pdf(file_path)
    elif file_path.endswith('.docx'):
        return extract_text_from_docx(file_path)
    elif file_path.endswith('.txt'):
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    else:
        return "Unsupported file format"


def call_groq_api(prompt, model="llama-3.3-70b-versatile", temperature=0.7, json_format=False):
    """
    Call Groq API with the given prompt
    
    Args:
        prompt: The prompt to send to the AI
        model: The model to use (default: llama-3.3-70b-versatile)
        temperature: Temperature for response generation
        json_format: If True, expects JSON response
    
    Returns:
        Response text from Groq API or JSON error object
    """
    try:
        # Validate prompt has content
        if not prompt or len(prompt.strip()) < 20:
            error_resp = {"error": "Prompt too short or empty", "code": "INVALID_PROMPT"}
            log_activity("api_error", error_resp, "failed")
            return json.dumps(error_resp)
        
        if json_format:
            prompt += "\n\nPlease respond ONLY with valid JSON format, no other text."
        
        # Log the prompt length for debugging
        log_activity("api_call", {"prompt_length": len(prompt), "model": model}, "pending")
        
        print(f"[DEBUG] Calling Groq API with model: {model}")
        print(f"[DEBUG] API Key present: {bool(GROQ_API_KEY)}")
        print(f"[DEBUG] Prompt length: {len(prompt)}")
        
        # Use chat.completions.create() - the correct Groq API method
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
        )

        # Validate choices
        choices = getattr(response, "choices", None)
        if not choices or len(choices) == 0:
            error_resp = {"error": "Empty response from API", "code": "EMPTY_RESPONSE"}
            log_activity("api_error", error_resp, "failed")
            return json.dumps(error_resp)

        # Extract message content robustly
        message_obj = choices[0].message if hasattr(choices[0], "message") else None
        response_content = None
        if message_obj is not None:
            response_content = getattr(message_obj, "content", None)
        else:
            # Fallback: try to access a text attribute
            response_content = getattr(choices[0], "text", None)

        # Normalize content to string
        response_text = None
        if isinstance(response_content, str):
            response_text = response_content
        elif isinstance(response_content, (dict, list)):
            try:
                response_text = json.dumps(response_content)
            except Exception:
                response_text = str(response_content)
        else:
            response_text = str(response_content)

        if not response_text or response_text.strip() == "":
            error_resp = {"error": "Empty response text from API", "code": "EMPTY_TEXT"}
            log_activity("api_error", error_resp, "failed")
            return json.dumps(error_resp)

        print(f"[DEBUG] API Response length: {len(response_text)}")
        print(f"[DEBUG] Response preview: {response_text[:200]}...")

        log_activity("api_response", {"response_length": len(response_text), "model": model}, "success")
        return response_text
        
    except Exception as e:
        error_resp = {"error": f"Error calling Groq API: {str(e)}", "code": "API_ERROR", "details": str(e)}
        log_activity("api_error", error_resp, "failed")
        print(f"[ERROR] Groq API Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return json.dumps(error_resp)


def parse_json_response(response_text):
    """Parse JSON response from AI"""
    try:
        if not response_text:
            return {"error": "Empty response", "code": "EMPTY_RESPONSE"}
        
        # First try to parse as direct JSON
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            pass
        
        # Try to extract JSON from the response using better regex
        json_patterns = [
            r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}',  # JSON with potential nested braces
            r'\{.*\}',  # Greedy pattern
        ]
        
        for pattern in json_patterns:
            json_match = re.search(pattern, response_text, re.DOTALL)
            if json_match:
                try:
                    result = json.loads(json_match.group())
                    print(f"[DEBUG] Parsed JSON successfully")
                    return result
                except json.JSONDecodeError:
                    continue
        
        # If all else fails, return error with preview
        print(f"[ERROR] Could not parse response as JSON")
        print(f"[DEBUG] Response preview: {response_text[:300]}")
        return {
            "error": "Failed to parse JSON response",
            "code": "PARSE_ERROR",
            "raw_response_preview": response_text[:300] if len(response_text) > 300 else response_text
        }
    except Exception as e:
        print(f"[ERROR] Exception in parse_json_response: {str(e)}")
        return {
            "error": f"Exception parsing response: {str(e)}",
            "code": "PARSE_EXCEPTION"
        }


def save_results(filename, content, file_format="txt"):
    """Save results to file"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename_with_timestamp = f"{timestamp}_{filename}"
        
        results_path = Path(RESULTS_FOLDER)
        results_path.mkdir(exist_ok=True)
        
        file_path = results_path / filename_with_timestamp
        
        if file_format == "json":
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(content, f, indent=2)
        elif file_format == "docx":
            doc = docx.Document()
            if isinstance(content, dict):
                for key, value in content.items():
                    doc.add_paragraph(f"{key}:")
                    doc.add_paragraph(str(value))
            else:
                doc.add_paragraph(content)
            doc.save(file_path)
        else:  # txt
            with open(file_path, 'w', encoding='utf-8') as f:
                if isinstance(content, dict):
                    for key, value in content.items():
                        f.write(f"{key}:\n{value}\n\n")
                else:
                    f.write(str(content))
        
        return str(file_path)
    except Exception as e:
        return f"Error saving results: {str(e)}"


def create_prompt_for_analysis(resume_text, jd_text=None, task="analyze"):
    """Create a prompt for resume analysis"""
    if task == "ats_score":
        return f"""Analyze the following resume and provide an ATS (Applicant Tracking System) score.

Resume:
{resume_text}

You MUST respond with ONLY valid JSON, no other text before or after.

Provide:
1. ATS Score (0-100)
2. Strengths (list of 5-7 items)
3. Weaknesses (list of 5-7 items)
4. Keywords that should be added
5. Formatting issues if any
6. Specific improvements needed

Respond in this EXACT JSON format:
{{
    "ats_score": 0,
    "strengths": ["item1", "item2"],
    "weaknesses": ["item1", "item2"],
    "keywords_to_add": ["keyword1", "keyword2"],
    "formatting_issues": ["issue1"],
    "improvements": ["specific improvement 1"]
}}

IMPORTANT: Return ONLY the JSON object, nothing else."""
    
    elif task == "jd_match":
        return f"""Compare the following resume with the job description and provide a match analysis.

Resume:
{resume_text}

Job Description:
{jd_text}

You MUST respond with ONLY valid JSON, no other text.

Respond in this EXACT JSON format:
{{
    "match_score": 0,
    "matching_skills": ["skill1"],
    "missing_skills": ["skill1"],
    "missing_keywords": ["keyword1"],
    "improvements": [
        {{
            "category": "Skills",
            "current": "current text",
            "suggested": "suggested text",
            "priority": "high",
            "reason": "why needed"
        }}
    ]
}}

IMPORTANT: Return ONLY the JSON object, nothing else."""
    elif task == "extract_skills":
        return f"""
        Extract skills and projects from the following resume.
        
        Resume:
        {resume_text}
        
        Respond in JSON format:
        {{
            "technical_skills": [<list>],
            "soft_skills": [<list>],
            "projects": [{{
                "name": "<name>",
                "description": "<description>",
                "technologies": [<list>]
            }}],
            "experience": [{{
                "company": "<name>",
                "position": "<title>",
                "duration": "<duration>",
                "achievements": [<list>]
            }}]
        }}
        """


def format_bullet_point_improvement(original, suggested, reason):
    """Format an improvement suggestion"""
    return f"""
    **Original:** {original}
    **Suggested:** {suggested}
    **Reason:** {reason}
    """


def log_activity(activity_type, data, status="success"):
    """Log activities for debugging"""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "activity": activity_type,
        "data": data,
        "status": status
    }
    
    log_file = Path(RESULTS_FOLDER) / "activity_log.json"
    
    try:
        if log_file.exists():
            with open(log_file, 'r') as f:
                logs = json.load(f)
        else:
            logs = []
        
        logs.append(log_entry)
        
        with open(log_file, 'w') as f:
            json.dump(logs, f, indent=2)
    except Exception as e:
        print(f"Error logging activity: {str(e)}")
