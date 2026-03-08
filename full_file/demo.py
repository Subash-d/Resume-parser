
"""
Demo script to test the Resume Parser functionality
"""

import streamlit as st
from app import ResumeParser
import tempfile
import os

def create_sample_resume_text():
    """Create a sample resume text for testing"""
    return """
    John Doe
    Software Engineer
    Email: john.doe@email.com
    Phone: +1-234-567-8900

    EXPERIENCE:
    Senior Software Engineer at Tech Corp (2020-2023) - 3 years
    - Developed web applications using Python, Django, React
    - Implemented machine learning models using TensorFlow
    - Worked with AWS, Docker, Kubernetes

    EDUCATION:
    Master of Science in Computer Science
    Bachelor of Technology in Information Technology

    SKILLS:
    Programming: Python, JavaScript, Java, SQL
    Web Development: React, Django, Flask, Node.js
    Data Science: Machine Learning, Deep Learning, Pandas, NumPy
    Cloud: AWS, Docker, Kubernetes, Jenkins
    Databases: MySQL, PostgreSQL, MongoDB

    PROJECTS:
    - E-commerce Platform: Built using React and Django
    - ML Recommendation System: Implemented using TensorFlow
    - API Gateway: Developed microservices architecture
    """

def test_parser():
    """Test the resume parser with sample data"""
    print("🧪 Testing Resume Parser...")

    parser = ResumeParser()
    sample_text = create_sample_resume_text()

    # Test individual methods
    print("\n📧 Testing contact extraction...")
    contacts = parser.extract_contact_info(sample_text)
    print(f"Emails found: {contacts['emails']}")
    print(f"Phones found: {contacts['phones']}")

    print("\n💼 Testing experience extraction...")
    experience = parser.extract_experience(sample_text)
    print(f"Experience: {experience} years")

    print("\n🎓 Testing education extraction...")
    education = parser.extract_education(sample_text)
    print(f"Education levels: {education['levels']}")

    print("\n🛠️ Testing skills extraction...")
    skills = parser.extract_skills(sample_text)
    print(f"Total skills found: {skills['skill_count']}")
    print("Skills by category:")
    for category, skill_list in skills['by_category'].items():
        print(f"  {category}: {', '.join(skill_list)}")

    print("\n✅ All tests completed successfully!")

if __name__ == "__main__":
    test_parser()
