/**
 * TaskList component for displaying and managing tasks.
 * 
 * Main container component that orchestrates task operations
 * and manages UI state for create/edit/delete operations.
 */
import React, { useState } from 'react';
import { useTasks } from '../hooks/useTasks';
import TaskForm from './TaskForm';
import TaskItem from './TaskItem';

const TaskList = () => {
  const {
    tasks,
    loading,
    error,
    createTask,
    updateTask,
    deleteTask,
    refreshTasks,
    clearError,
  } = useTasks();

  const [showCreateForm, setShowCreateForm] = useState(false);
  const [editingTask, setEditingTask] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [deletingTaskId, setDeletingTaskId] = useState(null);
  const [filter, setFilter] = useState('all');

  /**
   * Handle create task
   */
  const handleCreateTask = async (taskData) => {
    setIsSubmitting(true);
    
    const result = await createTask(taskData);
    
    if (result.success) {
      setShowCreateForm(false);
    }
    
    setIsSubmitting(false);
  };

  /**
   * Handle update task
   */
  const handleUpdateTask = async (taskData) => {
    if (!editingTask) return;
    
    setIsSubmitting(true);
    
    const result = await updateTask(editingTask.id, taskData);
    
    if (result.success) {
      setEditingTask(null);
    }
    
    setIsSubmitting(false);
  };

  /**
   * Handle delete task
   */
  const handleDeleteTask = async (taskId) => {
    setDeletingTaskId(taskId);
    
    await deleteTask(taskId);
    
    setDeletingTaskId(null);
  };

  /**
   * Handle edit button click
   */
  const handleEditClick = (task) => {
    setEditingTask(task);
    setShowCreateForm(false);
  };

  /**
   * Handle cancel create/edit
   */
  const handleCancel = () => {
    setShowCreateForm(false);
    setEditingTask(null);
  };

  /**
   * Filter tasks based on status
   */
  const filteredTasks = tasks.filter(task => {
    if (filter === 'all') return true;
    return task.status === filter;
  });

  /**
   * Get task counts by status
   */
  const taskCounts = {
    all: tasks.length,
    pending: tasks.filter(t => t.status === 'pending').length,
    in_progress: tasks.filter(t => t.status === 'in_progress').length,
    completed: tasks.filter(t => t.status === 'completed').length,
  };

  if (loading && tasks.length === 0) {
    return (
      <div className="task-list-container">
        <div className="loading-spinner">
          <p>Loading tasks...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="task-list-container">
      <div className="task-list-header">
        <h1>Task Management</h1>
        
        {!showCreateForm && !editingTask && (
          <button
            onClick={() => setShowCreateForm(true)}
            className="btn btn-primary"
          >
            + New Task
          </button>
        )}
      </div>

      {error && (
        <div className="error-banner">
          <p>{error}</p>
          <button onClick={clearError} className="btn-close">×</button>
        </div>
      )}

      {/* Create/Edit Form */}
      {(showCreateForm || editingTask) && (
        <div className="task-form-container">
          <h2>{editingTask ? 'Edit Task' : 'Create New Task'}</h2>
          <TaskForm
            task={editingTask}
            onSubmit={editingTask ? handleUpdateTask : handleCreateTask}
            onCancel={handleCancel}
            isSubmitting={isSubmitting}
          />
        </div>
      )}

      {/* Filter Tabs */}
      <div className="filter-tabs">
        <button
          onClick={() => setFilter('all')}
          className={`filter-tab ${filter === 'all' ? 'active' : ''}`}
        >
          All ({taskCounts.all})
        </button>
        <button
          onClick={() => setFilter('pending')}
          className={`filter-tab ${filter === 'pending' ? 'active' : ''}`}
        >
          Pending ({taskCounts.pending})
        </button>
        <button
          onClick={() => setFilter('in_progress')}
          className={`filter-tab ${filter === 'in_progress' ? 'active' : ''}`}
        >
          In Progress ({taskCounts.in_progress})
        </button>
        <button
          onClick={() => setFilter('completed')}
          className={`filter-tab ${filter === 'completed' ? 'active' : ''}`}
        >
          Completed ({taskCounts.completed})
        </button>
      </div>

      {/* Task List */}
      <div className="tasks-grid">
        {filteredTasks.length === 0 ? (
          <div className="empty-state">
            <p>
              {filter === 'all' 
                ? 'No tasks yet. Create your first task!' 
                : `No ${filter.replace('_', ' ')} tasks.`}
            </p>
          </div>
        ) : (
          filteredTasks.map(task => (
            <TaskItem
              key={task.id}
              task={task}
              onEdit={handleEditClick}
              onDelete={handleDeleteTask}
              isDeleting={deletingTaskId === task.id}
            />
          ))
        )}
      </div>

      {/* Refresh Button */}
      <div className="task-list-footer">
        <button
          onClick={refreshTasks}
          className="btn btn-secondary"
          disabled={loading}
        >
          {loading ? 'Refreshing...' : 'Refresh Tasks'}
        </button>
      </div>
    </div>
  );
};

export default TaskList;