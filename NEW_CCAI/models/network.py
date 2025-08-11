from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app import Connection

network = Blueprint('network', __name__)

@network.route('/networking')
@login_required
def networking():
    """Display the user's professional connections and networking resources."""
    connections = Connection.query.filter_by(user_id=current_user.id).all()
    upcoming_events = get_upcoming_networking_events()
    reminders = get_connection_reminders(current_user.id)
    return render_template('networking.html', 
                           connections=connections, 
                           upcoming_events=upcoming_events,
                           reminders=reminders)

@network.route('/add_connection', methods=['GET', 'POST'])
@login_required
def add_connection():
    """Add a new professional connection to the user's network."""
    if request.method == 'POST':
        name = request.form.get('name')
        company = request.form.get('company')
        position = request.form.get('position')
        email = request.form.get('email')
        phone = request.form.get('phone')
        notes = request.form.get('notes')
        relationship_type = request.form.get('relationship_type', 'Professional')
        
        if not name:
            flash('Name is required!', 'danger')
            return redirect(url_for('network.add_connection'))
        
        new_connection = Connection(
            user_id=current_user.id,
            connection_name=name,
            company=company,
            position=position,
            email=email,
            phone=phone,
            notes=notes,
            relationship_type=relationship_type
        )
        
        db.session.add(new_connection)
        db.session.commit()
        
        flash('Connection added successfully!', 'success')
        return redirect(url_for('network.networking'))
    
    return render_template('add_connection.html')

@network.route('/edit_connection/<int:connection_id>', methods=['GET', 'POST'])
@login_required
def edit_connection(connection_id):
    """Edit an existing professional connection."""
    connection = Connection.query.get_or_404(connection_id)
    
    # Ensure the connection belongs to the current user
    if connection.user_id != current_user.id:
        flash('You do not have permission to edit this connection.', 'danger')
        return redirect(url_for('network.networking'))
    
    if request.method == 'POST':
        connection.connection_name = request.form.get('name')
        connection.company = request.form.get('company')
        connection.position = request.form.get('position')
        connection.email = request.form.get('email')
        connection.phone = request.form.get('phone')
        connection.notes = request.form.get('notes')
        connection.relationship_type = request.form.get('relationship_type', 'Professional')
        
        db.session.commit()
        flash('Connection updated successfully!', 'success')
        return redirect(url_for('network.networking'))
    
    return render_template('edit_connection.html', connection=connection)

@network.route('/delete_connection/<int:connection_id>', methods=['POST'])
@login_required
def delete_connection(connection_id):
    """Delete a professional connection."""
    connection = Connection.query.get_or_404(connection_id)
    
    # Ensure the connection belongs to the current user
    if connection.user_id != current_user.id:
        flash('You do not have permission to delete this connection.', 'danger')
        return redirect(url_for('network.networking'))
    
    db.session.delete(connection)
    db.session.commit()
    
    flash('Connection deleted successfully!', 'success')
    return redirect(url_for('network.networking'))

@network.route('/connection/<int:connection_id>')
@login_required
def connection_detail(connection_id):
    """View detailed information about a specific connection."""
    connection = Connection.query.get_or_404(connection_id)
    
    # Ensure the connection belongs to the current user
    if connection.user_id != current_user.id:
        flash('You do not have permission to view this connection.', 'danger')
        return redirect(url_for('network.networking'))
    
    # Get interaction history for this connection
    interactions = get_connection_interactions(connection_id)
    
    return render_template('connection_detail.html', 
                           connection=connection,
                           interactions=interactions)

@network.route('/network/filter', methods=['GET'])
@login_required
def filter_connections():
    """Filter connections based on search terms and categories."""
    search_term = request.args.get('search', '')
    category = request.args.get('category', 'All')
    
    query = Connection.query.filter_by(user_id=current_user.id)
    
    if search_term:
        query = query.filter(
            (Connection.connection_name.ilike(f'%{search_term}%')) |
            (Connection.company.ilike(f'%{search_term}%')) |
            (Connection.position.ilike(f'%{search_term}%'))
        )
    
    if category != 'All':
        query = query.filter_by(relationship_type=category)
    
    connections = query.all()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # For AJAX requests, return only the connections partial
        return render_template('_connections_list.html', connections=connections)
    
    return render_template('networking.html', 
                           connections=connections,
                           search_term=search_term,
                           selected_category=category)

@network.route('/networking_resources')
@login_required
def networking_resources():
    """Display networking tips, best practices, and resources."""
    tips = get_networking_tips()
    resources = get_networking_resources()
    templates = get_networking_templates()
    
    return render_template('networking_resources.html',
                           tips=tips,
                           resources=resources,
                           templates=templates)

@network.route('/all_events')
@login_required
def all_events():
    """Display all upcoming networking events."""
    events = get_networking_events()
    return render_template('networking_events.html', events=events)

@network.route('/event/<int:event_id>')
@login_required
def event_detail(event_id):
    """Display detailed information about a specific networking event."""
    event = get_event_by_id(event_id)
    return render_template('event_detail.html', event=event)

