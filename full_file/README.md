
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
