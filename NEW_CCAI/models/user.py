from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from . import db

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    bio = db.Column(db.Text)
    skills = db.Column(db.Text)
    resume_path = db.Column(db.String(200))
    profile_picture = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    assessments = db.relationship('Assessment', backref='user', lazy=True)
    applications = db.relationship('Application', backref='user', lazy=True)
    connections = db.relationship('Connection', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @property
    def full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.first_name:
            return self.first_name
        elif self.last_name:
            return self.last_name
        else:
            return self.username
    
    def get_profile_completion_percentage(self):
        """Calculate profile completion percentage based on filled fields"""
        total_fields = 7  # username, email, first_name, last_name, bio, skills, profile_picture
        filled_fields = 2  # username and email are required
        
        if self.first_name:
            filled_fields += 1
        if self.last_name:
            filled_fields += 1
        if self.bio:
            filled_fields += 1
        if self.skills:
            filled_fields += 1
        if self.profile_picture:
            filled_fields += 1
            
        return int((filled_fields / total_fields) * 100)
