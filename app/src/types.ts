export type User = {
    id: number;
    first_name: string;
    last_name: string;
    department: string;
};

export type CreateUserInput = User;

// payload used when updating an existing user (ID is specified in the URL)
export type UpdateUserInput = Omit<User, 'id'>;

