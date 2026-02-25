# First, let's create the requirements.txt file
requirements_content = """
streamlit==1.28.1
PyPDF2==3.0.1
python-docx==0.8.11
spacy==3.6.1
nltk==3.8.1
pandas==2.0.3
numpy==1.24.3
regex==2023.8.8
scikit-learn==1.3.0
plotly==5.15.0
pillow==10.0.0
"""

with open('requirements.txt', 'w') as f:
    f.write(requirements_content)

print("Requirements file created successfully!")