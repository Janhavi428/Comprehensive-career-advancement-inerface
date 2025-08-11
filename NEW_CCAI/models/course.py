from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Course(db.Model):
    """
    Model for educational courses and learning resources.
    """
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))
    duration = db.Column(db.String(50))
    level = db.Column(db.String(50))
    url = db.Column(db.String(200))
    image_url = db.Column(db.String(200))
    provider = db.Column(db.String(100))
    rating = db.Column(db.Float, default=0.0)
    reviews_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships (if implemented)
    # enrollments = db.relationship('Enrollment', backref='course', lazy=True)

    def __init__(self, title, description=None, category=None, duration=None, 
                 level=None, url=None, image_url=None, provider=None):
        self.title = title
        self.description = description
        self.category = category
        self.duration = duration
        self.level = level
        self.url = url
        self.image_url = image_url
        self.provider = provider
    
    def __repr__(self):
        return f'<Course {self.id}: {self.title}>'
    
    def to_dict(self):
        """Convert course data to dictionary for easy serialization"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'duration': self.duration,
            'level': self.level,
            'url': self.url,
            'image_url': self.image_url,
            'provider': self.provider,
            'rating': self.rating,
            'reviews_count': self.reviews_count,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }
    
    @classmethod
    def get_courses_by_category(cls, category):
        """Get all courses in a specific category"""
        return cls.query.filter_by(category=category).all()
    
    @classmethod
    def get_courses_by_level(cls, level):
        """Get all courses of a specific level"""
        return cls.query.filter_by(level=level).all()
    
    @classmethod
    def search_courses(cls, search_term):
        """Search courses by title or description"""
        return cls.query.filter(
            (cls.title.ilike(f'%{search_term}%')) | 
            (cls.description.ilike(f'%{search_term}%'))
        ).all()
    
    @classmethod
    def get_recommended_courses(cls, user_skills, user_interests):
        """
        Get personalized course recommendations based on user skills and interests
        
        Parameters:
        user_skills (list): List of user skills
        user_interests (list): List of user interests
        
        Returns:
        list: List of recommended courses
        """
        # This is a placeholder for a recommendation algorithm
        # In a real application, this would contain more sophisticated logic
        
        # For example, find courses that match user interests
        recommended_courses = []
        
        for interest in user_interests:
            courses = cls.query.filter(
                (cls.title.ilike(f'%{interest}%')) | 
                (cls.description.ilike(f'%{interest}%')) |
                (cls.category.ilike(f'%{interest}%'))
            ).limit(3).all()
            
            recommended_courses.extend(courses)
            
        # Add courses that help develop skills the user wants to improve
        for skill in user_skills:
            courses = cls.query.filter(
                (cls.title.ilike(f'%{skill}%')) | 
                (cls.description.ilike(f'%{skill}%'))
            ).limit(2).all()
            
            recommended_courses.extend(courses)
            
        # Remove duplicates and return
        unique_courses = []
        course_ids = set()
        
        for course in recommended_courses:
            if course.id not in course_ids:
                unique_courses.append(course)
                course_ids.add(course.id)
                
        return unique_courses
    
    @staticmethod
    def create_sample_courses():
        """Create sample courses for demo purposes"""
        sample_courses = [
            Course(
                title='Web Development Fundamentals',
                description='Learn the basics of web development including HTML, CSS, and JavaScript.',
                category='Technology',
                duration='8 weeks',
                level='Beginner',
                url='#',
                provider='TechEdu'
            ),
            Course(
                title='Data Science Fundamentals',
                description='Introduction to data science concepts including statistics, Python, and data visualization.',
                category='Technology',
                duration='10 weeks',
                level='Beginner',
                url='#',
                provider='DataLearn'
            ),
            Course(
                title='Business Management',
                description='Learn business management principles, leadership, and organizational behavior.',
                category='Business',
                duration='6 weeks',
                level='Intermediate',
                url='#',
                provider='BusinessSchool'
            ),
            Course(
                title='Advanced Python Programming',
                description='Deep dive into Python programming with focus on advanced concepts and applications.',
                category='Technology',
                duration='12 weeks',
                level='Advanced',
                url='#',
                provider='TechEdu'
            ),
            Course(
                title='Digital Marketing',
                description='Learn digital marketing strategies including SEO, social media, and content marketing.',
                category='Marketing',
                duration='6 weeks',
                level='Intermediate',
                url='#',
                provider='MarketingPro'
            )
        ]
        
        return sample_courses


# Optional: Enrollment model for tracking user course enrollments
class Enrollment(db.Model):
    """
    Model for tracking user course enrollments
    """
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    enrollment_date = db.Column(db.DateTime, default=datetime.utcnow)
    completion_date = db.Column(db.DateTime)
    progress = db.Column(db.Float, default=0.0)  # Percentage completed
    completed = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<Enrollment {self.id}: User {self.user_id} in Course {self.course_id}>'
    
    def update_progress(self, progress_value):
        """Update the course completion progress"""
        self.progress = min(progress_value, 100.0)
        if self.progress >= 100.0:
            self.completed = True
            self.completion_date = datetime.utcnow()
