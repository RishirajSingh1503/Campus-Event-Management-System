from app import db
from datetime import datetime

class Attendance(db.Model):
    __tablename__ = 'attendances'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    check_in_time = db.Column(db.DateTime, default=datetime.utcnow)
    check_out_time = db.Column(db.DateTime)
    verification_method = db.Column(db.String(20), default='qr_code')  # 'qr_code', 'manual', 'gps'
    verified_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    __table_args__ = (db.UniqueConstraint('user_id', 'event_id', name='_user_event_attendance_uc'),)
    
    def __repr__(self):
        return f'<Attendance {self.id}: User {self.user_id} at Event {self.event_id}>'
    
    def check_out(self):
        self.check_out_time = datetime.utcnow()
        db.session.commit()
    
    def get_duration(self):
        if not self.check_out_time:
            return None
        return (self.check_out_time - self.check_in_time).total_seconds() / 60  # Duration in minutes