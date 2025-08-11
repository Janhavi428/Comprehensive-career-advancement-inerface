from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Assessment(db.Model):
    """
    Model for user assessments to track skills, interests, and values assessments.
    """
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assessment_type = db.Column(db.String(50), nullable=False)
    results = db.Column(db.Text)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __init__(self, user_id, assessment_type, results=None):
        self.user_id = user_id
        self.assessment_type = assessment_type
        self.results = results

    def __repr__(self):
        return f'<Assessment {self.id}: {self.assessment_type} for user {self.user_id}>'

    def to_dict(self):
        """Convert assessment data to dictionary for easy serialization"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'assessment_type': self.assessment_type,
            'results': self.results,
            'completed_at': self.completed_at.strftime('%Y-%m-%d %H:%M:%S') if self.completed_at else None
        }

    @staticmethod
    def get_assessment_questions(assessment_type):
        """
        Return questions for a specific assessment type
        
        Parameters:
        assessment_type (str): Type of assessment ('skills', 'interests', or 'values')
        
        Returns:
        list: List of question dictionaries
        """
        # Questions for different assessment types
        questions = {
            'skills': [
                {'id': 'skill_1', 'question': 'Rate your programming skills', 'type': 'radio', 'options': ['Novice', 'Intermediate', 'Expert']},
                {'id': 'skill_2', 'question': 'Rate your communication skills', 'type': 'radio', 'options': ['Novice', 'Intermediate', 'Expert']},
                {'id': 'skill_3', 'question': 'Rate your problem-solving skills', 'type': 'radio', 'options': ['Novice', 'Intermediate', 'Expert']},
                {'id': 'skill_4', 'question': 'Rate your project management skills', 'type': 'radio', 'options': ['Novice', 'Intermediate', 'Expert']},
                {'id': 'skill_5', 'question': 'Rate your data analysis skills', 'type': 'radio', 'options': ['Novice', 'Intermediate', 'Expert']},
            ],
            'interests': [
                {'id': 'interest_1', 'question': 'How interested are you in technology?', 'type': 'radio', 'options': ['Not interested', 'Somewhat interested', 'Very interested']},
                {'id': 'interest_2', 'question': 'How interested are you in business?', 'type': 'radio', 'options': ['Not interested', 'Somewhat interested', 'Very interested']},
                {'id': 'interest_3', 'question': 'How interested are you in creative fields?', 'type': 'radio', 'options': ['Not interested', 'Somewhat interested', 'Very interested']},
                {'id': 'interest_4', 'question': 'How interested are you in healthcare?', 'type': 'radio', 'options': ['Not interested', 'Somewhat interested', 'Very interested']},
                {'id': 'interest_5', 'question': 'How interested are you in education?', 'type': 'radio', 'options': ['Not interested', 'Somewhat interested', 'Very interested']},
            ],
            'values': [
                {'id': 'value_1', 'question': 'How important is work-life balance to you?', 'type': 'radio', 'options': ['Not important', 'Somewhat important', 'Very important']},
                {'id': 'value_2', 'question': 'How important is salary to you?', 'type': 'radio', 'options': ['Not important', 'Somewhat important', 'Very important']},
                {'id': 'value_3', 'question': 'How important is job security to you?', 'type': 'radio', 'options': ['Not important', 'Somewhat important', 'Very important']},
                {'id': 'value_4', 'question': 'How important is company culture to you?', 'type': 'radio', 'options': ['Not important', 'Somewhat important', 'Very important']},
                {'id': 'value_5', 'question': 'How important is career advancement to you?', 'type': 'radio', 'options': ['Not important', 'Somewhat important', 'Very important']},
            ]
        }
        
        return questions.get(assessment_type, [])

    @staticmethod
    def get_recommendations(assessment_results, assessment_type):
        """
        Generate personalized recommendations based on assessment results
        
        Parameters:
        assessment_results (dict): Dictionary of assessment results
        assessment_type (str): Type of assessment
        
        Returns:
        dict: Recommendations dictionary
        """
        recommendations = {
            'skills': [],
            'courses': [],
            'career_paths': []
        }
        
        # Analyze results and generate recommendations
        # This is a placeholder - in a real application, this would contain
        # more sophisticated recommendation logic
        
        if assessment_type == 'skills':
            # Example recommendation logic for skills assessment
            for key, value in assessment_results.items():
                if value == 'Novice':
                    skill_name = key.replace('skill_', '').replace('_', ' ').title()
                    recommendations['skills'].append(f"Develop your {skill_name} skills")
                    recommendations['courses'].append(f"{skill_name} fundamentals course")
        
        elif assessment_type == 'interests':
            # Example recommendation logic for interests assessment
            high_interests = []
            for key, value in assessment_results.items():
                if value == 'Very interested':
                    interest = key.replace('interest_', '').replace('_', ' ').title()
                    high_interests.append(interest)
                    
            if 'Technology' in high_interests:
                recommendations['career_paths'].append("Software Developer")
                recommendations['career_paths'].append("Data Scientist")
                
            if 'Business' in high_interests:
                recommendations['career_paths'].append("Project Manager")
                recommendations['career_paths'].append("Business Analyst")
        
        return recommendations
