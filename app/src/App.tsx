import { FormEvent, useEffect, useState } from 'react';
import { createUser, deleteUser, fetchUsers, updateUser } from './api';
import type { User } from './types';

const emptyForm = {
    id: '',
    first_name: '',
    last_name: '',
    department: '',
};

export default function App() {
    const [users, setUsers] = useState<User[]>([]);
    const [loading, setLoading] = useState(true);
    const [submitting, setSubmitting] = useState(false);
    const [error, setError] = useState('');
    const [form, setForm] = useState(emptyForm);
    // when not null we're editing an existing user
    const [editingId, setEditingId] = useState<number | null>(null);

    async function loadUsers() {
        try {
            setLoading(true);
            setError('');
            const data = await fetchUsers();
            setUsers(data);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load users');
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        void loadUsers();
    }, []);

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();

        if (!form.id || !form.first_name || !form.last_name || !form.department) {
            setError('Please fill in all fields.');
            return;
        }

        try {
            setSubmitting(true);
            setError('');

            if (editingId !== null && editingId === Number(form.id)) {
                // update existing user
                await updateUser({
                    id: editingId,
                    first_name: form.first_name,
                    last_name: form.last_name,
                    department: form.department,
                });
            } else {
                await createUser({
                    id: Number(form.id),
                    first_name: form.first_name,
                    last_name: form.last_name,
                    department: form.department,
                });
            }

            setForm(emptyForm);
            setEditingId(null);
            await loadUsers();
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : editingId !== null
                    ? 'Failed to update user'
                    : 'Failed to create user'
            );
        } finally {
            setSubmitting(false);
        }
    }

    async function handleDelete(userId: number) {
        try {
            setError('');
            // if we were editing this user, cancel
            if (editingId === userId) {
                setEditingId(null);
                setForm(emptyForm);
            }
            await deleteUser(userId);
            await loadUsers();
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to delete user');
        }
    }

    return (
        <div className="page">
            <div className="container">
                <header className="header">
                    <h1>User Management</h1>
                    <p>React + TypeScript UI for your FastAPI backend</p>
                </header>

                <section className="card">
                    <h2>Add User</h2>
                    <form className="form" onSubmit={handleSubmit}>
                        <input
                            type="number"
                            placeholder="ID"
                            value={form.id}
                            onChange={(e) => setForm({ ...form, id: e.target.value })}
                            disabled={editingId !== null}
                        />
                        <input
                            type="text"
                            placeholder="First name"
                            value={form.first_name}
                            onChange={(e) => setForm({ ...form, first_name: e.target.value })}
                        />
                        <input
                            type="text"
                            placeholder="Last name"
                            value={form.last_name}
                            onChange={(e) => setForm({ ...form, last_name: e.target.value })}
                        />
                        <input
                            type="text"
                            placeholder="Department"
                            value={form.department}
                            onChange={(e) => setForm({ ...form, department: e.target.value })}
                        />
                        <button type="submit" disabled={submitting}>
                            {submitting
                                ? 'Saving...'
                                : editingId !== null
                                ? 'Update User'
                                : 'Create User'}
                        </button>
                        {editingId !== null && (
                            <button
                                type="button"
                                onClick={() => {
                                    setEditingId(null);
                                    setForm(emptyForm);
                                    setError('');
                                }}
                            >
                                Cancel
                            </button>
                        )}
                    </form>
                </section>

                <section className="card">
                    <div className="section-title">
                        <h2>Users</h2>
                        <button onClick={() => void loadUsers()} disabled={loading}>
                            Refresh
                        </button>
                    </div>

                    {error && <div className="error">{error}</div>}

                    {loading ? (
                        <p>Loading users...</p>
                    ) : users.length === 0 ? (
                        <p>No users yet.</p>
                    ) : (
                        <div className="user-list">
                            {users.map((user) => (
                                <div className="user-card" key={user.id}>
                                    <div>
                                        <h3>
                                            {user.first_name} {user.last_name}
                                        </h3>
                                        <p>ID: {user.id}</p>
                                        <p>Department: {user.department}</p>
                                    </div>
                                    <div className="button-group">
                                        <button
                                            onClick={() => {
                                                setEditingId(user.id);
                                                setForm({
                                                    id: String(user.id),
                                                    first_name: user.first_name,
                                                    last_name: user.last_name,
                                                    department: user.department,
                                                });
                                            }}
                                        >
                                            Edit
                                        </button>
                                        <button
                                            className="danger"
                                            onClick={() => void handleDelete(user.id)}
                                        >
                                            Delete
                                        </button>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </section>
            </div>
        </div>
    );
}