import os
import sys
import json
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

# Create a new SQLAlchemy instance for this script
db = SQLAlchemy()

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    technologies = db.Column(db.Text, nullable=False)
    live_demo_url = db.Column(db.String(500), nullable=True)
    repository_url = db.Column(db.String(500), nullable=True)
    impact = db.Column(db.Text, nullable=True)
    order_index = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class ContactInfo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=True)
    telegram_url = db.Column(db.String(500), nullable=True)
    linkedin_url = db.Column(db.String(500), nullable=True)
    instagram_url = db.Column(db.String(500), nullable=True)
    twitter_url = db.Column(db.String(500), nullable=True)
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class AboutMe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class Skills(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp())

def init_sample_data():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize the database with the app
    db.init_app(app)
    
    with app.app_context():
        # Create tables
        db.create_all()
        
        # Create admin user if not exists
        if not Admin.query.first():
            admin = Admin(
                username='admin',
                password_hash=generate_password_hash('admin123'),
                email='admin@portfolio.com'
            )
            db.session.add(admin)
        
        # Create About Me content if not exists
        if not AboutMe.query.first():
            about_me = AboutMe(
                content="As a Full Stack Developer with a strong focus on AI and Python Workflow Automation, I specialize in building comprehensive, intelligent solutions from front to back. My expertise spans developing robust backend APIs, dynamic frontend interfaces, and integrating cutting-edge AI/ML models to automate and optimize complex business processes. I am passionate about leveraging technology to solve real-world problems, drive efficiency, and create innovative products that deliver tangible business value. I thrive on transforming ideas into fully functional, scalable, and intelligent applications."
            )
            db.session.add(about_me)
        
        # Create Skills content if not exists
        if not Skills.query.first():
            skills_data = [
                {"name": "Python", "level": "Expert"},
                {"name": "React/Next.js", "level": "Advanced"},
                {"name": "FastAPI/Django", "level": "Advanced"},
                {"name": "Machine Learning", "level": "Advanced"},
                {"name": "NLP", "level": "Advanced"},
                {"name": "AI Automation", "level": "Expert"},
                {"name": "Google Ads Optimization", "level": "Intermediate"},
                {"name": "Cloud Platforms (AWS/GCP)", "level": "Advanced"},
                {"name": "Docker/Kubernetes", "level": "Intermediate"},
                {"name": "Apache Airflow", "level": "Advanced"},
                {"name": "PostgreSQL/MongoDB", "level": "Advanced"},
                {"name": "Git/CI/CD", "level": "Advanced"}
            ]
            skills = Skills(content=json.dumps(skills_data))
            db.session.add(skills)
        
        # Create sample projects if not exist
        if not Project.query.first():
            projects_data = [
                {
                    "name": "AI-Powered Content Generation Platform",
                    "description": "Developed a full-stack platform for automated content creation using advanced AI models (LLMs) and workflow automation. Enables scalable, personalized content generation for various applications.",
                    "technologies": json.dumps(["React", "FastAPI", "Python", "TensorFlow", "LLMs", "AWS Lambda", "PostgreSQL"]),
                    "impact": "Increased content generation speed by 90% and improved content personalization, leading to a 60% rise in user engagement.",
                    "order_index": 1
                },
                {
                    "name": "Intelligent Chatbot for Business Process Automation",
                    "description": "Engineered a sophisticated chatbot integrated with business systems to automate customer support and internal queries. Utilizes NLP for intent recognition and provides intelligent, automated responses.",
                    "technologies": json.dumps(["React", "Flask", "Python", "Rasa", "NLTK", "MongoDB", "Docker"]),
                    "impact": "Reduced customer support tickets by 60% and improved response times by 80%, enhancing overall operational efficiency.",
                    "order_index": 2
                },
                {
                    "name": "AI-Driven Process Optimization Solution",
                    "description": "Built a full-stack solution that leverages AI and predictive analytics to identify and resolve bottlenecks in operational workflows. Provides automated recommendations for resource allocation and process improvements.",
                    "technologies": json.dumps(["Angular", "Django", "Python", "scikit-learn", "Apache Airflow", "AWS", "Grafana"]),
                    "impact": "Achieved 45% efficiency gains and 25% cost reduction in key business processes through intelligent optimization and automation.",
                    "order_index": 3
                }
            ]
            
            for project_data in projects_data:
                project = Project(**project_data)
                db.session.add(project)
        
        # Create empty contact info if not exists
        if not ContactInfo.query.first():
            contact_info = ContactInfo()
            db.session.add(contact_info)
        
        db.session.commit()
        print("Sample data initialized successfully!")

if __name__ == '__main__':
    init_sample_data()

