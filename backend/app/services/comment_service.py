"""
Service layer for comment-related business logic.

Handles comment CRUD operations with proper error handling and
database transaction management.
"""
from typing import List
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import NotFound, BadRequest
from app import db
from app.models.comment import Comment
from app.models.task import Task
import logging

logger = logging.getLogger(__name__)


class CommentService:
    """Service class for managing comment operations."""

    @staticmethod
    def create_comment(task_id: int, content: str) -> Comment:
        """
        Create a new comment for a task.
        """
        try:
            # Verify task exists (modern SQLAlchemy 2.x way)
            task = db.session.get(Task, task_id)
            if not task:
                logger.warning(f"Attempted to comment on non-existent task: {task_id}")
                raise NotFound(f"Task with id {task_id} not found")

            # Create comment
            comment = Comment(
                content=content.strip(),
                task_id=task_id
            )

            db.session.add(comment)
            db.session.commit()

            logger.info(f"Created comment {comment.id} for task {task_id}")
            return comment

        except NotFound:
            raise
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"Database error creating comment: {str(e)}")
            raise BadRequest("Failed to create comment due to database error")
        except Exception as e:
            db.session.rollback()
            logger.error(f"Unexpected error creating comment: {str(e)}")
            raise

    @staticmethod
    def get_comment_by_id(comment_id: int) -> Comment:
        """
        Retrieve a comment by its ID.
        """
        comment = db.session.get(Comment, comment_id)
        if not comment:
            logger.warning(f"Comment not found: {comment_id}")
            raise NotFound(f"Comment with id {comment_id} not found")
        return comment

    @staticmethod
    def get_comments_by_task(task_id: int) -> List[Comment]:
        """
        Retrieve all comments for a specific task.
        """
        task = db.session.get(Task, task_id)
        if not task:
            logger.warning(f"Attempted to retrieve comments for non-existent task: {task_id}")
            raise NotFound(f"Task with id {task_id} not found")

        comments = (
            Comment.query
            .filter_by(task_id=task_id)
            .order_by(Comment.created_at.desc(), Comment.id.desc())
            .all()
        )

        logger.info(f"Retrieved {len(comments)} comments for task {task_id}")
        return comments

    @staticmethod
    def update_comment(comment_id: int, content: str) -> Comment:
        """
        Update an existing comment's content.
        """
        try:
            comment = CommentService.get_comment_by_id(comment_id)
            comment.content = content.strip()
            db.session.commit()

            logger.info(f"Updated comment {comment_id}")
            return comment

        except NotFound:
            raise
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"Database error updating comment {comment_id}: {str(e)}")
            raise BadRequest("Failed to update comment due to database error")
        except Exception as e:
            db.session.rollback()
            logger.error(f"Unexpected error updating comment {comment_id}: {str(e)}")
            raise

    @staticmethod
    def delete_comment(comment_id: int) -> None:
        """
        Delete a comment by its ID.
        """
        try:
            comment = CommentService.get_comment_by_id(comment_id)
            db.session.delete(comment)
            db.session.commit()

            logger.info(f"Deleted comment {comment_id}")

        except NotFound:
            raise
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"Database error deleting comment {comment_id}: {str(e)}")
            raise BadRequest("Failed to delete comment due to database error")
        except Exception as e:
            db.session.rollback()
            logger.error(f"Unexpected error deleting comment {comment_id}: {str(e)}")
            raise

    @staticmethod
    def get_comment_count_by_task(task_id: int) -> int:
        """
        Get the total number of comments for a task.
        """
        return Comment.query.filter_by(task_id=task_id).count()