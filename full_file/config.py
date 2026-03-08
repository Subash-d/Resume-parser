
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
    'linkedin': r'linkedin\.com/in/([\w-]+)',
    'github': r'github\.com/([\w-]+)',
    'portfolio': r'(?:portfolio|website)\s*:?\s*(https?://[\w.-]+)',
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
