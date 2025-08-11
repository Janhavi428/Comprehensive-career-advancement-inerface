from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .user import User
from .assessment import Assessment
from .course import Course
from .job import Job, Application
from .network import Connection
