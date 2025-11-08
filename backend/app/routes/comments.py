"""
RESTful API routes for comment management.
Implements CRUD operations following REST principles with proper
HTTP status codes and error handling.
"""
from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from werkzeug.exceptions import NotFound, BadRequest
from app.services.comment_service import CommentService
from app.schemas.comment_schema import (
    comment_create_schema,
    comment_update_schema,
    comment_response_schema
)
import logging

logger = logging.getLogger(__name__)

# ✅ Keep url_prefix clean (no trailing slash)
comments_bp = Blueprint('comments', __name__, url_prefix='/api')

@comments_bp.route('/tasks/<int:task_id>/comments', methods=['POST'])
def create_comment(task_id):
    """Create a new comment for a task."""
    try:
        data = comment_create_schema.load(request.get_json())
        comment = CommentService.create_comment(task_id=task_id, content=data['content'])
        return jsonify({
            'message': 'Comment created successfully',
            'comment': comment_response_schema.dump(comment)
        }), 201
    except ValidationError as e:
        logger.warning(f"Validation error creating comment: {e.messages}")
        return jsonify({'error': 'Validation error', 'details': e.messages}), 400
    except NotFound as e:
        return jsonify({'error': 'Not found', 'message': str(e)}), 404
    except BadRequest as e:
        return jsonify({'error': 'Bad request', 'message': str(e)}), 400
    except Exception as e:
        logger.error(f"Unexpected error creating comment: {str(e)}")
        return jsonify({'error': 'Internal server error', 'message': 'An unexpected error occurred'}), 500


@comments_bp.route('/tasks/<int:task_id>/comments', methods=['GET'])
def get_task_comments(task_id):
    """Retrieve all comments for a specific task."""
    try:
        comments = CommentService.get_comments_by_task(task_id)
        return jsonify({
            'comments': comment_response_schema.dump(comments, many=True),
            'total': len(comments)
        }), 200
    except NotFound as e:
        return jsonify({'error': 'Not found', 'message': str(e)}), 404
    except Exception as e:
        logger.error(f"Unexpected error retrieving comments: {str(e)}")
        return jsonify({'error': 'Internal server error', 'message': 'An unexpected error occurred'}), 500


@comments_bp.route('/comments/<int:comment_id>', methods=['GET'])
def get_comment(comment_id):
    """Retrieve a specific comment by ID."""
    try:
        comment = CommentService.get_comment_by_id(comment_id)
        return jsonify({'comment': comment_response_schema.dump(comment)}), 200
    except NotFound as e:
        return jsonify({'error': 'Not found', 'message': str(e)}), 404
    except Exception as e:
        logger.error(f"Unexpected error retrieving comment: {str(e)}")
        return jsonify({'error': 'Internal server error', 'message': 'An unexpected error occurred'}), 500


@comments_bp.route('/comments/<int:comment_id>', methods=['PUT'])
def update_comment(comment_id):
    """Update an existing comment."""
    try:
        data = comment_update_schema.load(request.get_json())
        comment = CommentService.update_comment(comment_id=comment_id, content=data['content'])
        return jsonify({
            'message': 'Comment updated successfully',
            'comment': comment_response_schema.dump(comment)
        }), 200
    except ValidationError as e:
        logger.warning(f"Validation error updating comment: {e.messages}")
        return jsonify({'error': 'Validation error', 'details': e.messages}), 400
    except NotFound as e:
        return jsonify({'error': 'Not found', 'message': str(e)}), 404
    except BadRequest as e:
        return jsonify({'error': 'Bad request', 'message': str(e)}), 400
    except Exception as e:
        logger.error(f"Unexpected error updating comment: {str(e)}")
        return jsonify({'error': 'Internal server error', 'message': 'An unexpected error occurred'}), 500


@comments_bp.route('/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    """Delete a comment by ID."""
    try:
        CommentService.delete_comment(comment_id)
        return '', 204
    except NotFound as e:
        return jsonify({'error': 'Not found', 'message': str(e)}), 404
    except BadRequest as e:
        return jsonify({'error': 'Bad request', 'message': str(e)}), 400
    except Exception as e:
        logger.error(f"Unexpected error deleting comment: {str(e)}")
        return jsonify({'error': 'Internal server error', 'message': 'An unexpected error occurred'}), 500


@comments_bp.errorhandler(404)
def not_found_error(error):
    return jsonify({'error': 'Not found', 'message': 'The requested resource was not found'}), 404


@comments_bp.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error', 'message': 'An unexpected error occurred'}), 500
