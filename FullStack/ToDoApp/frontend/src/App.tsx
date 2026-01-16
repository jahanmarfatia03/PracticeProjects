import React, { useState, useEffect } from 'react';
import { Plus, Trash2, Check, RotateCcw } from 'lucide-react';
import { todoApi, Todo, MOCK_TODOS } from './api/client';

function App() {
    const [todos, setTodos] = useState<Todo[]>([]);
    const [newTodo, setNewTodo] = useState('');
    const [loading, setLoading] = useState(true);
    const [isUsingMock, setIsUsingMock] = useState(false);

    useEffect(() => {
        fetchTodos();
    }, []);

    const fetchTodos = async () => {
        try {
            setLoading(true);
            const data = await todoApi.getTodos();
            setTodos(data);
            setIsUsingMock(false);
        } catch (error) {
            console.warn('Backend not available, using mock data');
            setTodos(MOCK_TODOS);
            setIsUsingMock(true);
        } finally {
            setLoading(false);
        }
    };

    const handleCreateTodo = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!newTodo.trim()) return;

        const todoData = { title: newTodo, completed: false };

        if (isUsingMock) {
            const mockNewTodo: Todo = {
                id: Math.random().toString(36).substr(2, 9),
                ...todoData
            };
            setTodos([...todos, mockNewTodo]);
        } else {
            try {
                const created = await todoApi.createTodo(todoData);
                setTodos([...todos, created]);
            } catch (error) {
                console.error('Failed to create todo', error);
            }
        }
        setNewTodo('');
    };

    const handleDeleteTodo = async (id: string) => {
        if (isUsingMock) {
            setTodos(todos.filter(t => t.id !== id));
        } else {
            try {
                await todoApi.deleteTodo(id);
                setTodos(todos.filter(t => t.id !== id));
            } catch (error) {
                console.error('Failed to delete todo', error);
            }
        }
    };

    const toggleTodo = async (id: string) => {
        const todo = todos.find(t => t.id === id);
        if (!todo) return;

        const newStatus = !todo.completed;

        if (isUsingMock) {
            setTodos(todos.map(t => t.id === id ? { ...t, completed: newStatus } : t));
        } else {
            try {
                const updated = await todoApi.updateTodo(id, { completed: newStatus });
                setTodos(todos.map(t => t.id === id ? updated : t));
            } catch (error) {
                console.error('Failed to update todo', error);
            }
        }
    };

    return (
        <div className="app-container">
            <div className="glass-card">
                <h1>Ultimate To-Do</h1>

                {isUsingMock && (
                    <div style={{
                        fontSize: '0.8rem',
                        color: 'var(--text-muted)',
                        textAlign: 'center',
                        marginBottom: '1rem',
                        background: 'rgba(255,165,0,0.1)',
                        padding: '4px',
                        borderRadius: '8px'
                    }}>
                        Mock Mode Active (Backend Offline)
                    </div>
                )}

                <form className="input-group" onSubmit={handleCreateTodo}>
                    <input
                        type="text"
                        placeholder="What needs to be done?"
                        value={newTodo}
                        onChange={(e) => setNewTodo(e.target.value)}
                    />
                    <button type="submit" className="add-btn">
                        <Plus size={24} />
                    </button>
                </form>

                {loading ? (
                    <div style={{ textAlign: 'center', padding: '2rem' }}>Loading tasks...</div>
                ) : (
                    <ul className="todo-list">
                        {todos.map((todo) => (
                            <li key={todo.id} className="todo-item">
                                <div className="todo-content">
                                    <div
                                        className={`checkbox ${todo.completed ? 'checked' : ''}`}
                                        onClick={() => toggleTodo(todo.id)}
                                    >
                                        {todo.completed && <Check size={14} color="white" />}
                                    </div>
                                    <span className={`todo-title ${todo.completed ? 'completed' : ''}`}>
                                        {todo.title}
                                    </span>
                                </div>
                                <button
                                    className="delete-btn"
                                    onClick={() => handleDeleteTodo(todo.id)}
                                >
                                    <Trash2 size={18} />
                                </button>
                            </li>
                        ))}
                        {todos.length === 0 && (
                            <div style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2rem' }}>
                                All clear! No tasks found.
                            </div>
                        )}
                    </ul>
                )}
            </div>
        </div >
    );
}

export default App;
