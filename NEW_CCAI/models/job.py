from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Job(db.Model):
    """
    Model for job listings and opportunities.
    """
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    company = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100))
    description = db.Column(db.Text)
    requirements = db.Column(db.Text)
    salary_range = db.Column(db.String(50))
    job_type = db.Column(db.String(50))  # Full-time, Part-time, Contract, etc.
    remote = db.Column(db.Boolean, default=False)
    application_url = db.Column(db.String(200))
    posted_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    
    # Relationships
    applications = db.relationship('Application', backref='job', lazy=True)
    saved_by_users = db.relationship('SavedJob', backref='job', lazy=True)

    def __init__(self, title, company, location=None, description=None, 
                 requirements=None, salary_range=None, job_type=None, 
                 remote=False, application_url=None, expires_at=None):
        self.title = title
        self.company = company
        self.location = location
        self.description = description
        self.requirements = requirements
        self.salary_range = salary_range
        self.job_type = job_type
        self.remote = remote
        self.application_url = application_url
        self.expires_at = expires_at

    def __repr__(self):
        return f'<Job {self.id}: {self.title} at {self.company}>'
    
    def to_dict(self):
        """Convert job data to dictionary for easy serialization"""
        return {
            'id': self.id,
            'title': self.title,
            'company': self.company,
            'location': self.location,
            'description': self.description,
            'requirements': self.requirements,
            'salary_range': self.salary_range,
            'job_type': self.job_type,
            'remote': self.remote,
            'application_url': self.application_url,
            'posted_at': self.posted_at.strftime('%Y-%m-%d %H:%M:%S') if self.posted_at else None,
            'expires_at': self.expires_at.strftime('%Y-%m-%d %H:%M:%S') if self.expires_at else None
        }
    
    @classmethod
    def search_jobs(cls, search_term, location=None, job_type=None, remote=None):
        """
        Search for jobs based on multiple criteria
        
        Parameters:
        search_term (str): Term to search in title and description
        location (str): Location to filter by
        job_type (str): Job type to filter by
        remote (bool): Remote status to filter by
        
        Returns:
        list: List of matching Job objects
        """
        query = cls.query
        
        # Search in title and description
        if search_term:
            query = query.filter(
                (cls.title.ilike(f'%{search_term}%')) | 
                (cls.description.ilike(f'%{search_term}%')) |
                (cls.company.ilike(f'%{search_term}%'))
            )
        
        # Filter by location
        if location:
            query = query.filter(cls.location.ilike(f'%{location}%'))
            
        # Filter by job type
        if job_type:
            query = query.filter(cls.job_type == job_type)
            
        # Filter by remote status
        if remote is not None:
            query = query.filter(cls.remote == remote)
            
        # Only show non-expired jobs
        query = query.filter((cls.expires_at > datetime.utcnow()) | (cls.expires_at == None))
            
        return query.order_by(cls.posted_at.desc()).all()
    
    @classmethod
    def get_recent_jobs(cls, limit=10):
        """Get most recently posted jobs"""
        return cls.query.order_by(cls.posted_at.desc()).limit(limit).all()
    
    @classmethod
    def get_recommended_jobs(cls, user_skills, user_interests, user_location=None):
        """
        Get personalized job recommendations based on user profile
        
        Parameters:
        user_skills (list): List of user skills
        user_interests (list): List of user interests
        user_location (str): User's preferred location
        
        Returns:
        list: List of recommended jobs
        """
        # This is a placeholder for a recommendation algorithm
        # In a real application, this would contain more sophisticated logic
        
        query = cls.query
        
        # Match jobs with user skills
        if user_skills:
            skill_filters = []
            for skill in user_skills:
                skill_filters.append(cls.requirements.ilike(f'%{skill}%'))
                skill_filters.append(cls.description.ilike(f'%{skill}%'))
                skill_filters.append(cls.title.ilike(f'%{skill}%'))
            
            query = query.filter(db.or_(*skill_filters))
        
        # Consider user location if provided
        if user_location:
            query = query.filter(
                (cls.location.ilike(f'%{user_location}%')) | 
                (cls.remote == True)
            )
        
        # Only show non-expired jobs
        query = query.filter((cls.expires_at > datetime.utcnow()) | (cls.expires_at == None))
        
        return query.order_by(cls.posted_at.desc()).limit(10).all()
    
    @staticmethod
    def create_sample_jobs():
        """Create sample jobs for demo purposes"""
        today = datetime.utcnow()
        
        # Create expiration date 30 days from now
        from datetime import timedelta
        expiry = today + timedelta(days=30)
        
        sample_jobs = [
            Job(
                title='Web Developer',
                company='Tech Solutions Inc.',
                location='Remote',
                description='Looking for a skilled web developer to join our team. You will be responsible for building and maintaining websites and web applications.',
                requirements='HTML, CSS, JavaScript, Python, 2+ years experience',
                salary_range='$60,000 - $80,000',
                job_type='Full-time',
                remote=True,
                expires_at=expiry
            ),
            Job(
                title='Data Analyst',
                company='Data Insights Corp.',
                location='New York, NY',
                description='Seeking a data analyst to join our team. You will analyze data, create reports, and provide insights to drive business decisions.',
                requirements='SQL, Python, Data Visualization, Statistics',
                salary_range='$70,000 - $90,000',
                job_type='Full-time',
                remote=False,
                expires_at=expiry
            ),
            Job(
                title='Marketing Specialist',
                company='Marketing Pro',
                location='Los Angeles, CA',
                description='Join our marketing team to develop and implement marketing strategies. You will be responsible for digital marketing campaigns and content creation.',
                requirements='Digital Marketing, Social Media, SEO, Content Creation',
                salary_range='$50,000 - $70,000',
                job_type='Full-time',
                remote=False,
                expires_at=expiry
            ),
            Job(
                title='Frontend Developer',
                company='WebTech Inc.',
                location='Chicago, IL',
                description='Looking for a frontend developer with experience in modern JavaScript frameworks.',
                requirements='React, Vue.js, HTML, CSS, JavaScript',
                salary_range='$75,000 - $95,000',
                job_type='Full-time',
                remote=True,
                expires_at=expiry
            ),
            Job(
                title='UX Designer',
                company='Design Solutions',
                location='San Francisco, CA',
                description='Join our design team to create user-centered designs for web and mobile applications.',
                requirements='UI/UX Design, Figma, User Research, Prototyping',
                salary_range='$80,000 - $110,000',
                job_type='Full-time',
                remote=False,
                expires_at=expiry
            )
        ]
        
        return sample_jobs


