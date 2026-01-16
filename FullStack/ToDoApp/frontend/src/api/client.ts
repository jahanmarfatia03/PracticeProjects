import axios from 'axios';

// Types derived from openapi.yaml
export interface Todo {
    id: string;
    title: string;
    completed: boolean;
}

export interface TodoCreate {
    title: string;
    completed?: boolean;
}

export interface TodoUpdate {
    title?: string;
    completed?: boolean;
}

const API_BASE_URL = '';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const todoApi = {
    getTodos: async (): Promise<Todo[]> => {
        const response = await api.get<Todo[]>('/todos');
        return response.data;
    },
    createTodo: async (todo: TodoCreate): Promise<Todo> => {
        const response = await api.post<Todo>('/todos', todo);
        return response.data;
    },
    updateTodo: async (id: string, todo: TodoUpdate): Promise<Todo> => {
        const response = await api.patch<Todo>(`/todos/${id}`, todo);
        return response.data;
    },
    deleteTodo: async (id: string): Promise<void> => {
        await api.delete(`/todos/${id}`);
    },
};

// Mock data for development if backend is not ready
export const MOCK_TODOS: Todo[] = [
    { id: '1', title: 'Design premium UI', completed: true },
    { id: '2', title: 'Implement framer-motion animations', completed: false },
    { id: '3', title: 'Sync with FastAPI backend', completed: false },
];
