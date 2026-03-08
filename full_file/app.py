import streamlit as st
import PyPDF2
from docx import Document
import re
import pandas as pd
import numpy as np
import nltk
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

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
        self.setup_patterns()
        self.setup_skills_database()

    def setup_patterns(self):
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.phone_pattern = r'(?:phone\s*no\.?|contact\s*no\.?|contact|phone)?\s*[:\-]?\s*(?:\+91[\s\-]?)?([6-9]\d{4}[\s\-]?\d{5})'
        self.experience_patterns = [
            r'(\d+(?:\.\d+)?)[+]?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)',
            r'(?:experience|exp)\s*:?\s*(\d+(?:\.\d+)?)[+]?\s*(?:years?|yrs?)',
            r'(\d+)[+]?\s*(?:years?|yrs?)\s*(?:experience|exp)',
        ]
        self.education_patterns = {
            'bachelor': r'(?:b\.?\s?(?:tech|e|sc|com|a|ba|ca)|bachelor|grad(?:uation)?|bba|bca|bpharma)',
            'master': r'(?:m\.?\s?(?:tech|e|sc|com|ba)|master|post\s*grad(?:uation)?|mba|mca|mpharma)',
            'phd': r'(?:ph\.?d|doctorate|doctoral)',
            'diploma': r'(?:diploma|polytechnic)',
            'certification': r'(?:certified?|certification)',
        }

    def setup_skills_database(self):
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
        self.all_skills = []
        for category, skills in self.skills_database.items():
            self.all_skills.extend(skills)

    def extract_text_from_pdf(self, file):
        try:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text
        except Exception as e:
            st.error(f"Error reading PDF: {str(e)}")
            return ""

    def extract_text_from_docx(self, file):
        try:
            doc = Document(file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            st.error(f"Error reading DOCX: {str(e)}")
            return ""

    def extract_contact_info(self, text):
        contact_info = {}
        emails = re.findall(self.email_pattern, text, re.IGNORECASE)
        contact_info['emails'] = list(set(emails))

        phones = re.findall(self.phone_pattern, text)
        cleaned_phones = []
        for phone in phones:
            cleaned = re.sub(r'[^\d+]', '', phone)
            if len(cleaned) >= 10:
                cleaned_phones.append(phone.strip())
        contact_info['phones'] = list(set(cleaned_phones))
        return contact_info

    def extract_experience(self, text):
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
        text_lower = text.lower()
        education = []
        for degree_type, pattern in self.education_patterns.items():
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            if matches:
                education.append(degree_type.replace('_', ' ').title())
        return {'levels': list(set(education))}

    def extract_skills(self, text):
        text_lower = text.lower()
        found_skills = []
        for skill in self.all_skills:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        skills_by_category = {}
        for category, skills in self.skills_database.items():
            category_skills = []
            for skill in skills:
                if skill.lower() in text_lower:
                    category_skills.append(skill)
            if category_skills:
                skills_by_category[category] = category_skills
        return {'all_skills': list(set(found_skills)), 'by_category': skills_by_category, 'skill_count': len(set(found_skills))}

    def calculate_resume_score(self, parsed_data):
        score = 0
        if parsed_data['contact']['emails']:
            score += 10
        if parsed_data['contact']['phones']:
            score += 10
        skill_count = parsed_data['skills']['skill_count']
        if skill_count >= 10:
            score += 30
        elif skill_count >= 5:
            score += 20
        elif skill_count >= 1:
            score += 10
        if parsed_data['experience']:
            if parsed_data['experience'] >= 3:
                score += 25
            elif parsed_data['experience'] >= 1:
                score += 15
            else:
                score += 10
        if parsed_data['education']['levels']:
            score += 15
        if parsed_data['word_count'] >= 200:
            score += 10
        return min(score, 100)

    def parse_resume(self, file):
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
        parsed_data['score'] = self.calculate_resume_score(parsed_data)
        return parsed_data


def create_visualizations(parsed_data):
    # Skills by category pie chart using matplotlib
    if parsed_data['skills']['by_category']:
        categories = list(parsed_data['skills']['by_category'].keys())
        counts = [len(skills) for skills in parsed_data['skills']['by_category'].values()]
        fig1, ax1 = plt.subplots()
        ax1.pie(counts, labels=categories, autopct='%1.1f%%', startangle=140, colors=sns.color_palette('pastel'))
        ax1.axis('equal')
        plt.title('Skills Distribution by Category')
        st.pyplot(fig1)
        plt.close(fig1)

    # Resume score gauge equivalent using matplotlib and seaborn
    fig2, ax2 = plt.subplots(figsize=(6, 2))
    score = parsed_data['score']
    ax2.barh([0], score, color='darkblue')
    ax2.set_xlim(0, 100)
    ax2.set_yticks([])
    ax2.set_title('Resume Score')
    ax2.axvspan(0, 50, color='lightgray', alpha=0.5)
    ax2.axvspan(50, 80, color='yellow', alpha=0.5)
    ax2.axvspan(80, 100, color='green', alpha=0.5)
    ax2.text(score + 2, 0, f"{score}/100", va='center', fontweight='bold', fontsize=12)
    st.pyplot(fig2)
    plt.close(fig2)


def main():
    st.set_page_config(
        page_title="AI Resume Parser",
        page_icon="📄",
        layout="wide"
    )
    st.title("AI-Powered Resume Parser for HR")
    st.markdown("### Extract candidate information automatically from resumes")
    st.markdown("---")
    parser = ResumeParser()
    st.sidebar.header("📁 Upload Resumes")
    uploaded_files = st.sidebar.file_uploader(
        "Choose resume files",
        type=['pdf', 'docx'],
        accept_multiple_files=True,
        help="Upload PDF or DOCX files"
    )
    if uploaded_files:
        results = []
        progress_bar = st.progress(0)
        for i, uploaded_file in enumerate(uploaded_files):
            with st.spinner(f'Parsing {uploaded_file.name}...'):
                parsed_data = parser.parse_resume(uploaded_file)
                if parsed_data:
                    results.append(parsed_data)
                progress_bar.progress((i + 1) / len(uploaded_files))
        if results:
            st.success(f" Successfully parsed {len(results)} resume(s)!")
            tab1, tab2, tab3 = st.tabs(["📊 Candidate Summary", "📋 Detailed Analysis", "📈 Analytics"])
            with tab1:
                st.header("Candidate Summary Dashboard")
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
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Summary as CSV",
                    data=csv,
                    file_name=f"candidate_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            with tab2:
                st.header("Detailed Candidate Analysis")
                selected_resume = st.selectbox(
                    "Select candidate for detailed analysis:",
                    options=range(len(results)),
                    format_func=lambda x: results[x]['filename']
                )
                result = results[selected_resume]
                st.subheader(f"📝 {result['filename']}")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Resume Score", f"{result['score']}/100")
                with col2:
                    exp_text = f"{result['experience']} years" if result['experience'] else "Not specified"
                    st.metric("Experience", exp_text)
                with col3:
                    st.metric("Skills Found", result['skills']['skill_count'])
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
                with st.expander("📄 Resume Text Preview"):
                    preview_text = result['raw_text'][:2000] + "..." if len(result['raw_text']) > 2000 else result['raw_text']
                    st.text_area("Extracted Text:", value=preview_text, height=300, disabled=True)
            with tab3:
                st.header("📈 Analytics & Insights")
                if len(results) > 1:
                    scores = [r['score'] for r in results]
                    names = [r['filename'] for r in results]

                    fig_scores, ax_scores = plt.subplots()
                    ax_scores.bar(names, scores, color=sns.color_palette('pastel'))
                    ax_scores.set_title("Resume Scores Comparison")
                    ax_scores.set_xlabel("Candidate")
                    ax_scores.set_ylabel("Score")
                    plt.xticks(rotation=45)
                    st.pyplot(fig_scores)
                    plt.close(fig_scores)

                    skill_counts = [r['skills']['skill_count'] for r in results]
                    fig_skills, ax_skills = plt.subplots()
                    ax_skills.hist(skill_counts, bins=10, color='skyblue', edgecolor='black')
                    ax_skills.set_title("Distribution of Skills Count")
                    ax_skills.set_xlabel("Number of Skills")
                    ax_skills.set_ylabel("Number of Candidates")
                    st.pyplot(fig_skills)
                    plt.close(fig_skills)

                    experiences = [r['experience'] for r in results if r['experience']]
                    if experiences:
                        fig_exp, ax_exp = plt.subplots()
                        ax_exp.hist(experiences, bins=10, color='lightgreen', edgecolor='black')
                        ax_exp.set_title("Experience Distribution")
                        ax_exp.set_xlabel("Years of Experience")
                        ax_exp.set_ylabel("Number of Candidates")
                        st.pyplot(fig_exp)
                        plt.close(fig_exp)

                st.subheader("Individual Candidate Analysis")
                selected_viz = st.selectbox(
                    "Select candidate for detailed visualization:",
                    options=range(len(results)),
                    format_func=lambda x: results[x]['filename'],
                    key="viz_select"
                )
                create_visualizations(results[selected_viz])
    else:
        st.info("👆 Upload resume files using the sidebar to start analyzing candidates!")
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