@network.route('/manage_reminders')
@login_required
def manage_reminders():
    """Manage connection follow-up reminders."""
    reminders = get_connection_reminders(current_user.id)
    return render_template('manage_reminders.html', reminders=reminders)

@network.route('/add_reminder', methods=['GET', 'POST'])
@login_required
def add_reminder():
    """Add a new follow-up reminder for a connection."""
    connections = Connection.query.filter_by(user_id=current_user.id).all()
    
    if request.method == 'POST':
        connection_id = request.form.get('connection_id')
        reminder_text = request.form.get('reminder_text')
        due_date = request.form.get('due_date')
        
        # Add reminder to database (implementation depends on your model structure)
        add_new_reminder(current_user.id, connection_id, reminder_text, due_date)
        
        flash('Reminder added successfully!', 'success')
        return redirect(url_for('network.manage_reminders'))
    
    return render_template('add_reminder.html', connections=connections)

@network.route('/add_interaction/<int:connection_id>', methods=['GET', 'POST'])
@login_required
def add_interaction(connection_id):
    """Record a new interaction with a connection."""
    connection = Connection.query.get_or_404(connection_id)
    
    # Ensure the connection belongs to the current user
    if connection.user_id != current_user.id:
        flash('You do not have permission to add interactions for this connection.', 'danger')
        return redirect(url_for('network.networking'))
    
    if request.method == 'POST':
        interaction_type = request.form.get('interaction_type')
        notes = request.form.get('notes')
        date = request.form.get('date', datetime.now().strftime('%Y-%m-%d'))
        
        # Add interaction to database (implementation depends on your model structure)
        add_new_interaction(connection_id, interaction_type, notes, date)
        
        flash('Interaction recorded successfully!', 'success')
        return redirect(url_for('network.connection_detail', connection_id=connection_id))
    
    return render_template('add_interaction.html', connection=connection)

# Helper functions for data retrieval
def get_upcoming_networking_events():
    """Get upcoming networking events."""
    # This is a placeholder. In a real application, you would fetch from database
    return [
        {
            'id': 1,
            'title': 'Tech Industry Networking Mixer',
            'date': 'March 15, 2025',
            'description': 'Connect with professionals in the tech industry over drinks and appetizers.',
            'location': 'Tech Hub, 123 Main St, Virtual Option Available'
        },
        {
            'id': 2,
            'title': 'Women in Leadership Panel',
            'date': 'March 22, 2025',
            'description': 'Hear from successful women leaders and network with attendees afterward.',
            'location': 'Virtual'
        },
        {
            'id': 3,
            'title': 'Career Fair: Technology and Finance',
            'date': 'April 5, 2025',
            'description': 'Meet representatives from leading tech and finance companies hiring now.',
            'location': 'Downtown Convention Center, 555 Business Ave'
        }
    ]

def get_networking_events():
    """Get all networking events."""
    # Extended version of the above function with more events
    events = get_upcoming_networking_events()
    events.extend([
        {
            'id': 4,
            'title': 'Startup Founders Meetup',
            'date': 'April 12, 2025',
            'description': 'Connect with other startup founders and entrepreneurs.',
            'location': 'Innovation Hub, 456 Enterprise St'
        },
        {
            'id': 5,
            'title': 'Industry Conference: Future of Work',
            'date': 'April 20-22, 2025',
            'description': 'Annual conference focusing on workplace trends and innovations.',
            'location': 'Grand Conference Center, With Virtual Option'
        }
    ])
    return events

def get_event_by_id(event_id):
    """Get detailed information about a specific event."""
    events = get_networking_events()
    for event in events:
        if event['id'] == event_id:
            # Add more detailed information
            event['agenda'] = [
                {'time': '9:00 AM', 'activity': 'Registration and Coffee'},
                {'time': '10:00 AM', 'activity': 'Keynote Speaker'},
                {'time': '11:30 AM', 'activity': 'Panel Discussion'},
                {'time': '1:00 PM', 'activity': 'Networking Lunch'},
                {'time': '2:30 PM', 'activity': 'Breakout Sessions'},
                {'time': '4:00 PM', 'activity': 'Open Networking'}
            ]
            event['speakers'] = [
                {'name': 'Jane Smith', 'title': 'CEO, TechInnovate'},
                {'name': 'John Doe', 'title': 'Author and Industry Expert'},
                {'name': 'Sarah Johnson', 'title': 'VP of HR, Fortune 500 Company'}
            ]
            return event
    return None

def get_connection_reminders(user_id):
    """Get follow-up reminders for connections."""
    # Placeholder function - implement based on your database model
    return [
        {
            'id': 1,
            'connection_name': 'Sarah Johnson',
            'task': 'Send thank you email after introduction meeting',
            'due_date': datetime.now().strftime('%Y-%m-%d'),
            'status': 'overdue',
            'days_overdue': 3
        },
        {
            'id': 2,
            'connection_name': 'David Chen',
            'task': 'Connect on LinkedIn with personalized message',
            'due_date': datetime.now().strftime('%Y-%m-%d'),
            'status': 'due_today',
            'days_overdue': 0
        },
        {
            'id': 3,
            'connection_name': 'Michael Brown',
            'task': 'Schedule coffee chat to discuss industry trends',
            'due_date': (datetime.now().strftime('%Y-%m-%d')),
            'status': 'upcoming',
            'days_overdue': -2
        }
    ]

