"""
LearnPath AI - Configuration Settings
Prepared for Flask Backend & SQLite Database Integration
"""

import os

# Base directory of the project
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Security key for session signing and CSRF protection
SECRET_KEY = os.environ.get('SECRET_KEY', 'learnpath-ai-academic-capstone-secret-2026')

# Future SQLite database path
DATABASE_PATH = os.path.join(BASE_DIR, 'learnpath.db')
SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Application environment configuration
DEBUG = True
ENV = 'development'
# Admin Account
ADMIN_USERNAME = "kirti"
ADMIN_PASSWORD = "kirtibajaj2007!"