class Application(db.Model):
    """
    Model for job applications submitted by users.
    """
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    status = db.Column(db.String(50), default='Applied')  # Applied, Interviewing, Rejected, Offered, Accepted
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    resume_path = db.Column(db.String(200))
    cover_letter = db.Column(db.Text)
    notes = db.Column(db.Text)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, user_id, job_id, cover_letter=None, resume_path=None):
        self.user_id = user_id
        self.job_id = job_id
        self.cover_letter = cover_letter
        self.resume_path = resume_path
    
    def __repr__(self):
        return f'<Application {self.id}: User {self.user_id} for Job {self.job_id}>'
    
    def update_status(self, new_status, notes=None):
        """Update application status and optionally add notes"""
        self.status = new_status
        if notes:
            self.notes = notes if not self.notes else f"{self.notes}\n\n{notes}"
        self.last_updated = datetime.utcnow()
    
    @classmethod
    def get_user_applications(cls, user_id):
        """Get all applications for a specific user"""
        return cls.query.filter_by(user_id=user_id).all()
    
    @classmethod
    def get_application_stats(cls, user_id):
        """Get application statistics for a user"""
        applications = cls.query.filter_by(user_id=user_id).all()
        
        stats = {
            'total': len(applications),
            'applied': 0,
            'interviewing': 0,
            'rejected': 0,
            'offered': 0,
            'accepted': 0
        }
        
        for app in applications:
            status_lower = app.status.lower()
            if status_lower in stats:
                stats[status_lower] += 1
            elif status_lower == 'applied':
                stats['applied'] += 1
        
        return stats


class SavedJob(db.Model):
    """
    Model for jobs saved by users for later viewing.
    """
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    saved_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    
    def __init__(self, user_id, job_id, notes=None):
        self.user_id = user_id
        self.job_id = job_id
        self.notes = notes
    
    def __repr__(self):
        return f'<SavedJob {self.id}: User {self.user_id} saved Job {self.job_id}>'
    
    @classmethod
    def get_user_saved_jobs(cls, user_id):
        """Get all jobs saved by a specific user"""
        return cls.query.filter_by(user_id=user_id).all()
