import React from 'react';
import TaskList from './components/TaskList';
import './App.css';

function App() {
  return (
    <div className="App">
      <header className="app-header">
        <div className="container">
          <h1 className="app-title">Task Manager</h1>
          <p className="app-subtitle">Manage your tasks efficiently</p>
        </div>
      </header>

      <main className="app-main">
        <div className="container">
          <TaskList />
        </div>
      </main>

      <footer className="app-footer">
        <div className="container">
          <p>&copy; 2024 Task Management System</p>
        </div>
      </footer>
    </div>
  );
}

export default App;