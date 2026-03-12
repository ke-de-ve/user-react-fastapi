import type { CreateUserInput, UpdateUserInput, User } from './types';

const API_BASE_URL = 'http://localhost:8001';

async function handleResponse<T>(response: Response): Promise<T> {
    if (!response.ok) {
        let message = 'Request failed';

        try {
            const errorData = await response.json();
            message = errorData.detail ?? message;
        } catch {
            // ignore JSON parsing errors
        }

        throw new Error(message);
    }

    return response.json() as Promise<T>;
}

export async function fetchUsers(): Promise<User[]> {
    const response = await fetch(`${API_BASE_URL}/users`);
    return handleResponse<User[]>(response);
}

export async function createUser(payload: CreateUserInput): Promise<User> {
    const response = await fetch(`${API_BASE_URL}/users`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
    });

    return handleResponse<User>(response);
}

export async function updateUser(userId: number, payload: UpdateUserInput): Promise<User> {
    const response = await fetch(`${API_BASE_URL}/users/${userId}`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
    });

    return handleResponse<User>(response);
}

export async function deleteUser(userId: number): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/users/${userId}`, {
        method: 'DELETE',
    });

    if (!response.ok) {
        let message = 'Delete failed';

        try {
            const errorData = await response.json();
            message = errorData.detail ?? message;
        } catch {
            console.warn('Delete failed: AND Failed to parse error response');
            // ignore JSON parsing errors
        }

        throw new Error(message);
    }
}