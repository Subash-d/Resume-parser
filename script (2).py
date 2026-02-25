# Let me fix the indentation issue and recreate the app
resume_parser_code = '''
import streamlit as st
import PyPDF2
from docx import Document
import re
import pandas as pd
import numpy as np
from collections import Counter
import nltk
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io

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
        """Setup regex patterns for extracting information"""
        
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
        
    def setup_skills_database(self):
        """Setup comprehensive skills database"""
        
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
        """Extract text from PDF file"""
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
        """Extract text from DOCX file"""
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
        """Extract contact information"""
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
        """Extract years of experience"""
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
        """Extract education information"""
        text_lower = text.lower()
        education = []
        
        for degree_type, pattern in self.education_patterns.items():
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            if matches:
                education.append(degree_type.replace('_', ' ').title())
        
        return {'levels': list(set(education))}
    
    def extract_skills(self, text):
        """Extract skills using pattern matching"""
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
    
    def calculate_resume_score(self, parsed_data):
        """Calculate a resume score based on completeness and quality"""
        score = 0
        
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
        
        # Resume length (10 points)
        if parsed_data['word_count'] >= 200:
            score += 10
        
        return min(score, 100)
    
    def parse_resume(self, file):
        """Main function to parse resume"""
        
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
            'text_length': len(text),
            'word_count': len(text.split())
        }
        
        # Calculate resume score
        parsed_data['score'] = self.calculate_resume_score(parsed_data)
        
        return parsed_data

def create_visualizations(parsed_data):
    """Create visualizations for parsed data"""
    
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
        mode = "gauge+number",
        value = parsed_data['score'],
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Resume Score"},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 80], 'color': "yellow"},
                {'range': [80, 100], 'color': "green"}
            ]
        }
    ))
    
    st.plotly_chart(fig_gauge, use_container_width=True)

def main():
    st.set_page_config(
        page_title="AI Resume Parser",
        page_icon="📄",
        layout="wide"
    )
    
    st.title("🤖 AI-Powered Resume Parser for HR")
    st.markdown("### Extract candidate information automatically from resumes")
    st.markdown("---")
    
    # Initialize parser
    parser = ResumeParser()
    
    # Sidebar for file upload
    st.sidebar.header("📁 Upload Resumes")
    uploaded_files = st.sidebar.file_uploader(
        "Choose resume files",
        type=['pdf', 'docx'],
        accept_multiple_files=True,
        help="Upload PDF or DOCX files"
    )
    
    if uploaded_files:
        # Process multiple files
        results = []
        
        progress_bar = st.progress(0)
        for i, uploaded_file in enumerate(uploaded_files):
            with st.spinner(f'Parsing {uploaded_file.name}...'):
                parsed_data = parser.parse_resume(uploaded_file)
                if parsed_data:
                    results.append(parsed_data)
                progress_bar.progress((i + 1) / len(uploaded_files))
        
        if results:
            st.success(f"✅ Successfully parsed {len(results)} resume(s)!")
            
            # Tabs for different views
            tab1, tab2, tab3 = st.tabs(["📊 Candidate Summary", "📋 Detailed Analysis", "📈 Analytics"])
            
            with tab1:
                st.header("Candidate Summary Dashboard")
                
                # Create summary DataFrame
                summary_data = []
                for result in results:
                    summary_data.append({
                        'Candidate': result['filename'].replace('.pdf', '').replace('.docx', ''),
                        'Score': f"{result['score']}/100",
                        'Experience': f"{result['experience']} years" if result['experience'] else 'Not specified',
                        'Skills Count': result['skills']['skill_count'],
                        'Email': result['contact']['emails'][0] if result['contact']['emails'] else 'Not found',
                        'Phone': result['contact']['phones'][0] if result['contact']['phones'] else 'Not found',
                        'Education': ', '.join(result['education']['levels']) if result['education']['levels'] else 'Not specified'
                    })
                
                df = pd.DataFrame(summary_data)
                
                # Display metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Candidates", len(results))
                with col2:
                    avg_score = sum([r['score'] for r in results]) / len(results)
                    st.metric("Average Score", f"{avg_score:.1f}")
                with col3:
                    skilled_candidates = sum([1 for r in results if r['skills']['skill_count'] >= 5])
                    st.metric("Skilled Candidates", skilled_candidates)
                with col4:
                    experienced = sum([1 for r in results if r['experience'] and r['experience'] >= 2])
                    st.metric("Experienced (2+ years)", experienced)
                
                st.dataframe(df, use_container_width=True)
                
                # Download results
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Summary as CSV",
                    data=csv,
                    file_name=f"candidate_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            with tab2:
                st.header("Detailed Candidate Analysis")
                
                # Select resume for detailed view
                selected_resume = st.selectbox(
                    "Select candidate for detailed analysis:",
                    options=range(len(results)),
                    format_func=lambda x: results[x]['filename']
                )
                
                result = results[selected_resume]
                
                # Candidate overview
                st.subheader(f"📝 {result['filename']}")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Resume Score", f"{result['score']}/100")
                with col2:
                    exp_text = f"{result['experience']} years" if result['experience'] else "Not specified"
                    st.metric("Experience", exp_text)
                with col3:
                    st.metric("Skills Found", result['skills']['skill_count'])
                
                # Detailed information
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    st.subheader("📞 Contact Information")
                    if result['contact']['emails']:
                        st.write("📧 **Emails:**")
                        for email in result['contact']['emails']:
                            st.write(f"  • {email}")
                    
                    if result['contact']['phones']:
                        st.write("📱 **Phone Numbers:**")
                        for phone in result['contact']['phones']:
                            st.write(f"  • {phone}")
                    
                    st.subheader("🎓 Education")
                    if result['education']['levels']:
                        for level in result['education']['levels']:
                            st.write(f"  • {level}")
                    else:
                        st.write("No education information found")
                
                with col2:
                    st.subheader("🛠️ Skills by Category")
                    if result['skills']['by_category']:
                        for category, skills in result['skills']['by_category'].items():
                            with st.expander(f"{category.replace('_', ' ').title()} ({len(skills)} skills)"):
                                skills_text = ", ".join(skills)
                                st.write(skills_text)
                    else:
                        st.write("No categorized skills found")
                
                # Raw text preview
                with st.expander("📄 Resume Text Preview"):
                    preview_text = result['raw_text'][:2000] + "..." if len(result['raw_text']) > 2000 else result['raw_text']
                    st.text_area("Extracted Text:", value=preview_text, height=300, disabled=True)
            
            with tab3:
                st.header("📈 Analytics & Insights")
                
                if len(results) > 1:
                    # Score distribution
                    scores = [r['score'] for r in results]
                    names = [r['filename'] for r in results]
                    
                    fig_scores = px.bar(
                        x=names, y=scores,
                        title="Resume Scores Comparison",
                        labels={'x': 'Candidate', 'y': 'Score'},
                        color=scores,
                        color_continuous_scale='RdYlGn'
                    )
                    fig_scores.update_xaxis(tickangle=45)
                    st.plotly_chart(fig_scores, use_container_width=True)
                    
                    # Skills analysis
                    skill_counts = [r['skills']['skill_count'] for r in results]
                    fig_skills = px.histogram(
                        x=skill_counts,
                        title="Distribution of Skills Count",
                        labels={'x': 'Number of Skills', 'y': 'Number of Candidates'},
                        nbins=10
                    )
                    st.plotly_chart(fig_skills, use_container_width=True)
                    
                    # Experience distribution
                    experiences = [r['experience'] for r in results if r['experience']]
                    if experiences:
                        fig_exp = px.histogram(
                            x=experiences,
                            title="Experience Distribution",
                            labels={'x': 'Years of Experience', 'y': 'Number of Candidates'},
                            nbins=10
                        )
                        st.plotly_chart(fig_exp, use_container_width=True)
                
                # Individual candidate visualization
                st.subheader("Individual Candidate Analysis")
                selected_viz = st.selectbox(
                    "Select candidate for detailed visualization:",
                    options=range(len(results)),
                    format_func=lambda x: results[x]['filename'],
                    key="viz_select"
                )
                
                create_visualizations(results[selected_viz])
    
    else:
        # Welcome section
        st.info("👆 Upload resume files using the sidebar to start analyzing candidates!")
        
        # Features showcase
        st.markdown("## 🌟 Key Features")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            #### 📄 Multi-Format Support
            - PDF documents
            - Word documents (DOCX)
            - Batch processing
            - Drag & drop interface
            """)
        
        with col2:
            st.markdown("""
            #### 🔍 Smart Information Extraction
            - Contact details (email, phone)
            - Technical skills by category
            - Years of experience
            - Education background
            """)
        
        with col3:
            st.markdown("""
            #### 📊 Advanced Analytics
            - Automated resume scoring
            - Candidate comparison
            - Skills distribution analysis
            - Export to CSV
            """)
        
        st.markdown("## 🚀 How It Works")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
            #### Step 1: Upload
            📁 Drop your resume files
            """)
        
        with col2:
            st.markdown("""
            #### Step 2: Process  
            🤖 AI extracts information
            """)
        
        with col3:
            st.markdown("""
            #### Step 3: Analyze
            📊 View detailed insights
            """)
        
        with col4:
            st.markdown("""
            #### Step 4: Export
            💾 Download results
            """)

if __name__ == "__main__":
    main()
'''

# Save the application file
with open('app.py', 'w', encoding='utf-8') as f:
    f.write(resume_parser_code)

print("✅ Resume Parser Application Created Successfully!")
print("\n📁 Files created:")
print("1. app.py - Main Streamlit application")
print("2. requirements.txt - Required Python packages")