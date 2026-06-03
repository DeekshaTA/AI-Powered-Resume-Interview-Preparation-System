"""
Sample Data Generator for Testing
Run this to generate sample resume and JD files for testing
"""
import os
from pathlib import Path

def create_sample_resume():
    """Create a sample resume file"""
    sample_resume = """
JOHN DOE
New York, NY | (555) 123-4567 | john.doe@email.com | linkedin.com/in/johndoe

PROFESSIONAL SUMMARY
Experienced Software Engineer with 5+ years in full-stack development. Proficient in Python, 
JavaScript, and cloud technologies. Strong track record of delivering scalable solutions and 
leading cross-functional teams.

TECHNICAL SKILLS
• Programming Languages: Python, JavaScript, Java, SQL
• Web Frameworks: Django, React, FastAPI
• Cloud Platforms: AWS (EC2, S3, Lambda), Google Cloud Platform
• Databases: PostgreSQL, MongoDB, Redis
• Tools & Technologies: Git, Docker, Jenkins, Kubernetes
• Soft Skills: Team Leadership, Project Management, Communication, Problem Solving

PROFESSIONAL EXPERIENCE

Senior Software Engineer | Tech Solutions Inc. | New York, NY | Jan 2020 - Present
• Led development of microservices architecture using Python and Django, serving 1M+ daily users
• Reduced API response time by 40% through optimization and caching strategies
• Mentored 3 junior developers and conducted code reviews for team of 8
• Implemented CI/CD pipeline using Jenkins, reducing deployment time from 2 hours to 15 minutes
• Collaborated with product team to define technical requirements and roadmap

Software Engineer | Digital Innovations Ltd. | New York, NY | Jun 2018 - Dec 2019
• Developed full-stack web application using React and Django, improving user engagement by 35%
• Designed and implemented REST APIs serving mobile and web clients
• Optimized database queries reducing load times by 50%
• Participated in Agile sprints with bi-weekly releases

Junior Developer | StartUp Co. | New York, NY | Jun 2017 - May 2018
• Built responsive web interfaces using React and Bootstrap
• Maintained and enhanced existing features in legacy codebase
• Fixed critical bugs and improved application performance
• Collaborated with team in fast-paced startup environment

PROJECTS
• Resume ATS Analyzer - Python ML project to analyze resume compatibility with job requirements
• E-commerce Platform - Full-stack Django/React application with 50k+ products
• Chat Application - Real-time messaging system using WebSockets and MongoDB

EDUCATION
Bachelor of Science in Computer Science
State University, Graduation: May 2017
GPA: 3.8/4.0

CERTIFICATIONS
• AWS Solutions Architect Associate (2019)
• Python Professional Certification (2018)

LANGUAGES
• English (Native)
• Spanish (Conversational)
    """
    
    samples_path = Path("samples")
    samples_path.mkdir(exist_ok=True)
    
    with open(samples_path / "sample_resume.txt", "w") as f:
        f.write(sample_resume)
    
    print(f"✅ Sample resume created: samples/sample_resume.txt")
    return sample_resume


def create_sample_jd():
    """Create a sample job description"""
    sample_jd = """
JOB DESCRIPTION
Senior Full Stack Developer

Company: TechCorp Solutions
Location: New York, NY (Remote Available)
Job Type: Full-time
Salary: $120,000 - $160,000

ABOUT US
TechCorp Solutions is a leading provider of enterprise software solutions serving Fortune 500 companies.
We're looking for talented engineers to join our growing team.

JOB SUMMARY
We are seeking an experienced Senior Full Stack Developer to join our engineering team. 
You will be responsible for designing and developing scalable web applications, leading technical initiatives, 
and mentoring junior developers.

KEY RESPONSIBILITIES
• Design and develop scalable web applications using modern frameworks
• Architect and implement microservices-based solutions
• Lead technical discussions and design reviews
• Mentor junior developers and conduct code reviews
• Optimize application performance and database queries
• Implement automated testing and CI/CD pipelines
• Collaborate with product management on feature definition
• Ensure code quality and security best practices

REQUIRED QUALIFICATIONS
• 5+ years of professional software development experience
• Strong proficiency in Python or similar backend language
• Experience with JavaScript/React for frontend development
• Solid understanding of SQL and database design
• Experience with cloud platforms (AWS, GCP, or Azure)
• Knowledge of Docker and containerization
• Experience with version control systems (Git)
• Strong problem-solving and communication skills
• Bachelor's degree in Computer Science or related field

PREFERRED QUALIFICATIONS
• Experience with microservices architecture
• Kubernetes and orchestration experience
• CI/CD pipeline implementation (Jenkins, GitLab CI)
• NoSQL database experience (MongoDB)
• AWS certification
• Experience with Agile/Scrum methodologies
• Open source contributions
• API design and REST principles expertise

TECHNICAL SKILLS REQUIRED
• Python (Django, FastAPI)
• JavaScript/React
• PostgreSQL
• Docker
• AWS
• RESTful API Design
• Microservices Architecture
• Git

NICE TO HAVE
• Machine Learning basics
• GraphQL experience
• Kubernetes
• Terraform
• Apache Kafka
• System Design expertise

WHAT WE OFFER
• Competitive salary and benefits
• Health insurance, 401(k), paid time off
• Professional development opportunities
• Flexible work arrangements
• Collaborative team environment
• Latest technologies and tools
• Career growth opportunities

HOW TO APPLY
Submit your resume and portfolio to careers@techcorp.com
    """
    
    samples_path = Path("samples")
    samples_path.mkdir(exist_ok=True)
    
    with open(samples_path / "sample_jd.txt", "w") as f:
        f.write(sample_jd)
    
    print(f"✅ Sample JD created: samples/sample_jd.txt")
    return sample_jd


if __name__ == "__main__":
    print("Generating sample files for testing...")
    print()
    
    create_sample_resume()
    create_sample_jd()
    
    print()
    print("✅ Sample files ready!")
    print("📁 Location: samples/")
    print()
    print("Next steps:")
    print("1. Run: streamlit run main.py")
    print("2. Go to Resume Analysis")
    print("3. Upload samples/sample_resume.txt")
    print("4. Upload samples/sample_jd.txt")
    print("5. Click 'Analyze Resume vs JD'")
