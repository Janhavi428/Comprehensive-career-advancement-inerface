from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime, timedelta

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)

# Add split filter to Jinja environment
@app.template_filter('split')
def split_filter(value, delimiter=','):
    """Split a string into a list using the specified delimiter."""
    return value.split(delimiter)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Mock database for demonstration purposes
class Application:
    def __init__(self, id, job, applied_at, status):
        self.id = id
        self.job = job
        self.applied_at = applied_at
        self.status = status

class Job:
    def __init__(self, id, title, company, location=None, job_type=None, salary_range=None, description=None, posted_at=None):
        self.id = id
        self.title = title
        self.company = company
        self.location = location
        self.job_type = job_type
        self.salary_range = salary_range
        self.description = description
        self.posted_at = posted_at or datetime.now()

class Assessment:
    def __init__(self, id, assessment_type, completed_at, results=None):
        self.id = id
        self.assessment_type = assessment_type
        self.completed_at = completed_at
        self.results = results or {}

# Sample data
jobs = {
    '1': Job(
        '1', 
        'Software Engineer', 
        'Tech Solutions Inc.', 
        'San Francisco, CA', 
        'Full-time', 
        '$120,000 - $150,000',
        'We are looking for a skilled Software Engineer with experience in Python and web development frameworks like Flask and Django. The ideal candidate will have strong problem-solving skills and be able to work in a collaborative environment.',
        datetime.now() - timedelta(days=2)
    ),
    '2': Job(
        '2', 
        'Data Analyst', 
        'Data Insights Co.', 
        'Remote', 
        'Full-time', 
        '$90,000 - $110,000',
        'Seeking a data analyst with strong SQL skills and experience with data visualization tools. The role involves analyzing complex datasets and creating meaningful insights for business stakeholders.',
        datetime.now() - timedelta(days=5)
    ),
    '3': Job(
        '3', 
        'Product Manager', 
        'Product Innovations', 
        'New York, NY', 
        'Full-time', 
        '$130,000 - $160,000',
        'We are looking for an experienced Product Manager to lead our product development initiatives. The ideal candidate will have a track record of successful product launches and excellent communication skills.',
        datetime.now() - timedelta(days=1)
    ),
    '4': Job(
        '4', 
        'UX/UI Designer', 
        'Creative Design Agency', 
        'Chicago, IL', 
        'Contract', 
        '$70,000 - $90,000',
        'Seeking a talented UX/UI Designer to create intuitive and engaging user experiences for our clients. The ideal candidate will have a strong portfolio demonstrating their design skills and user-centered approach.',
        datetime.now() - timedelta(days=7)
    ),
    '5': Job(
        '5', 
        'Frontend Developer', 
        'Web Solutions Ltd', 
        'Austin, TX', 
        'Full-time', 
        '$100,000 - $125,000',
        'Looking for a Frontend Developer with expertise in React.js and modern JavaScript frameworks. The ideal candidate will have a strong understanding of responsive design and cross-browser compatibility.',
        datetime.now() - timedelta(days=3)
    ),
    '6': Job(
        '6', 
        'DevOps Engineer', 
        'Cloud Systems Inc', 
        'Seattle, WA', 
        'Full-time', 
        '$130,000 - $160,000',
        'We are seeking a DevOps Engineer to help build and maintain our cloud infrastructure. Experience with AWS, Docker, and CI/CD pipelines is required.',
        datetime.now() - timedelta(days=4)
    )
}

# User model
class User(UserMixin):
    def __init__(self, id, username, email, password, first_name, last_name):
        self.id = id
        self.username = username
        self.email = email
        self.password = password
        self.first_name = first_name
        self.last_name = last_name
        self.bio = None
        self.skills = None
        self.applications = []
        self.assessments = []

# Sample users - Adding your username "manikanta"
users = {
    '1': User('1', 'johndoe', 'john@example.com', generate_password_hash('password123'), 'John', 'Doe'),
    '2': User('2', 'manikanta', 'manikanta@example.com', generate_password_hash('password'), 'Manikanta', 'User')
}

# Add sample data to users
for user_id, user in users.items():
    user.bio = "Experienced software professional with a passion for web development and data analysis."
    user.skills = "Python,JavaScript,HTML,CSS,SQL,Flask,React"
    user.applications = [
        Application('1', jobs['1'], datetime.now(), 'Applied'),
        Application('2', jobs['2'], datetime.now(), 'Interviewing')
    ]
    user.assessments = [
        Assessment('1', 'technical', datetime.now(), {'Python': 'Expert', 'JavaScript': 'Intermediate', 'SQL': 'Advanced'}),
        Assessment('2', 'personality', datetime.now(), {'Communication': 'Strong', 'Leadership': 'Developing', 'Teamwork': 'Strong'}),
        Assessment('3', 'skills', datetime.now(), {'Problem Solving': 'Expert', 'Communication': 'Advanced', 'Teamwork': 'Expert'}),
        Assessment('4', 'interests', datetime.now(), {'Software Development': 'Very interested', 'Data Analysis': 'Somewhat interested', 'Project Management': 'Very interested'}),
        Assessment('5', 'values', datetime.now(), {'Work-Life Balance': 'Very important', 'Career Growth': 'Very important', 'Company Culture': 'Somewhat important'})
    ]

@login_manager.user_loader
def load_user(user_id):
    return users.get(user_id)

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))
        
    if request.method == 'POST':
        # Extract form data
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        terms = request.form.get('terms')
        
        # Validate form data
        if not username or not email or not password or not confirm_password or not first_name or not last_name:
            flash('All fields are required.')
            return redirect(url_for('register'))
            
        # Check if username already exists
        for user in users.values():
            if user.username == username:
                flash('Username already exists. Please choose another one.')
                return redirect(url_for('register'))
                
        # Check if email already exists
        for user in users.values():
            if user.email == email:
                flash('Email already in use. Please use a different email.')
                return redirect(url_for('register'))
                
        # Check if passwords match
        if password != confirm_password:
            flash('Passwords do not match.')
            return redirect(url_for('register'))
            
        # Check if terms are accepted
        if not terms:
            flash('You must accept the Terms of Service and Privacy Policy.')
            return redirect(url_for('register'))
            
        # Create new user
        user_id = str(len(users) + 1)
        users[user_id] = User(
            id=user_id,
            username=username,
            email=email,
            password=generate_password_hash(password),
            first_name=first_name,
            last_name=last_name
        )
        
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        # Find user by username
        user = None
        for u in users.values():
            if u.username == username:
                user = u
                break
        
        # Check if user exists and password is correct
        if not user or not check_password_hash(user.password, password):
            flash('Please check your login details and try again.')
            return redirect(url_for('login'))
        
        # Log user in
        login_user(user, remember=remember)
        return redirect(url_for('profile'))
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@app.route('/update_profile', methods=['GET', 'POST'])
@login_required
def update_profile():
    if request.method == 'POST':
        # Update user profile data
        current_user.bio = request.form.get('bio')
        current_user.skills = request.form.get('skills')
        
        flash('Profile updated successfully!')
        return redirect(url_for('profile'))
    
    return render_template('update_profile.html')

@app.route('/assessment')
@login_required
def assessment():
    return render_template('assessment.html', assessments=current_user.assessments)

