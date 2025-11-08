/**
 * TaskItem component for displaying individual tasks.
 * 
 * Shows task details with edit and delete actions.
 * Includes visual indicators for task status.
 */
import React, { useState } from 'react';

const TaskItem = ({ task, onEdit, onDelete, isDeleting }) => {
  const [showConfirmDelete, setShowConfirmDelete] = useState(false);

  /**
   * Get status badge styling
   */
  const getStatusBadge = (status) => {
    const statusConfig = {
      pending: { label: 'Pending', className: 'status-badge status-pending' },
      in_progress: { label: 'In Progress', className: 'status-badge status-in-progress' },
      completed: { label: 'Completed', className: 'status-badge status-completed' },
    };

    return statusConfig[status] || statusConfig.pending;
  };

  /**
   * Handle delete confirmation
   */
  const handleDeleteClick = () => {
    setShowConfirmDelete(true);
  };

  /**
   * Handle confirmed delete
   */
  const handleConfirmDelete = () => {
    onDelete(task.id);
    setShowConfirmDelete(false);
  };

  /**
   * Handle cancel delete
   */
  const handleCancelDelete = () => {
    setShowConfirmDelete(false);
  };

  /**
   * Format date for display
   */
  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    }).format(date);
  };

  const statusBadge = getStatusBadge(task.status);

  return (
    <div className="task-item">
      <div className="task-header">
        <h3 className="task-title">{task.title}</h3>
        <span className={statusBadge.className}>
          {statusBadge.label}
        </span>
      </div>

      {task.description && (
        <p className="task-description">{task.description}</p>
      )}

      <div className="task-meta">
        <small className="task-date">
          Created: {formatDate(task.created_at)}
        </small>
        {task.updated_at && task.updated_at !== task.created_at && (
          <small className="task-date">
            Updated: {formatDate(task.updated_at)}
          </small>
        )}
      </div>

      <div className="task-actions">
        <button
          onClick={() => onEdit(task)}
          className="btn btn-small btn-edit"
          disabled={isDeleting}
        >
          Edit
        </button>
        <button
          onClick={handleDeleteClick}
          className="btn btn-small btn-delete"
          disabled={isDeleting}
        >
          {isDeleting ? 'Deleting...' : 'Delete'}
        </button>
      </div>

      {showConfirmDelete && (
        <div className="confirm-dialog">
          <div className="confirm-content">
            <p>Are you sure you want to delete this task?</p>
            <div className="confirm-actions">
              <button
                onClick={handleConfirmDelete}
                className="btn btn-danger"
              >
                Confirm Delete
              </button>
              <button
                onClick={handleCancelDelete}
                className="btn btn-secondary"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default TaskItem;