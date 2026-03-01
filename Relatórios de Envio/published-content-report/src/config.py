# filepath: published-content-report/published-content-report/src/config.py

ENABLE_PUBLISHED_CONTENT_REPORT = True

# Database Configuration
DB_PATH = 'path/to/your/database.db'

# API Keys
YOUTUBE_API_KEY = 'your_youtube_api_key'
X_API_KEY = 'your_x_api_key'

# Report Settings
REPORT_LANGUAGES = ['EN-US', 'PT-BR', 'ES-ES']  # Languages for which reports will be generated
REPORT_OUTPUT_FORMAT = 'pdf'  # Options: 'pdf', 'csv', 'json'

# Content Types to Include in Reports
CONTENT_TYPES = {
    'psalms': {
        'enabled': True,
        'description': 'Published Psalms',
    },
    'verses': {
        'enabled': True,
        'description': 'Published Verses',
    },
    'quizzes': {
        'enabled': True,
        'description': 'Published Quizzes',
    },
}

# Graph Settings
GRAPH_SETTINGS = {
    'show_graphs': True,
    'graph_types': ['bar', 'pie'],  # Options: 'bar', 'pie', 'line'
}