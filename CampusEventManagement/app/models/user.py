from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(120), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    first_name = db.Column(db.String(64))
    last_name = db.Column(db.String(64))
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'))
    role = db.Column(db.String(20), default='student')  # 'student', 'staff', 'admin'
    is_admin = db.Column(db.Boolean, default=False)
    is_staff = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    registrations = db.relationship('Registration', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    attendances = db.relationship('Attendance', backref='user', lazy='dynamic', cascade='all, delete-orphan', foreign_keys='Attendance.user_id')
    verified_attendances = db.relationship('Attendance', backref='verifier', lazy='dynamic', foreign_keys='Attendance.verified_by')
    feedbacks = db.relationship('Feedback', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin_user(self):
        return self.is_admin or self.role == 'admin'
    
    def is_staff_user(self):
        return self.is_staff or self.role == 'staff' or self.role == 'admin'
    
    def get_full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    # For reporting - get participation stats
    def get_participation_count(self):
        return self.attendances.count()
    
    # For reporting - get average feedback score
    def get_average_feedback_score(self):
        feedbacks = self.feedbacks.all()
        if not feedbacks:
            return 0
        return sum(f.rating for f in feedbacks) / len(feedbacks)


@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id))