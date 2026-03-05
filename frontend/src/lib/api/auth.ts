import { api } from "@/lib/api-client";
import type { LoginRequest, LoginResponse, RegisterRequest, User } from "@/lib/types";

export const authApi = {
    register: (data: RegisterRequest) =>
        api.post<User>("/register", data),

    login: (data: LoginRequest) =>
        api.post<LoginResponse>("/login", data),

    getMe: () =>
        api.get<User>("/me"),
};
