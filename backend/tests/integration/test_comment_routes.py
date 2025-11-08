"""
Integration tests for comment API routes.

Tests the full request-response cycle including routing,
validation, business logic, and database interactions.
"""
import json
import pytest
from app.models.comment import Comment
from app import db


class TestCommentRoutes:
    """Test suite for comment API endpoints."""
    
    # ============ CREATE COMMENT TESTS ============
    
    def test_create_comment_success(self, client, sample_task):
        """Test successful comment creation via API."""
        payload = {
            'content': 'This is a test comment'
        }
        
        response = client.post(
            f'/api/tasks/{sample_task.id}/comments',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'comment' in data
        assert data['comment']['content'] == payload['content']
        assert data['comment']['task_id'] == sample_task.id
        assert 'id' in data['comment']
        assert 'created_at' in data['comment']
        assert 'updated_at' in data['comment']
    
    def test_create_comment_nonexistent_task(self, client):
        """Test creating comment for non-existent task."""
        payload = {
            'content': 'Test comment'
        }
        
        response = client.post(
            '/api/tasks/99999/comments',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'not found' in data['message'].lower()
    
    def test_create_comment_missing_content(self, client, sample_task):
        """Test creating comment without content."""
        payload = {}
        
        response = client.post(
            f'/api/tasks/{sample_task.id}/comments',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error'] == 'Validation error'
    
    def test_create_comment_empty_content(self, client, sample_task):
        """Test creating comment with empty string."""
        payload = {
            'content': ''
        }
        
        response = client.post(
            f'/api/tasks/{sample_task.id}/comments',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_create_comment_whitespace_only(self, client, sample_task):
        """Test creating comment with only whitespace."""
        payload = {
            'content': '   '
        }
        
        response = client.post(
            f'/api/tasks/{sample_task.id}/comments',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_create_comment_exceeds_max_length(self, client, sample_task):
        """Test creating comment exceeding maximum length."""
        payload = {
            'content': 'x' * 5001  # Exceeds 5000 char limit
        }
        
        response = client.post(
            f'/api/tasks/{sample_task.id}/comments',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_create_comment_invalid_json(self, client, sample_task):
        """Test creating comment with invalid JSON."""
        response = client.post(
            f'/api/tasks/{sample_task.id}/comments',
            data='invalid json',
            content_type='application/json'
        )
        
        assert response.status_code in [400, 500]
    
    # ============ GET COMMENTS TESTS ============
    
    def test_get_task_comments_success(self, client, sample_task, sample_comments):
        """Test retrieving all comments for a task."""
        response = client.get(f'/api/tasks/{sample_task.id}/comments')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'comments' in data
        assert 'total' in data
        assert data['total'] == len(sample_comments)
        assert len(data['comments']) == len(sample_comments)
    
    def test_get_task_comments_empty(self, client, sample_task):
        """Test retrieving comments for task with no comments."""
        response = client.get(f'/api/tasks/{sample_task.id}/comments')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['comments'] == []
        assert data['total'] == 0
    
    def test_get_task_comments_nonexistent_task(self, client):
        """Test retrieving comments for non-existent task."""
        response = client.get('/api/tasks/99999/comments')
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_get_comment_by_id_success(self, client, sample_comment):
        """Test retrieving specific comment by ID."""
        response = client.get(f'/api/comments/{sample_comment.id}')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'comment' in data
        assert data['comment']['id'] == sample_comment.id
        assert data['comment']['content'] == sample_comment.content
    
    def test_get_comment_by_id_not_found(self, client):
        """Test retrieving non-existent comment."""
        response = client.get('/api/comments/99999')
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    # ============ UPDATE COMMENT TESTS ============
    
    def test_update_comment_success(self, client, sample_comment):
        """Test successful comment update."""
        payload = {
            'content': 'Updated comment content'
        }
        
        response = client.put(
            f'/api/comments/{sample_comment.id}',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'comment' in data
        assert data['comment']['content'] == payload['content']
        assert data['comment']['id'] == sample_comment.id
    
    def test_update_comment_not_found(self, client):
        """Test updating non-existent comment."""
        payload = {
            'content': 'Updated content'
        }
        
        response = client.put(
            '/api/comments/99999',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_update_comment_missing_content(self, client, sample_comment):
        """Test updating comment without content."""
        payload = {}
        
        response = client.put(
            f'/api/comments/{sample_comment.id}',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_update_comment_empty_content(self, client, sample_comment):
        """Test updating comment with empty string."""
        payload = {
            'content': ''
        }
        
        response = client.put(
            f'/api/comments/{sample_comment.id}',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_update_comment_whitespace_only(self, client, sample_comment):
        """Test updating comment with only whitespace."""
        payload = {
            'content': '   '
        }
        
        response = client.put(
            f'/api/comments/{sample_comment.id}',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    # ============ DELETE COMMENT TESTS ============
    
    def test_delete_comment_success(self, client, sample_comment):
        """Test successful comment deletion."""
        response = client.delete(f'/api/comments/{sample_comment.id}')
        
        assert response.status_code == 204
        assert response.data == b''
        
        # Verify comment is deleted
        verify_response = client.get(f'/api/comments/{sample_comment.id}')
        assert verify_response.status_code == 404
    
    def test_delete_comment_not_found(self, client):
        """Test deleting non-existent comment."""
        response = client.delete('/api/comments/99999')
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_delete_comment_removes_from_database(self, client, sample_comment, app):
        """Test that deleted comment is removed from database."""
        comment_id = sample_comment.id
        
        response = client.delete(f'/api/comments/{comment_id}')
        assert response.status_code == 204
        
        # Verify in database
        with app.app_context():
            comment = db.session.get(Comment, comment_id)
            assert comment is None
    
    # ============ EDGE CASES & SECURITY TESTS ============
    
    def test_create_multiple_comments_same_task(self, client, sample_task):
        """Test creating multiple comments for the same task."""
        comments_to_create = 3
        
        for i in range(comments_to_create):
            payload = {'content': f'Comment {i+1}'}
            response = client.post(
                f'/api/tasks/{sample_task.id}/comments',
                data=json.dumps(payload),
                content_type='application/json'
            )
            assert response.status_code == 201
        
        # Verify all comments exist
        response = client.get(f'/api/tasks/{sample_task.id}/comments')
        data = json.loads(response.data)
        assert data['total'] == comments_to_create
    
    def test_comment_maintains_task_relationship(self, client, sample_tasks):
        """Test that comments maintain correct task relationships."""
        task1, task2 = sample_tasks[0], sample_tasks[1]
        
        # Create comment for task1
        response1 = client.post(
            f'/api/tasks/{task1.id}/comments',
            data=json.dumps({'content': 'Comment for task 1'}),
            content_type='application/json'
        )
        assert response1.status_code == 201
        
        # Create comment for task2
        response2 = client.post(
            f'/api/tasks/{task2.id}/comments',
            data=json.dumps({'content': 'Comment for task 2'}),
            content_type='application/json'
        )
        assert response2.status_code == 201
        
        # Verify task1 has only its comment
        response = client.get(f'/api/tasks/{task1.id}/comments')
        data = json.loads(response.data)
        assert data['total'] == 1
        assert data['comments'][0]['task_id'] == task1.id
        
        # Verify task2 has only its comment
        response = client.get(f'/api/tasks/{task2.id}/comments')
        data = json.loads(response.data)
        assert data['total'] == 1
        assert data['comments'][0]['task_id'] == task2.id