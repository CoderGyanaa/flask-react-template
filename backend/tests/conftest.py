"""
Pytest configuration and shared fixtures.

Provides reusable test fixtures for database setup, client creation,
and sample data generation.
"""
import pytest
from app import create_app, db
from app.models.task import Task
from app.models.comment import Comment
from config import TestConfig


@pytest.fixture(scope='function')
def app():
    """
    Create and configure a new app instance for each test.
    
    Yields:
        Flask application instance with test configuration
    """
    app = create_app(TestConfig)
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope='function')
def client(app):
    """
    Create a test client for the app.
    
    Args:
        app: Flask application instance
        
    Yields:
        Flask test client
    """
    return app.test_client()


@pytest.fixture(scope='function')
def runner(app):
    """
    Create a test CLI runner.
    
    Args:
        app: Flask application instance
        
    Yields:
        Flask CLI test runner
    """
    return app.test_cli_runner()


@pytest.fixture(scope='function')
def sample_task(app):
    """
    Create a sample task for testing.
    
    Args:
        app: Flask application instance
        
    Returns:
        Task instance
    """
    task = Task(
        title='Sample Task',
        description='This is a sample task for testing'
    )
    db.session.add(task)
    db.session.commit()
    return task


@pytest.fixture(scope='function')
def sample_tasks(app):
    """
    Create multiple sample tasks for testing.
    
    Args:
        app: Flask application instance
        
    Returns:
        List of Task instances
    """
    tasks = [
        Task(title='Task 1', description='Description 1'),
        Task(title='Task 2', description='Description 2'),
        Task(title='Task 3', description='Description 3')
    ]
    db.session.add_all(tasks)
    db.session.commit()
    return tasks


@pytest.fixture(scope='function')
def sample_comment(app, sample_task):
    """
    Create a sample comment for testing.
    
    Args:
        app: Flask application instance
        sample_task: Task instance to comment on
        
    Returns:
        Comment instance
    """
    comment = Comment(
        content='This is a sample comment',
        task_id=sample_task.id
    )
    db.session.add(comment)
    db.session.commit()
    return comment


@pytest.fixture(scope='function')
def sample_comments(app, sample_task):
    """
    Create multiple sample comments for testing.
    
    Args:
        app: Flask application instance
        sample_task: Task instance to comment on
        
    Returns:
        List of Comment instances
    """
    comments = [
        Comment(content='First comment', task_id=sample_task.id),
        Comment(content='Second comment', task_id=sample_task.id),
        Comment(content='Third comment', task_id=sample_task.id)
    ]
    db.session.add_all(comments)
    db.session.commit()
    return comments


@pytest.fixture(scope='function')
def auth_headers():
    """
    Create authentication headers for testing.
    Note: Modify this when authentication is implemented.
    
    Returns:
        Dictionary of headers
    """
    return {
        'Content-Type': 'application/json'
    }