@app.route('/take_assessment/<assessment_type>')
@login_required
def take_assessment(assessment_type):
    # For demonstration purposes, we'll simulate completing an assessment
    # In a real application, you would render a form specific to the assessment type
    
    # Let's create a sample result based on the assessment type
    if assessment_type == 'skills':
        results = {'Python': 'Expert', 'JavaScript': 'Intermediate', 'Problem Solving': 'Advanced'}
    elif assessment_type == 'interests':
        results = {'Software Development': 'Very interested', 'Data Analysis': 'Somewhat interested', 'AI': 'Very interested'}
    elif assessment_type == 'values':
        results = {'Work-Life Balance': 'Very important', 'Innovation': 'Very important', 'Teamwork': 'Somewhat important'}
    else:
        results = {}
    
    # Create a new assessment
    assessment_id = str(len(current_user.assessments) + 1)
    new_assessment = Assessment(assessment_id, assessment_type, datetime.now(), results)
    
    # Add to user's assessments (replace if existing of same type, for simplicity)
    for i, assessment in enumerate(current_user.assessments):
        if assessment.assessment_type == assessment_type:
            current_user.assessments[i] = new_assessment
            flash(f'Your {assessment_type} assessment has been updated.')
            return redirect(url_for('assessment_result', assessment_id=assessment_id))
    
    # Or add as new if not replacing
    current_user.assessments.append(new_assessment)
    flash(f'You have completed the {assessment_type} assessment.')
    
    return redirect(url_for('assessment_result', assessment_id=assessment_id))

@app.route('/assessment_result/<assessment_id>')
@login_required
def assessment_result(assessment_id):
    # Find the assessment by ID
    assessment = None
    for a in current_user.assessments:
        if a.id == assessment_id:
            assessment = a
            break
    
    if not assessment:
        flash('Assessment not found.')
        return redirect(url_for('assessment'))
    
    return render_template('assessment_result.html', assessment=assessment)

@app.route('/user_applications')
@login_required
def user_applications():
    return render_template('user_applications.html')

@app.route('/job_search')
def job_search():
    # Get search parameters from request
    keyword = request.args.get('keyword', '')
    location = request.args.get('location', '')
    job_type = request.args.get('job_type', '')
    
    # Filter jobs based on search parameters
    filtered_jobs = list(jobs.values())
    
    if keyword:
        keyword = keyword.lower()
        filtered_jobs = [job for job in filtered_jobs if 
                        keyword in job.title.lower() or 
                        keyword in job.company.lower() or 
                        (job.description and keyword in job.description.lower())]
    
    if location:
        location = location.lower()
        filtered_jobs = [job for job in filtered_jobs if 
                        job.location and location in job.location.lower()]
    
    if job_type:
        filtered_jobs = [job for job in filtered_jobs if 
                        job.job_type and job_type == job.job_type]
    
    return render_template('job_search.html', jobs=filtered_jobs)

@app.route('/job_detail/<job_id>')
def job_detail(job_id):
    job = jobs.get(job_id)
    if not job:
        flash('Job not found.')
        return redirect(url_for('job_search'))
    
    return render_template('job_detail.html', job=job)

@app.route('/apply_job/<job_id>', methods=['GET', 'POST'])
@login_required
def apply_job(job_id):
    job = jobs.get(job_id)
    if not job:
        flash('Job not found.')
        return redirect(url_for('job_search'))
    
    # Check if already applied
    for application in current_user.applications:
        if application.job.id == job_id:
            flash('You have already applied for this position.')
            return redirect(url_for('job_detail', job_id=job_id))
    
    if request.method == 'POST':
        # Process application
        application_id = str(len(current_user.applications) + 1)
        new_application = Application(application_id, job, datetime.now(), 'Applied')
        current_user.applications.append(new_application)
        
        flash('Your application has been submitted successfully!')
        return redirect(url_for('user_applications'))
    
    return render_template('apply_job.html', job=job)

@app.route('/resources/<category>')
def resources(category):
    # In a real application, you would fetch resources from a database
    return render_template('resources.html', category=category)

# Add the missing routes that are referenced in templates
@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        # In a real application, you would implement password reset logic here
        flash('If your email is registered, you will receive a password reset link shortly.')
        return redirect(url_for('login'))
    return render_template('forgot_password.html')

@app.route('/oauth_login/<provider>')
def oauth_login(provider):
    # Placeholder for OAuth integration
    flash(f'Login with {provider} is not implemented yet.')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
