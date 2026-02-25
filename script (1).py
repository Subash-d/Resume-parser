# Create the main resume parser application
resume_parser_code = """
import streamlit as st
import PyPDF2
from docx import Document
import re
import pandas as pd
import numpy as np
from collections import Counter
import nltk
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io
import base64

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class ResumeParser:
    def __init__(self):
        # Initialize NLP models and patterns
        self.setup_patterns()
        self.setup_skills_database()
        
    def setup_patterns(self):
        \"\"\"Setup regex patterns for extracting information\"\"\"
        
        # Email pattern
        self.email_pattern = r'\\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}\\b'
        
        # Phone pattern (Indian and international)
        self.phone_pattern = r'(?:\\+?\\d{1,3}[-. ]?)?\\(?\\d{3,4}\\)?[-. ]?\\d{3,4}[-. ]?\\d{3,4}'
        
        # Experience patterns
        self.experience_patterns = [
            r'(\\d+(?:\\.\\d+)?)[+]?\\s*(?:years?|yrs?)\\s*(?:of\\s+)?(?:experience|exp)',
            r'(?:experience|exp)\\s*:?\\s*(\\d+(?:\\.\\d+)?)[+]?\\s*(?:years?|yrs?)',
            r'(\\d+)[+]?\\s*(?:years?|yrs?)\\s*(?:experience|exp)',
        ]
        
        # Education patterns
        self.education_patterns = {
            'bachelor': r'(?:bachelor|b\\.?(?:tech|sc|com|a)|graduation)',
            'master': r'(?:master|m\\.?(?:tech|sc|com|a|ba)|post\\s*graduation)',
            'phd': r'(?:ph\\.?d|doctorate|doctoral)',
            'diploma': r'(?:diploma|polytechnic)',
            'certification': r'(?:certified?|certification)',
        }
        
        # Date patterns
        self.date_pattern = r'\\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\\s+\\d{4}\\b'
        
    def setup_skills_database(self):
        \"\"\"Setup comprehensive skills database\"\"\"
        
        self.skills_database = {
            'programming': [
                'python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust',
                'swift', 'kotlin', 'scala', 'r', 'matlab', 'sql', 'html', 'css', 'typescript'
            ],
            'data_science': [
                'machine learning', 'deep learning', 'data science', 'data analysis',
                'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'keras',
                'matplotlib', 'seaborn', 'plotly', 'tableau', 'power bi', 'excel',
                'statistics', 'data mining', 'data visualization', 'nlp', 'computer vision'
            ],
            'web_development': [
                'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask',
                'spring', 'laravel', 'bootstrap', 'jquery', 'mongodb', 'postgresql',
                'mysql', 'redis', 'elasticsearch'
            ],
            'devops': [
                'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'jenkins', 'git',
                'terraform', 'ansible', 'linux', 'bash', 'ci/cd', 'microservices'
            ],
            'mobile': [
                'android', 'ios', 'react native', 'flutter', 'xamarin', 'ionic'
            ],
            'databases': [
                'mysql', 'postgresql', 'mongodb', 'oracle', 'sqlite', 'cassandra',
                'neo4j', 'redis', 'elasticsearch', 'dynamodb'
            ]
        }
        
        # Flatten skills for easy searching
        self.all_skills = []
        for category, skills in self.skills_database.items():
            self.all_skills.extend(skills)
    
    def extract_text_from_pdf(self, file):
        \"\"\"Extract text from PDF file\"\"\"
        try:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            return text
        except Exception as e:
            st.error(f"Error reading PDF: {str(e)}")
            return ""
    
    def extract_text_from_docx(self, file):
        \"\"\"Extract text from DOCX file\"\"\"
        try:
            doc = Document(file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\\n"
            return text
        except Exception as e:
            st.error(f"Error reading DOCX: {str(e)}")
            return ""
    
    def extract_contact_info(self, text):
        \"\"\"Extract contact information\"\"\"
        contact_info = {}
        
        # Extract email
        emails = re.findall(self.email_pattern, text, re.IGNORECASE)
        contact_info['emails'] = list(set(emails))
        
        # Extract phone numbers
        phones = re.findall(self.phone_pattern, text)
        # Clean phone numbers
        cleaned_phones = []
        for phone in phones:
            cleaned = re.sub(r'[^\\d+]', '', phone)
            if len(cleaned) >= 10:  # Valid phone number length
                cleaned_phones.append(phone.strip())
        contact_info['phones'] = list(set(cleaned_phones))
        
        return contact_info
    
    def extract_experience(self, text):
        \"\"\"Extract years of experience\"\"\"
        text_lower = text.lower()
        
        for pattern in self.experience_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            if matches:
                try:
                    return float(matches[0])
                except (ValueError, IndexError):
                    continue
        
        return None
    
    def extract_education(self, text):
        \"\"\"Extract education information\"\"\"
        text_lower = text.lower()
        education = []
        
        for degree_type, pattern in self.education_patterns.items():
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            if matches:
                education.append(degree_type.replace('_', ' ').title())
        
        # Extract specific degrees and institutions
        degree_patterns = [
            r'(?:bachelor|master|b\\.tech|m\\.tech|bca|mca|mba|phd)\\s*(?:in|of)?\\s*([\\w\\s]+?)(?:from|at|\\n|\\.|,)',
            r'([\\w\\s]+?)\\s*(?:university|college|institute)\\b'
        ]
        
        institutions = []
        for pattern in degree_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            institutions.extend([match.strip() for match in matches if len(match.strip()) > 3])
        
        return {
            'levels': list(set(education)),
            'institutions': list(set(institutions[:5]))  # Limit to top 5
        }
    
    def extract_skills(self, text):
        \"\"\"Extract skills using NLP and pattern matching\"\"\"
        text_lower = text.lower()
        found_skills = []
        
        # Direct skill matching
        for skill in self.all_skills:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        
        # Category-wise skill analysis
        skills_by_category = {}
        for category, skills in self.skills_database.items():
            category_skills = []
            for skill in skills:
                if skill.lower() in text_lower:
                    category_skills.append(skill)
            if category_skills:
                skills_by_category[category] = category_skills
        
        return {
            'all_skills': list(set(found_skills)),
            'by_category': skills_by_category,
            'skill_count': len(set(found_skills))
        }
    
    def extract_projects(self, text):
        \"\"\"Extract project information\"\"\"
        # Look for project sections
        project_indicators = ['project', 'portfolio', 'work', 'developed', 'built', 'created']
        lines = text.split('\\n')
        projects = []
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            if any(indicator in line_lower for indicator in project_indicators):
                if len(line.strip()) > 10 and not line.strip().startswith(('•', '-', '*')):
                    projects.append(line.strip())
        
        return projects[:10]  # Limit to top 10
    
    def calculate_resume_score(self, parsed_data):
        \"\"\"Calculate a resume score based on completeness and quality\"\"\"
        score = 0
        max_score = 100
        
        # Contact information (20 points)
        if parsed_data['contact']['emails']:
            score += 10
        if parsed_data['contact']['phones']:
            score += 10
        
        # Skills (30 points)
        skill_count = parsed_data['skills']['skill_count']
        if skill_count >= 10:
            score += 30
        elif skill_count >= 5:
            score += 20
        elif skill_count >= 1:
            score += 10
        
        # Experience (25 points)
        if parsed_data['experience']:
            if parsed_data['experience'] >= 3:
                score += 25
            elif parsed_data['experience'] >= 1:
                score += 15
            else:
                score += 10
        
        # Education (15 points)
        if parsed_data['education']['levels']:
            score += 15
        
        # Projects (10 points)
        if parsed_data['projects']:
            score += 10
        
        return min(score, max_score)
    
    def parse_resume(self, file):
        \"\"\"Main function to parse resume\"\"\"
        
        # Extract text based on file type
        if file.type == "application/pdf":
            text = self.extract_text_from_pdf(file)
        elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            text = self.extract_text_from_docx(file)
        else:
            st.error("Unsupported file format. Please upload PDF or DOCX files.")
            return None
        
        if not text:
            st.error("Could not extract text from the file.")
            return None
        
        # Parse information
        parsed_data = {
            'filename': file.name,
            'raw_text': text,
            'contact': self.extract_contact_info(text),
            'experience': self.extract_experience(text),
            'education': self.extract_education(text),
            'skills': self.extract_skills(text),
            'projects': self.extract_projects(text),
            'text_length': len(text),
            'word_count': len(text.split())
        }
        
        # Calculate resume score
        parsed_data['score'] = self.calculate_resume_score(parsed_data)
        
        return parsed_data

def create_visualizations(parsed_data):
    \"\"\"Create visualizations for parsed data\"\"\"
    
    # Skills by category pie chart
    if parsed_data['skills']['by_category']:
        categories = list(parsed_data['skills']['by_category'].keys())
        counts = [len(skills) for skills in parsed_data['skills']['by_category'].values()]
        
        fig_pie = px.pie(
            values=counts, 
            names=categories,
            title="Skills Distribution by Category"
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    # Resume score gauge
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = parsed_data['score'],
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Resume Score"},
        delta = {'reference': 80},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 80], 'color': "gray"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    st.plotly_chart(fig_gauge, use_container_width=True)

def main():
    st.set_page_config(
        page_title="AI Resume Parser",
        page_icon="📄",
        layout="wide"
    )
    
    st.title("🤖 AI-Powered Resume Parser")
    st.markdown("---")
    
    # Initialize parser
    parser = ResumeParser()
    
    # Sidebar for file upload
    st.sidebar.header("📁 Upload Resume")
    uploaded_files = st.sidebar.file_uploader(
        "Choose resume files",
        type=['pdf', 'docx'],
        accept_multiple_files=True,
        help="Upload PDF or DOCX files"
    )
    
    if uploaded_files:
        # Process multiple files
        results = []
        
        for uploaded_file in uploaded_files:
            with st.spinner(f'Parsing {uploaded_file.name}...'):
                parsed_data = parser.parse_resume(uploaded_file)
                if parsed_data:
                    results.append(parsed_data)
        
        if results:
            # Display results
            st.success(f"Successfully parsed {len(results)} resume(s)!")
            
            # Tabs for different views
            tab1, tab2, tab3 = st.tabs(["📊 Summary", "📋 Detailed Analysis", "📈 Visualizations"])
            
            with tab1:
                st.header("Resume Summary")
                
                # Create summary DataFrame
                summary_data = []
                for result in results:
                    summary_data.append({
                        'File Name': result['filename'],
                        'Score': result['score'],
                        'Experience (Years)': result['experience'] or 'Not specified',
                        'Skills Count': result['skills']['skill_count'],
                        'Email': ', '.join(result['contact']['emails'][:2]),
                        'Phone': ', '.join(result['contact']['phones'][:1]),
                        'Education Levels': ', '.join(result['education']['levels'])
                    })
                
                df = pd.DataFrame(summary_data)
                st.dataframe(df, use_container_width=True)
                
                # Download results as CSV
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Summary as CSV",
                    data=csv,
                    file_name=f"resume_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            with tab2:
                st.header("Detailed Analysis")
                
                # Select resume for detailed view
                selected_resume = st.selectbox(
                    "Select resume for detailed analysis:",
                    options=range(len(results)),
                    format_func=lambda x: results[x]['filename']
                )
                
                result = results[selected_resume]
                
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    st.subheader("📞 Contact Information")
                    st.write(f"**Emails:** {', '.join(result['contact']['emails'])}")
                    st.write(f"**Phones:** {', '.join(result['contact']['phones'])}")
                    
                    st.subheader("🎓 Education")
                    st.write(f"**Levels:** {', '.join(result['education']['levels'])}")
                    if result['education']['institutions']:
                        st.write(f"**Institutions:** {', '.join(result['education']['institutions'][:3])}")
                    
                    st.subheader("💼 Experience")
                    exp_text = f"{result['experience']} years" if result['experience'] else "Not specified"
                    st.write(f"**Years of Experience:** {exp_text}")
                
                with col2:
                    st.subheader("🛠️ Skills Analysis")
                    st.write(f"**Total Skills Found:** {result['skills']['skill_count']}")
                    
                    for category, skills in result['skills']['by_category'].items():
                        with st.expander(f"{category.replace('_', ' ').title()} ({len(skills)})"):
                            st.write(", ".join(skills))
                    
                    st.subheader("🚀 Projects")
                    if result['projects']:
                        for i, project in enumerate(result['projects'][:5], 1):
                            st.write(f"**{i}.** {project}")
                    else:
                        st.write("No projects detected")
                
                # Raw text preview
                with st.expander("📄 Raw Text Preview"):
                    st.text_area(
                        "Extracted Text:",
                        value=result['raw_text'][:1000] + "..." if len(result['raw_text']) > 1000 else result['raw_text'],
                        height=200
                    )
            
            with tab3:
                st.header("Data Visualizations")
                
                if len(results) > 1:
                    # Comparative analysis for multiple resumes
                    st.subheader("Comparative Analysis")
                    
                    # Score comparison
                    names = [r['filename'] for r in results]
                    scores = [r['score'] for r in results]
                    
                    fig_scores = px.bar(
                        x=names, y=scores,
                        title="Resume Scores Comparison",
                        labels={'x': 'Resume', 'y': 'Score'}
                    )
                    st.plotly_chart(fig_scores, use_container_width=True)
                    
                    # Skills count comparison
                    skill_counts = [r['skills']['skill_count'] for r in results]
                    fig_skills = px.bar(
                        x=names, y=skill_counts,
                        title="Skills Count Comparison",
                        labels={'x': 'Resume', 'y': 'Number of Skills'}
                    )
                    st.plotly_chart(fig_skills, use_container_width=True)
                
                # Individual resume visualization
                st.subheader("Individual Resume Analysis")
                selected_viz = st.selectbox(
                    "Select resume for visualization:",
                    options=range(len(results)),
                    format_func=lambda x: results[x]['filename'],
                    key="viz_select"
                )
                
                create_visualizations(results[selected_viz])
    
    else:
        # Welcome message
        st.info("👆 Please upload resume files using the sidebar to get started!")
        
        # Features section
        st.markdown("## 🌟 Features")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **📄 Multi-format Support**
            - PDF files
            - DOCX files
            - Batch processing
            """)
        
        with col2:
            st.markdown("""
            **🔍 Smart Extraction**
            - Contact information
            - Skills & technologies
            - Work experience
            - Education details
            """)
        
        with col3:
            st.markdown("""
            **📊 Advanced Analytics**
            - Resume scoring
            - Skills categorization
            - Comparative analysis
            - Data visualization
            """)

if __name__ == "__main__":
    main()
"""

# Save the main application
with open('app.py', 'w', encoding='utf-8') as f:
    f.write(resume_parser_code)

print("Resume parser application created successfully!")
print("\nFiles created:")
print("1. app.py - Main Streamlit application")
print("2. requirements.txt - Required Python packages")