/**
 * API service for handling HTTP requests to the backend.
 * 
 * Provides a centralized interface for all API calls with
 * consistent error handling and response formatting.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000/api';

/**
 * Custom error class for API errors
 */
class APIError extends Error {
  constructor(message, status, data) {
    super(message);
    this.name = 'APIError';
    this.status = status;
    this.data = data;
  }
}

/**
 * Generic fetch wrapper with error handling
 */
const fetchWithErrorHandling = async (url, options = {}) => {
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });

    // Handle 204 No Content
    if (response.status === 204) {
      return null;
    }

    const data = await response.json();

    if (!response.ok) {
      throw new APIError(
        data.message || 'An error occurred',
        response.status,
        data
      );
    }

    return data;
  } catch (error) {
    if (error instanceof APIError) {
      throw error;
    }
    
    // Network or parsing error
    throw new APIError(
      'Network error or unable to connect to server',
      0,
      { originalError: error.message }
    );
  }
};

/**
 * Task API methods
 */
export const taskAPI = {
  /**
   * Get all tasks
   */
  getAll: async () => {
    return fetchWithErrorHandling(`${API_BASE_URL}/tasks`);
  },

  /**
   * Get a single task by ID
   */
  getById: async (id) => {
    return fetchWithErrorHandling(`${API_BASE_URL}/tasks/${id}`);
  },

  /**
   * Create a new task
   */
  create: async (taskData) => {
    return fetchWithErrorHandling(`${API_BASE_URL}/tasks`, {
      method: 'POST',
      body: JSON.stringify(taskData),
    });
  },

  /**
   * Update an existing task
   */
  update: async (id, taskData) => {
    return fetchWithErrorHandling(`${API_BASE_URL}/tasks/${id}`, {
      method: 'PUT',
      body: JSON.stringify(taskData),
    });
  },

  /**
   * Delete a task
   */
  delete: async (id) => {
    return fetchWithErrorHandling(`${API_BASE_URL}/tasks/${id}`, {
      method: 'DELETE',
    });
  },
};

/**
 * Comment API methods
 */
export const commentAPI = {
  /**
   * Get all comments for a task
   */
  getByTask: async (taskId) => {
    return fetchWithErrorHandling(`${API_BASE_URL}/tasks/${taskId}/comments`);
  },

  /**
   * Get a single comment by ID
   */
  getById: async (commentId) => {
    return fetchWithErrorHandling(`${API_BASE_URL}/comments/${commentId}`);
  },

  /**
   * Create a new comment
   */
  create: async (taskId, content) => {
    return fetchWithErrorHandling(`${API_BASE_URL}/tasks/${taskId}/comments`, {
      method: 'POST',
      body: JSON.stringify({ content }),
    });
  },

  /**
   * Update a comment
   */
  update: async (commentId, content) => {
    return fetchWithErrorHandling(`${API_BASE_URL}/comments/${commentId}`, {
      method: 'PUT',
      body: JSON.stringify({ content }),
    });
  },

  /**
   * Delete a comment
   */
  delete: async (commentId) => {
    return fetchWithErrorHandling(`${API_BASE_URL}/comments/${commentId}`, {
      method: 'DELETE',
    });
  },
};

export { APIError };