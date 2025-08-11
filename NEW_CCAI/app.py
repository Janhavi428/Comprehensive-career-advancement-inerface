from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
import os
from flask import jsonify
import sqlite3
from datetime import datetime, timedelta

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)
app.config['DATABASE'] = 'job_portal.db'

# Add split filter to Jinja environment
@app.template_filter('split')
def split_filter(value, delimiter=','):
    """Split a string into a list using the specified delimiter."""
    return value.split(delimiter)


# Database helper functions
def get_db_connection():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    
    # Create Users table
    conn.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        bio TEXT,
        skills TEXT
    )
    ''')
    
    # Create Jobs table
    conn.execute('''
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        company TEXT NOT NULL,
        location TEXT,
        job_type TEXT,
        salary_range TEXT,
        description TEXT,
        posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Create Applications table
    conn.execute('''
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        job_id INTEGER NOT NULL,
        applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (job_id) REFERENCES jobs (id)
    )
    ''')
    
    # Create Assessments table
    conn.execute('''
    CREATE TABLE IF NOT EXISTS assessments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        assessment_type TEXT NOT NULL,
        completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        results TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Insert sample data for jobs if the table is empty
    if not conn.execute('SELECT * FROM jobs').fetchone():
        sample_jobs = [
            ('Software Engineer', 'Tech Solutions Inc.', 'San Francisco, CA', 'Full-time', '$120,000 - $150,000', 
             'We are looking for a skilled Software Engineer with experience in Python and web development frameworks like Flask and Django.', 
             datetime.now() - timedelta(days=2)),
            ('Data Analyst', 'Data Insights Co.', 'Remote', 'Full-time', '$90,000 - $110,000',
             'Seeking a data analyst with strong SQL skills and experience with data visualization tools.',
             datetime.now() - timedelta(days=5)),
            ('Product Manager', 'Product Innovations', 'New York, NY', 'Full-time', '$130,000 - $160,000',
             'We are looking for an experienced Product Manager to lead our product development initiatives.',
             datetime.now() - timedelta(days=1)),
            ('UX/UI Designer', 'Creative Design Agency', 'Chicago, IL', 'Contract', '$70,000 - $90,000',
             'Seeking a talented UX/UI Designer to create intuitive and engaging user experiences for our clients.',
             datetime.now() - timedelta(days=7)),
            ('Frontend Developer', 'Web Solutions Ltd', 'Austin, TX', 'Full-time', '$100,000 - $125,000',
             'Looking for a Frontend Developer with expertise in React.js and modern JavaScript frameworks.',
             datetime.now() - timedelta(days=3)),
            ('DevOps Engineer', 'Cloud Systems Inc', 'Seattle, WA', 'Full-time', '$130,000 - $160,000',
             'We are seeking a DevOps Engineer to help build and maintain our cloud infrastructure.',
             datetime.now() - timedelta(days=4))
        ]
        
        for job in sample_jobs:
            conn.execute('''
            INSERT INTO jobs (title, company, location, job_type, salary_range, description, posted_at) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', job)
    
    # Check if default users exist, if not add them
    if not conn.execute('SELECT * FROM users WHERE username = ?', ('manikanta',)).fetchone():
        # Add default user with username "manikanta"
        conn.execute('''
        INSERT INTO users (username, email, password, first_name, last_name, bio, skills)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', ('manikanta', 'manikanta@example.com', generate_password_hash('password'), 'Manikanta', 'User',
              'Experienced software professional with a passion for web development and data analysis.',
              'Python,JavaScript,HTML,CSS,SQL,Flask,React'))
    
    conn.commit()
    conn.close()

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User model
class User(UserMixin):
    def __init__(self, id, username, email, password, first_name, last_name, bio=None, skills=None):
        self.id = id
        self.username = username
        self.email = email
        self.password = password
        self.first_name = first_name
        self.last_name = last_name
        self.bio = bio
        self.skills = skills
    
    @staticmethod
    def get_by_id(user_id):
        conn = get_db_connection()
        user_data = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
        conn.close()
        
        if user_data:
            return User(
                id=user_data['id'],
                username=user_data['username'],
                email=user_data['email'],
                password=user_data['password'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                bio=user_data['bio'],
                skills=user_data['skills']
            )
        return None
    
    @staticmethod
    def get_by_username(username):
        conn = get_db_connection()
        user_data = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user_data:
            return User(
                id=user_data['id'],
                username=user_data['username'],
                email=user_data['email'],
                password=user_data['password'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                bio=user_data['bio'],
                skills=user_data['skills']
            )
        return None
    
    def get_applications(self):
        conn = get_db_connection()
        applications = []
        
        application_data = conn.execute('''
            SELECT a.id, a.job_id, a.applied_at, a.status, j.title, j.company
            FROM applications a
            JOIN jobs j ON a.job_id = j.id
            WHERE a.user_id = ?
        ''', (self.id,)).fetchall()
        
        for app in application_data:
            applications.append({
                'id': app['id'],
                'job_id': app['job_id'],
                'job_title': app['title'],
                'company': app['company'],
                'applied_at': app['applied_at'],
                'status': app['status']
            })
        
        conn.close()
        return applications
    
    def get_assessments(self):
        conn = get_db_connection()
        assessments = []
        
        assessment_data = conn.execute('''
            SELECT id, assessment_type, completed_at, results
            FROM assessments
            WHERE user_id = ?
        ''', (self.id,)).fetchall()
        
        for assessment in assessment_data:
            # Convert SQLite Row to dictionary to allow modification
            assessment_dict = dict(assessment)
            # Parse the timestamp if needed
            if isinstance(assessment_dict['completed_at'], str):
                try:
                    assessment_dict['completed_at'] = datetime.strptime(assessment_dict['completed_at'], '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    assessment_dict['completed_at'] = datetime.now()
            
            assessments.append(assessment_dict)
        
        conn.close()
        return assessments

class Job:
    @staticmethod
    def search(keyword=None, location=None, job_type=None):
        conn = get_db_connection()
        query = 'SELECT * FROM jobs WHERE 1=1'
        params = []
        
        if keyword:
            query += ' AND (title LIKE ? OR company LIKE ? OR description LIKE ?)'
            keyword_param = f'%{keyword}%'
            params.extend([keyword_param, keyword_param, keyword_param])
        
        if location:
            query += ' AND location LIKE ?'
            params.append(f'%{location}%')
        
        if job_type:
            query += ' AND job_type = ?'
            params.append(job_type)
        
        # Get rows from database
        job_rows = conn.execute(query, params).fetchall()
        conn.close()
        
        # Convert Row objects to dictionaries to allow modification
        jobs = []
        for job_row in job_rows:
            # Convert SQLite Row to dictionary
            job = dict(job_row)
            
            # Convert string dates to datetime objects
            if isinstance(job['posted_at'], str):
                try:
                    job['posted_at'] = datetime.strptime(job['posted_at'], '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    job['posted_at'] = datetime.now()
            
            jobs.append(job)
        
        return jobs
    
    @staticmethod
    def get_by_id(job_id):
        conn = get_db_connection()
        job_row = conn.execute('SELECT * FROM jobs WHERE id = ?', (job_id,)).fetchone()
        conn.close()
        
        if job_row:
            # Convert SQLite Row to dictionary
            job = dict(job_row)
            
            # Convert string dates to datetime objects if needed
            if isinstance(job['posted_at'], str):
                try:
                    job['posted_at'] = datetime.strptime(job['posted_at'], '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    job['posted_at'] = datetime.now()
            
            return job
        return None

@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(user_id)

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/dashboard')
@login_required
def dashboard():
    # Get job listings for the dashboard
    conn = get_db_connection()
    recent_job_rows = conn.execute('SELECT * FROM jobs ORDER BY posted_at DESC LIMIT 5').fetchall()
    conn.close()
    
    # Convert Row objects to dictionaries and format dates
    recent_jobs = []
    jobs = {}
    for job_row in recent_job_rows:
        # Convert to dictionary
        job = dict(job_row)
        
        # Format posted_at date
        if isinstance(job['posted_at'], str):
            try:
                job['posted_at'] = datetime.strptime(job['posted_at'], '%Y-%m-%d %H:%M:%S')
            except ValueError:
                job['posted_at'] = datetime.now()
        
        recent_jobs.append(job)
        jobs[job['id']] = job
    
    # If the user has completed assessments, get their skills
    user_skills = []
    assessments = current_user.get_assessments()
    for assessment in assessments:
        if assessment.get('assessment_type') == 'skills':
            import json
            results = json.loads(assessment.get('results', '{}'))
            user_skills = list(results.keys())
            break
    
    # Get the user's applications
    applications = current_user.get_applications()
    
    return render_template('dashboard.html', 
                          recent_jobs=recent_jobs,
                          user_skills=user_skills,
                          applications=applications,
                          jobs=jobs)  # Pass the formatted jobs dictionary


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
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
            
        # Check if passwords match
        if password != confirm_password:
            flash('Passwords do not match.')
            return redirect(url_for('register'))
            
        # Check if terms are accepted
        if not terms:
            flash('You must accept the Terms of Service and Privacy Policy.')
            return redirect(url_for('register'))
            
        conn = get_db_connection()
        
        # Check if username already exists
        if conn.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone():
            flash('Username already exists. Please choose another one.')
            conn.close()
            return redirect(url_for('register'))
        
        # Check if email already exists
        if conn.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone():
            flash('Email already in use. Please use a different email.')
            conn.close()
            return redirect(url_for('register'))
        
        # Create new user
        conn.execute('''
        INSERT INTO users (username, email, password, first_name, last_name)
        VALUES (?, ?, ?, ?, ?)
        ''', (username, email, generate_password_hash(password), first_name, last_name))
        
        conn.commit()
        conn.close()
        
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        # Find user by username
        user = User.get_by_username(username)
        
        # Check if user exists and password is correct
        if not user or not check_password_hash(user.password, password):
            flash('Please check your login details and try again.')
            return redirect(url_for('login'))
        
        # Log user in
        login_user(user, remember=remember)
        return redirect(url_for('dashboard'))
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/profile')
@login_required
def profile():
    applications = current_user.get_applications()
    assessments = current_user.get_assessments()
    return render_template('profile.html', applications=applications, assessments=assessments)

@app.route('/update_profile', methods=['GET', 'POST'])
@login_required
def update_profile():
    if request.method == 'POST':
        bio = request.form.get('bio')
        skills = request.form.get('skills')
        
        conn = get_db_connection()
        conn.execute('''
        UPDATE users SET bio = ?, skills = ? WHERE id = ?
        ''', (bio, skills, current_user.id))
        conn.commit()
        conn.close()
        
        # Update current user object
        current_user.bio = bio
        current_user.skills = skills
        
        flash('Profile updated successfully!')
        return redirect(url_for('profile'))
    
    return render_template('update_profile.html')

@app.route('/assessment')
@login_required
def assessment():
    assessments = current_user.get_assessments()
    return render_template('assessment.html', assessments=assessments)

# Define assessment questions
assessment_questions = {
    'skills': [
        {
            'id': '1',
            'question': 'How would you rate your Python skills?',
            'type': 'single_choice',
            'options': ['Beginner', 'Intermediate', 'Advanced', 'Expert']
        },
        {
            'id': '2',
            'question': 'How would you rate your JavaScript skills?',
            'type': 'single_choice',
            'options': ['Beginner', 'Intermediate', 'Advanced', 'Expert']
        },
        {
            'id': '3',
            'question': 'How would you rate your SQL skills?',
            'type': 'single_choice',
            'options': ['Beginner', 'Intermediate', 'Advanced', 'Expert']
        },
        {
            'id': '4',
            'question': 'How would you rate your problem-solving skills?',
            'type': 'single_choice',
            'options': ['Beginner', 'Intermediate', 'Advanced', 'Expert']
        },
        {
            'id': '5',
            'question': 'Which technical areas are you experienced in?',
            'type': 'multiple_choice',
            'options': ['Web Development', 'Mobile Development', 'Database Management', 'DevOps', 'Cloud Computing', 'Machine Learning', 'UI/UX Design']
        }
    ],
    'interests': [
        {
            'id': '1',
            'question': 'How interested are you in Software Development?',
            'type': 'single_choice',
            'options': ['Not Interested', 'Slightly Interested', 'Moderately Interested', 'Very Interested', 'Extremely Interested']
        },
        {
            'id': '2',
            'question': 'How interested are you in Data Analysis?',
            'type': 'single_choice',
            'options': ['Not Interested', 'Slightly Interested', 'Moderately Interested', 'Very Interested', 'Extremely Interested']
        },
        {
            'id': '3',
            'question': 'How interested are you in Project Management?',
            'type': 'single_choice',
            'options': ['Not Interested', 'Slightly Interested', 'Moderately Interested', 'Very Interested', 'Extremely Interested']
        },
        {
            'id': '4',
            'question': 'How interested are you in Artificial Intelligence?',
            'type': 'single_choice',
            'options': ['Not Interested', 'Slightly Interested', 'Moderately Interested', 'Very Interested', 'Extremely Interested']
        },
        {
            'id': '5',
            'question': 'Which industries interest you the most?',
            'type': 'multiple_choice',
            'options': ['Technology', 'Healthcare', 'Finance', 'Education', 'Entertainment', 'Retail', 'Manufacturing']
        }
    ],
    'values': [
        {
            'id': '1',
            'question': 'How important is Work-Life Balance to you?',
            'type': 'single_choice',
            'options': ['Not Important', 'Slightly Important', 'Moderately Important', 'Very Important', 'Extremely Important']
        },
        {
            'id': '2',
            'question': 'How important is Career Growth to you?',
            'type': 'single_choice',
            'options': ['Not Important', 'Slightly Important', 'Moderately Important', 'Very Important', 'Extremely Important']
        },
        {
            'id': '3',
            'question': 'How important is Company Culture to you?',
            'type': 'single_choice',
            'options': ['Not Important', 'Slightly Important', 'Moderately Important', 'Very Important', 'Extremely Important']
        },
        {
            'id': '4',
            'question': 'How important is Company Reputation to you?',
            'type': 'single_choice',
            'options': ['Not Important', 'Slightly Important', 'Moderately Important', 'Very Important', 'Extremely Important']
        },
        {
            'id': '5',
            'question': 'Which workplace values matter most to you?',
            'type': 'multiple_choice',
            'options': ['Innovation', 'Teamwork', 'Diversity', 'Social Responsibility', 'Sustainability', 'Transparency', 'Customer Focus']
        }
    ]
}

@app.route('/take_assessment/<assessment_type>')
@login_required
def take_assessment(assessment_type):
    # Check if the assessment type exists
    if assessment_type not in assessment_questions:
        flash('Assessment type not found.')
        return redirect(url_for('assessment'))
    
    # Get the questions for this assessment type
    questions = assessment_questions[assessment_type]
    
    return render_template('take_assessment.html', 
                           assessment_type=assessment_type, 
                           questions=questions)

@app.route('/submit_assessment/<assessment_type>', methods=['POST'])
@login_required
def submit_assessment(assessment_type):
    # Check if the assessment type exists
    if assessment_type not in assessment_questions:
        return jsonify({'success': False, 'message': 'Assessment type not found.'})
    
    # Process the submitted answers
    results = {}
    assessment_data = request.form
    
    for key, value in assessment_data.items():
        if key.startswith('question_'):
            question_id = key.split('_')[1]
            results[question_id] = value
    
    # Generate a simplified result summary based on the answers
    summary = {}
    
    if assessment_type == 'skills':
        # Simple processing - in a real app, you'd have more sophisticated analysis
        if 'question_1' in results:
            summary['Python'] = results['question_1']
        if 'question_2' in results:
            summary['JavaScript'] = results['question_2']
        if 'question_3' in results:
            summary['SQL'] = results['question_3']
        if 'question_4' in results:
            summary['Problem Solving'] = results['question_4']
            
        # Process multiple choice questions
        if 'question_5' in results:
            areas = results['question_5'].split(',') if results['question_5'] else []
            for area in areas:
                summary[area] = 'Experienced'
    
    elif assessment_type == 'interests':
        if 'question_1' in results:
            summary['Software Development'] = results['question_1']
        if 'question_2' in results:
            summary['Data Analysis'] = results['question_2']
        if 'question_3' in results:
            summary['Project Management'] = results['question_3']
        if 'question_4' in results:
            summary['Artificial Intelligence'] = results['question_4']
            
        if 'question_5' in results:
            industries = results['question_5'].split(',') if results['question_5'] else []
            for industry in industries:
                summary[industry] = 'Interested'
    
    elif assessment_type == 'values':
        if 'question_1' in results:
            summary['Work-Life Balance'] = results['question_1']
        if 'question_2' in results:
            summary['Career Growth'] = results['question_2']
        if 'question_3' in results:
            summary['Company Culture'] = results['question_3']
        if 'question_4' in results:
            summary['Company Reputation'] = results['question_4']
            
        if 'question_5' in results:
            values = results['question_5'].split(',') if results['question_5'] else []
            for value in values:
                summary[value] = 'Important'
    
    # Convert summary to JSON for storage
    import json
    results_json = json.dumps(summary)
    
    conn = get_db_connection()
    
    # Check if assessment of this type already exists for the user
    existing = conn.execute('''
    SELECT id FROM assessments 
    WHERE user_id = ? AND assessment_type = ?
    ''', (current_user.id, assessment_type)).fetchone()
    
    if existing:
        # Update existing assessment
        conn.execute('''
        UPDATE assessments 
        SET completed_at = CURRENT_TIMESTAMP, results = ? 
        WHERE id = ?
        ''', (results_json, existing['id']))
        assessment_id = existing['id']
        message = f'Your {assessment_type} assessment has been updated.'
    else:
        # Create new assessment
        cursor = conn.execute('''
        INSERT INTO assessments (user_id, assessment_type, results)
        VALUES (?, ?, ?)
        ''', (current_user.id, assessment_type, results_json))
        assessment_id = cursor.lastrowid
        message = f'You have completed the {assessment_type} assessment.'
    
    conn.commit()
    conn.close()
    
    flash(message)
    return redirect(url_for('assessment_result', assessment_id=assessment_id))

@app.route('/assessment_result/<int:assessment_id>')
@login_required
def assessment_result(assessment_id):
    conn = get_db_connection()
    assessment_row = conn.execute('''
    SELECT id, assessment_type, completed_at, results
    FROM assessments
    WHERE id = ? AND user_id = ?
    ''', (assessment_id, current_user.id)).fetchone()
    conn.close()
    
    if not assessment_row:
        flash('Assessment not found.')
        return redirect(url_for('assessment'))
    
    # Convert Row to dictionary
    assessment = dict(assessment_row)
    
    # Parse results JSON
    import json
    results = json.loads(assessment['results'])
    
    # Format the completed_at timestamp properly
    if isinstance(assessment['completed_at'], str):
        try:
            completed_at = datetime.strptime(assessment['completed_at'], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            completed_at = datetime.now()
    else:
        completed_at = assessment['completed_at']
    
    return render_template('assessment_result.html', 
                           assessment=assessment,
                           assessment_id=assessment_id,
                           assessment_type=assessment['assessment_type'],
                           completed_at=completed_at,
                           results=results)

@app.route('/user_applications')
@login_required
def user_applications():
    applications = current_user.get_applications()
    return render_template('user_applications.html', applications=applications)

@app.route('/job_search')
def job_search():
    # Get search parameters from request
    keyword = request.args.get('keyword', '')
    location = request.args.get('location', '')
    job_type = request.args.get('job_type', '')
    
    # Use the Job class to search for jobs - this now returns dictionaries instead of Row objects
    filtered_jobs = Job.search(keyword=keyword, location=location, job_type=job_type)
    
    return render_template('job_search.html', jobs=filtered_jobs)

@app.route('/job_detail/<int:job_id>')
def job_detail(job_id):
    job = Job.get_by_id(job_id)
    if not job:
        flash('Job not found.')
        return redirect(url_for('job_search'))
    
    return render_template('job_detail.html', job=job)
    
@app.route('/apply_job/<int:job_id>', methods=['GET', 'POST'])
@login_required
def apply_job(job_id):
    job = Job.get_by_id(job_id)
    if not job:
        flash('Job not found.')
        return redirect(url_for('job_search'))
    
    # Check if already applied
    conn = get_db_connection()
    existing = conn.execute('''
    SELECT id FROM applications
    WHERE user_id = ? AND job_id = ?
    ''', (current_user.id, job_id)).fetchone()
    
    if existing:
        flash('You have already applied for this position.')
        conn.close()
        return redirect(url_for('job_detail', job_id=job_id))
    
    if request.method == 'POST':
        # Process application
        conn.execute('''
        INSERT INTO applications (user_id, job_id, status)
        VALUES (?, ?, ?)
        ''', (current_user.id, job_id, 'Applied'))
        
        conn.commit()
        conn.close()
        
        flash('Your application has been submitted successfully!')
        return redirect(url_for('user_applications'))
    
    conn.close()
    return render_template('apply_job.html', job=job)

@app.route('/resources/<category>')
def resources(category):
    # In a real application, you would fetch resources from a database
    return render_template('resources.html', category=category)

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
    # Create database tables before running the app
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
