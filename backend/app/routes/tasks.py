"""
RESTful API routes for task management.

Implements CRUD operations for tasks following REST principles.
"""
from flask import Blueprint, request, jsonify
from werkzeug.exceptions import NotFound, BadRequest
from app import db
from app.models.task import Task
import logging

logger = logging.getLogger(__name__)

tasks_bp = Blueprint('tasks', __name__, url_prefix='/api')


@tasks_bp.route('/tasks', methods=['GET'])
def get_tasks():
    """
    Get all tasks.
    
    Returns:
        200: List of all tasks
        500: Server error
    """
    try:
        tasks = Task.query.order_by(Task.created_at.desc()).all()
        
        return jsonify({
            'tasks': [task.to_dict() for task in tasks],
            'total': len(tasks)
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving tasks: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'message': 'Failed to retrieve tasks'
        }), 500


@tasks_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """
    Get a specific task by ID.
    
    Args:
        task_id: ID of the task
        
    Returns:
        200: Task details
        404: Task not found
        500: Server error
    """
    try:
        task = Task.query.get(task_id)
        if not task:
            return jsonify({
                'error': 'Not found',
                'message': f'Task with id {task_id} not found'
            }), 404
        
        return jsonify({
            'task': task.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving task {task_id}: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'message': 'Failed to retrieve task'
        }), 500


@tasks_bp.route('/tasks', methods=['POST'])
def create_task():
    """
    Create a new task.
    
    Request Body:
        {
            "title": "Task title",
            "description": "Task description (optional)",
            "status": "pending|in_progress|completed (optional)"
        }
        
    Returns:
        201: Task created successfully
        400: Validation error
        500: Server error
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            return jsonify({
                'error': 'Bad request',
                'message': 'Request body is required'
            }), 400
        
        if not data.get('title'):
            return jsonify({
                'error': 'Validation error',
                'message': 'Title is required'
            }), 400
        
        if len(data.get('title', '')) > 200:
            return jsonify({
                'error': 'Validation error',
                'message': 'Title must be 200 characters or less'
            }), 400
        
        # Create task
        task = Task(
            title=data['title'].strip(),
            description=data.get('description', '').strip(),
            status=data.get('status', 'pending')
        )
        
        db.session.add(task)
        db.session.commit()
        
        logger.info(f"Created task {task.id}")
        
        return jsonify({
            'message': 'Task created successfully',
            'task': task.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating task: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'message': 'Failed to create task'
        }), 500


@tasks_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """
    Update an existing task.
    
    Args:
        task_id: ID of the task to update
        
    Request Body:
        {
            "title": "Updated title (optional)",
            "description": "Updated description (optional)",
            "status": "pending|in_progress|completed (optional)"
        }
        
    Returns:
        200: Task updated successfully
        400: Validation error
        404: Task not found
        500: Server error
    """
    try:
        task = Task.query.get(task_id)
        if not task:
            return jsonify({
                'error': 'Not found',
                'message': f'Task with id {task_id} not found'
            }), 404
        
        data = request.get_json()
        if not data:
            return jsonify({
                'error': 'Bad request',
                'message': 'Request body is required'
            }), 400
        
        # Update fields if provided
        if 'title' in data:
            if not data['title'] or not data['title'].strip():
                return jsonify({
                    'error': 'Validation error',
                    'message': 'Title cannot be empty'
                }), 400
            if len(data['title']) > 200:
                return jsonify({
                    'error': 'Validation error',
                    'message': 'Title must be 200 characters or less'
                }), 400
            task.title = data['title'].strip()
        
        if 'description' in data:
            task.description = data['description'].strip()
        
        if 'status' in data:
            valid_statuses = ['pending', 'in_progress', 'completed']
            if data['status'] not in valid_statuses:
                return jsonify({
                    'error': 'Validation error',
                    'message': f'Status must be one of: {", ".join(valid_statuses)}'
                }), 400
            task.status = data['status']
        
        db.session.commit()
        
        logger.info(f"Updated task {task_id}")
        
        return jsonify({
            'message': 'Task updated successfully',
            'task': task.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating task {task_id}: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'message': 'Failed to update task'
        }), 500


@tasks_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """
    Delete a task by ID.
    
    Args:
        task_id: ID of the task to delete
        
    Returns:
        204: Task deleted successfully
        404: Task not found
        500: Server error
    """
    try:
        task = Task.query.get(task_id)
        if not task:
            return jsonify({
                'error': 'Not found',
                'message': f'Task with id {task_id} not found'
            }), 404
        
        db.session.delete(task)
        db.session.commit()
        
        logger.info(f"Deleted task {task_id}")
        
        # 204 No Content - successful deletion
        return '', 204
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting task {task_id}: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'message': 'Failed to delete task'
        }), 500


@tasks_bp.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors."""
    return jsonify({
        'error': 'Not found',
        'message': 'The requested resource was not found'
    }), 404


@tasks_bp.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500