def add_new_reminder(user_id, connection_id, reminder_text, due_date):
    """Add a new reminder to the database."""
    # Placeholder function - implement based on your database model
    # In a real app, you would:
    # 1. Create a new Reminder object
    # 2. Set its attributes
    # 3. Add to db.session
    # 4. Commit the session
    print(f"Added reminder: {reminder_text} for connection {connection_id} due on {due_date}")
    return True

def get_connection_interactions(connection_id):
    """Get interaction history for a specific connection."""
    # Placeholder function - implement based on your database model
    return [
        {
            'id': 1,
            'type': 'Email',
            'date': '2025-02-15',
            'notes': 'Sent introduction email'
        },
        {
            'id': 2,
            'type': 'Meeting',
            'date': '2025-02-28',
            'notes': 'Virtual coffee chat to discuss industry trends'
        },
        {
            'id': 3,
            'type': 'LinkedIn',
            'date': '2025-03-05',
            'notes': 'Connected on LinkedIn and exchanged messages'
        }
    ]

def add_new_interaction(connection_id, interaction_type, notes, date):
    """Record a new interaction with a connection."""
    # Placeholder function - implement based on your database model
    # In a real app, you would:
    # 1. Create a new Interaction object
    # 2. Set its attributes
    # 3. Add to db.session
    # 4. Commit the session
    print(f"Added {interaction_type} interaction on {date} for connection {connection_id}: {notes}")
    return True

def get_networking_tips():
    """Get networking tips and best practices."""
    return [
        {
            'title': 'Perfect Your Elevator Pitch',
            'description': 'Craft a concise, compelling introduction about who you are and what you\'re looking for professionally.'
        },
        {
            'title': 'Follow Up Promptly',
            'description': 'Send a personalized follow-up message within 24-48 hours of meeting someone new.'
        },
        {
            'title': 'Offer Value First',
            'description': 'Look for ways to help your connections before asking for favors. Share relevant articles, make introductions, or offer your expertise.'
        },
        {
            'title': 'Be Genuinely Curious',
            'description': 'Ask thoughtful questions about others\' work and interests. People appreciate authentic engagement.'
        },
        {
            'title': 'Maintain Regular Contact',
            'description': 'Set reminders to check in with valuable connections every few months, not just when you need something.'
        }
    ]

def get_networking_resources():
    """Get external networking resources and tools."""
    return [
        {
            'title': 'LinkedIn Learning: Networking Strategies',
            'description': 'Online course covering networking fundamentals and advanced techniques.',
            'url': 'https://www.linkedin.com/learning'
        },
        {
            'title': 'Meetup',
            'description': 'Find local professional and industry-specific networking groups.',
            'url': 'https://www.meetup.com'
        },
        {
            'title': 'Professional Association Directories',
            'description': 'Directories of professional associations by industry for finding networking opportunities.',
            'url': '#'
        },
        {
            'title': 'Networking for Introverts (Book)',
            'description': 'Guide for building professional relationships for those who find networking challenging.',
            'url': '#'
        }
    ]

def get_networking_templates():
    """Get templates for networking communications."""
    return [
        {
            'title': 'Initial Outreach Email',
            'description': 'Template for contacting someone you want to connect with professionally.',
            'content': '''
                Subject: [Common Connection] Introduction / [Event] Follow-up
                
                Dear [Name],
                
                [If you have a mutual connection]: I hope this email finds you well. [Mutual connection] suggested I reach out to you regarding [specific reason].
                
                [If you met at an event]: It was a pleasure meeting you at [event name] yesterday. I enjoyed our conversation about [specific topic discussed].
                
                [Brief introduction about yourself relevant to them]
                
                [Request - be specific about what you're looking for]
                
                [Suggest a specific date/time for a call or meeting]
                
                Thank you for your time. I look forward to hearing from you.
                
                Best regards,
                [Your Name]
                [Your Contact Information]
            '''
        },
        {
            'title': 'Thank You Follow-up',
            'description': 'Template for sending thanks after a meeting or helpful interaction.',
            'content': '''
                Subject: Thank you for your time and insights
                
                Dear [Name],
                
                Thank you for taking the time to [meet with me/speak with me/share your insights] yesterday. I greatly appreciated your perspective on [specific topic or advice they provided].
                
                [Specific value you got from the conversation]
                
                [Any follow-up actions you're taking based on their advice]
                
                [Optional: Offer something helpful to them]
                
                I look forward to staying in touch and would be happy to update you on [relevant progress].
                
                Thank you again for your generosity.
                
                Best regards,
                [Your Name]
            '''
        },
        {
            'title': 'Connection Request on LinkedIn',
            'description': 'Template for sending personalized LinkedIn connection requests.',
            'content': '''
                Hi [Name],
                
                [Context of how you know them or why you're reaching out]
                
                [Why you want to connect - be specific and authentic]
                
                I'd be delighted to add you to my professional network.
                
                Best regards,
                [Your Name]
            '''
        }
    ]
