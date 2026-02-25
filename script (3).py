# Create additional utility files for the resume parser

# Create a setup script for easy installation
setup_instructions = """
# AI Resume Parser Setup Instructions

## 🚀 Quick Setup

### 1. Install Required Packages
```bash
pip install -r requirements.txt
```

### 2. Download NLTK Data (if needed)
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

### 3. Run the Application
```bash
streamlit run app.py
```

### 4. Access the Application
Open your browser and go to: http://localhost:8501

## 📋 Features

- **Multi-format Support**: PDF and DOCX files
- **Batch Processing**: Upload multiple resumes at once
- **Smart Extraction**: Contact info, skills, experience, education
- **Advanced Analytics**: Resume scoring, comparisons, visualizations
- **Export Functionality**: Download results as CSV

## 🛠️ Technical Details

### NLP & Machine Learning Features:
- Regex pattern matching for structured data extraction
- Skills categorization using predefined databases
- Text preprocessing and analysis
- Resume quality scoring algorithm
- Statistical analysis and visualizations

### Supported File Formats:
- PDF (using PyPDF2)
- DOCX (using python-docx)

### Skills Categories Detected:
- Programming Languages
- Data Science & ML
- Web Development
- DevOps & Cloud
- Mobile Development
- Databases

## 🔧 Customization

You can easily customize the skills database by modifying the `setup_skills_database()` method in the `ResumeParser` class.

## 📊 Output

The application provides:
1. **Summary Dashboard**: Overview of all candidates
2. **Detailed Analysis**: Individual candidate deep-dive
3. **Analytics**: Comparative charts and insights
4. **CSV Export**: Downloadable candidate data

## 💡 Tips for Best Results

- Ensure resumes are in good quality PDF or DOCX format
- Text-based PDFs work better than image-based ones
- Include relevant keywords in resumes for better skill detection
"""

with open('README.md', 'w', encoding='utf-8') as f:
    f.write(setup_instructions)

print("📖 README.md created with setup instructions")

# Create a demo script to test the parser
demo_script = '''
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
    print("\\n📧 Testing contact extraction...")
    contacts = parser.extract_contact_info(sample_text)
    print(f"Emails found: {contacts['emails']}")
    print(f"Phones found: {contacts['phones']}")
    
    print("\\n💼 Testing experience extraction...")
    experience = parser.extract_experience(sample_text)
    print(f"Experience: {experience} years")
    
    print("\\n🎓 Testing education extraction...")
    education = parser.extract_education(sample_text)
    print(f"Education levels: {education['levels']}")
    
    print("\\n🛠️ Testing skills extraction...")
    skills = parser.extract_skills(sample_text)
    print(f"Total skills found: {skills['skill_count']}")
    print("Skills by category:")
    for category, skill_list in skills['by_category'].items():
        print(f"  {category}: {', '.join(skill_list)}")
    
    print("\\n✅ All tests completed successfully!")

if __name__ == "__main__":
    test_parser()
'''

with open('demo.py', 'w', encoding='utf-8') as f:
    f.write(demo_script)

print("🧪 demo.py created for testing the parser")

# Create a configuration file for easy customization
config_content = '''
"""
Configuration file for Resume Parser
Customize skills database and patterns here
"""

# Additional skills that can be added to the database
ADDITIONAL_SKILLS = {
    'blockchain': ['blockchain', 'bitcoin', 'ethereum', 'solidity', 'smart contracts'],
    'ai_ml_advanced': ['transformers', 'bert', 'gpt', 'neural networks', 'reinforcement learning'],
    'big_data': ['hadoop', 'spark', 'kafka', 'hive', 'pig', 'storm'],
    'testing': ['selenium', 'junit', 'pytest', 'cypress', 'automation testing'],
    'design': ['figma', 'photoshop', 'sketch', 'ui/ux', 'user experience'],
}

# Custom regex patterns for specific requirements
CUSTOM_PATTERNS = {
    'linkedin': r'linkedin\\.com/in/([\\w-]+)',
    'github': r'github\\.com/([\\w-]+)',
    'portfolio': r'(?:portfolio|website)\\s*:?\\s*(https?://[\\w.-]+)',
}

# Scoring weights (should sum to 100)
SCORING_WEIGHTS = {
    'contact_info': 20,
    'skills': 30,
    'experience': 25,
    'education': 15,
    'resume_quality': 10,
}

# File size limits (in MB)
MAX_FILE_SIZE = 10

# Supported file extensions
SUPPORTED_EXTENSIONS = ['pdf', 'docx']

# Default skill categories to display
DEFAULT_SKILL_CATEGORIES = [
    'programming', 'data_science', 'web_development', 
    'devops', 'mobile', 'databases'
]
'''

with open('config.py', 'w', encoding='utf-8') as f:
    f.write(config_content)

print("⚙️ config.py created for customization")

print("\n🎉 Complete Resume Parser Project Created!")
print("\n📂 Project Structure:")
print("├── app.py              # Main Streamlit application")
print("├── requirements.txt    # Python dependencies")
print("├── README.md          # Setup instructions")
print("├── demo.py            # Testing script")
print("└── config.py          # Configuration file")

print("\n🚀 To run the application:")
print("1. Install dependencies: pip install -r requirements.txt")
print("2. Run the app: streamlit run app.py")
print("3. Open browser: http://localhost:8501")