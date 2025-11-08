/**
 * Custom hook for managing tasks state and operations.
 * 
 * Provides a clean interface for task CRUD operations with
 * loading states, error handling, and optimistic updates.
 */
import { useState, useEffect, useCallback } from 'react';
import { taskAPI } from '../services/api';

export const useTasks = () => {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  /**
   * Fetch all tasks from the API
   */
  const fetchTasks = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await taskAPI.getAll();
      setTasks(response.tasks || []);
    } catch (err) {
      setError(err.message || 'Failed to fetch tasks');
      console.error('Error fetching tasks:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  /**
   * Create a new task
   */
  const createTask = async (taskData) => {
    setError(null);
    
    try {
      const response = await taskAPI.create(taskData);
      
      // Optimistically update UI
      setTasks(prevTasks => [...prevTasks, response.task]);
      
      return { success: true, task: response.task };
    } catch (err) {
      setError(err.message || 'Failed to create task');
      console.error('Error creating task:', err);
      return { success: false, error: err.message };
    }
  };

  /**
   * Update an existing task
   */
  const updateTask = async (id, taskData) => {
    setError(null);
    
    try {
      const response = await taskAPI.update(id, taskData);
      
      // Optimistically update UI
      setTasks(prevTasks =>
        prevTasks.map(task =>
          task.id === id ? response.task : task
        )
      );
      
      return { success: true, task: response.task };
    } catch (err) {
      setError(err.message || 'Failed to update task');
      console.error('Error updating task:', err);
      return { success: false, error: err.message };
    }
  };

  /**
   * Delete a task
   */
  const deleteTask = async (id) => {
    setError(null);
    
    try {
      await taskAPI.delete(id);
      
      // Optimistically update UI
      setTasks(prevTasks => prevTasks.filter(task => task.id !== id));
      
      return { success: true };
    } catch (err) {
      setError(err.message || 'Failed to delete task');
      console.error('Error deleting task:', err);
      return { success: false, error: err.message };
    }
  };

  /**
   * Clear error state
   */
  const clearError = () => {
    setError(null);
  };

  // Fetch tasks on mount
  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  return {
    tasks,
    loading,
    error,
    createTask,
    updateTask,
    deleteTask,
    refreshTasks: fetchTasks,
    clearError,
  };
};