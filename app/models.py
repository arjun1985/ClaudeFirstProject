"""Database models"""
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db


class Parent(UserMixin, db.Model):
    """Parent/Guardian user model"""

    __tablename__ = 'parents'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(256), nullable=True)  # Nullable for OAuth users

    # OAuth fields
    oauth_provider = db.Column(db.String(50), nullable=True)  # 'google', 'email', etc.
    oauth_id = db.Column(db.String(256), nullable=True)  # Provider's user ID
    profile_picture = db.Column(db.String(500), nullable=True)  # OAuth profile picture URL

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    children = db.relationship('Child', backref='parent', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check password against hash"""
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<Parent {self.email}>'


class Child(db.Model):
    """Child profile model"""

    __tablename__ = 'children'

    id = db.Column(db.Integer, primary_key=True)
    parent_id = db.Column(db.Integer, db.ForeignKey('parents.id'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    avatar_choice = db.Column(db.String(50), default='bear')  # bear, cat, dog, rabbit, elephant, lion

    # Progress tracking
    current_level = db.Column(db.Integer, default=1)  # Current number they're working on (1-100)
    total_stars = db.Column(db.Integer, default=0)
    total_time_seconds = db.Column(db.Integer, default=0)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_played = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    progress = db.relationship('Progress', backref='child', lazy='dynamic', cascade='all, delete-orphan')
    game_sessions = db.relationship('GameSession', backref='child', lazy='dynamic', cascade='all, delete-orphan')

    def get_mastered_count(self):
        """Get count of mastered numbers"""
        return Progress.query.filter_by(child_id=self.id, mastered=True).count()

    def get_completion_percentage(self):
        """Get overall completion percentage"""
        mastered = self.get_mastered_count()
        return int((mastered / 100) * 100)

    def __repr__(self):
        return f'<Child {self.name}>'


class Progress(db.Model):
    """Individual number progress tracking"""

    __tablename__ = 'progress'

    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('children.id'), nullable=False, index=True)
    number = db.Column(db.Integer, nullable=False)  # 1-100

    # Progress metrics
    mastered = db.Column(db.Boolean, default=False)
    attempts = db.Column(db.Integer, default=0)
    correct_attempts = db.Column(db.Integer, default=0)
    stars_earned = db.Column(db.Integer, default=0)  # 0-3 stars

    # Timestamps
    first_attempted = db.Column(db.DateTime, default=datetime.utcnow)
    last_practiced = db.Column(db.DateTime, default=datetime.utcnow)
    mastered_at = db.Column(db.DateTime, nullable=True)

    # Composite unique constraint
    __table_args__ = (
        db.UniqueConstraint('child_id', 'number', name='unique_child_number'),
    )

    def get_accuracy(self):
        """Calculate accuracy percentage"""
        if self.attempts == 0:
            return 0
        return int((self.correct_attempts / self.attempts) * 100)

    def update_mastery(self):
        """Check if number should be marked as mastered"""
        # Mastery criteria: 3 stars OR 90%+ accuracy with 3+ attempts
        if self.stars_earned >= 3 or (self.get_accuracy() >= 90 and self.attempts >= 3):
            if not self.mastered:
                self.mastered = True
                self.mastered_at = datetime.utcnow()
            return True
        return False

    def __repr__(self):
        return f'<Progress child_id={self.child_id} number={self.number}>'


class GameSession(db.Model):
    """Game session tracking"""

    __tablename__ = 'game_sessions'

    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('children.id'), nullable=False, index=True)

    # Session details
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime, nullable=True)
    duration_seconds = db.Column(db.Integer, default=0)

    # Performance metrics
    numbers_attempted = db.Column(db.Text, default='[]')  # JSON array of numbers
    numbers_completed = db.Column(db.Text, default='[]')  # JSON array of successfully completed numbers
    total_attempts = db.Column(db.Integer, default=0)
    correct_attempts = db.Column(db.Integer, default=0)
    stars_earned = db.Column(db.Integer, default=0)

    def get_accuracy(self):
        """Calculate session accuracy percentage"""
        if self.total_attempts == 0:
            return 0
        return int((self.correct_attempts / self.total_attempts) * 100)

    def get_duration_minutes(self):
        """Get session duration in minutes"""
        return round(self.duration_seconds / 60, 1)

    def __repr__(self):
        return f'<GameSession child_id={self.child_id} started={self.started_at}>'
