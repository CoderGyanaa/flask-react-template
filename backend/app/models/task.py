"""
Task model for task management system.
"""
from datetime import datetime
from typing import Dict, Any
from app import db


class Task(db.Model):
    """Task model for storing tasks."""
    
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    status = db.Column(db.String(50), default='pending')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self) -> str:
        """String representation of Task object."""
        return f'<Task {self.id}: {self.title}>'
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert task object to dictionary representation.
        
        Returns:
            Dictionary containing task data
        """
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }