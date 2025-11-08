"""
Unit tests for CommentService business logic.

Tests the service layer in isolation, verifying business rules
and error handling without testing routes.
"""
import pytest
from werkzeug.exceptions import NotFound, BadRequest
from app.services.comment_service import CommentService
from app.models.comment import Comment
from app import db


class TestCommentService:
    """Test suite for CommentService."""
    
    def test_create_comment_success(self, app, sample_task):
        """Test successful comment creation."""
        content = "This is a test comment"
        
        comment = CommentService.create_comment(
            task_id=sample_task.id,
            content=content
        )
        
        assert comment is not None
        assert comment.id is not None
        assert comment.content == content
        assert comment.task_id == sample_task.id
        assert comment.created_at is not None
        assert comment.updated_at is not None
    
    def test_create_comment_nonexistent_task(self, app):
        """Test comment creation for non-existent task."""
        with pytest.raises(NotFound) as exc_info:
            CommentService.create_comment(
                task_id=99999,
                content="Test comment"
            )
        
        assert "not found" in str(exc_info.value).lower()
    
    def test_create_comment_strips_whitespace(self, app, sample_task):
        """Test that comment content is stripped of leading/trailing whitespace."""
        content = "  Test comment with spaces  "
        
        comment = CommentService.create_comment(
            task_id=sample_task.id,
            content=content
        )
        
        assert comment.content == content.strip()
        assert not comment.content.startswith(" ")
        assert not comment.content.endswith(" ")
    
    def test_get_comment_by_id_success(self, app, sample_comment):
        """Test retrieving comment by ID."""
        comment = CommentService.get_comment_by_id(sample_comment.id)
        
        assert comment is not None
        assert comment.id == sample_comment.id
        assert comment.content == sample_comment.content
        assert comment.task_id == sample_comment.task_id
    
    def test_get_comment_by_id_not_found(self, app):
        """Test retrieving non-existent comment."""
        with pytest.raises(NotFound) as exc_info:
            CommentService.get_comment_by_id(99999)
        
        assert "not found" in str(exc_info.value).lower()
    
    def test_get_comments_by_task_success(self, app, sample_task, sample_comments):
        """Test retrieving all comments for a task."""
        comments = CommentService.get_comments_by_task(sample_task.id)
        
        assert len(comments) == len(sample_comments)
        assert all(c.task_id == sample_task.id for c in comments)
    
    def test_get_comments_by_task_empty(self, app, sample_task):
        """Test retrieving comments for task with no comments."""
        comments = CommentService.get_comments_by_task(sample_task.id)
        
        assert comments == []
        assert len(comments) == 0
    
    def test_get_comments_by_task_ordered_by_created_at(self, app, sample_task):
        """Test that comments are returned in descending order by created_at."""
        # Create comments with slight delays
        comment1 = Comment(content="First", task_id=sample_task.id)
        db.session.add(comment1)
        db.session.commit()
        
        comment2 = Comment(content="Second", task_id=sample_task.id)
        db.session.add(comment2)
        db.session.commit()
        
        comment3 = Comment(content="Third", task_id=sample_task.id)
        db.session.add(comment3)
        db.session.commit()
        
        comments = CommentService.get_comments_by_task(sample_task.id)
        
        # Most recent should be first
        assert comments[0].id == comment3.id
        assert comments[1].id == comment2.id
        assert comments[2].id == comment1.id
    
    def test_get_comments_by_task_nonexistent_task(self, app):
        """Test retrieving comments for non-existent task."""
        with pytest.raises(NotFound) as exc_info:
            CommentService.get_comments_by_task(99999)
        
        assert "not found" in str(exc_info.value).lower()
    
    def test_update_comment_success(self, app, sample_comment):
        """Test successful comment update."""
        new_content = "Updated comment content"
        
        updated_comment = CommentService.update_comment(
            comment_id=sample_comment.id,
            content=new_content
        )
        
        assert updated_comment.id == sample_comment.id
        assert updated_comment.content == new_content
        assert updated_comment.updated_at > updated_comment.created_at
    
    def test_update_comment_strips_whitespace(self, app, sample_comment):
        """Test that updated content is stripped of whitespace."""
        new_content = "  Updated with spaces  "
        
        updated_comment = CommentService.update_comment(
            comment_id=sample_comment.id,
            content=new_content
        )
        
        assert updated_comment.content == new_content.strip()
    
    def test_update_comment_not_found(self, app):
        """Test updating non-existent comment."""
        with pytest.raises(NotFound) as exc_info:
            CommentService.update_comment(
                comment_id=99999,
                content="Updated content"
            )
        
        assert "not found" in str(exc_info.value).lower()
    
    def test_delete_comment_success(self, app, sample_comment):
        """Test successful comment deletion."""
        comment_id = sample_comment.id
        
        CommentService.delete_comment(comment_id)
        
        # Verify comment is deleted
        with pytest.raises(NotFound):
            CommentService.get_comment_by_id(comment_id)
    
    def test_delete_comment_not_found(self, app):
        """Test deleting non-existent comment."""
        with pytest.raises(NotFound) as exc_info:
            CommentService.delete_comment(99999)
        
        assert "not found" in str(exc_info.value).lower()
    
    def test_get_comment_count_by_task(self, app, sample_task, sample_comments):
        """Test counting comments for a task."""
        count = CommentService.get_comment_count_by_task(sample_task.id)
        
        assert count == len(sample_comments)
    
    def test_get_comment_count_by_task_zero(self, app, sample_task):
        """Test counting comments for task with no comments."""
        count = CommentService.get_comment_count_by_task(sample_task.id)
        
        assert count == 0
    
    def test_comment_persists_after_creation(self, app, sample_task):
        """Test that created comment persists in database."""
        content = "Persistent comment"
        
        comment = CommentService.create_comment(
            task_id=sample_task.id,
            content=content
        )
        
        # Retrieve from database
        retrieved = db.session.get(Comment, comment.id)

        
        assert retrieved is not None
        assert retrieved.content == content
        assert retrieved.task_id == sample_task.id