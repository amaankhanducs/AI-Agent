import { api } from "@/lib/api-client";
import type { DashboardStats, RecentActivitiesResponse } from "@/lib/types";

export const statsApi = {
    getDashboard: () =>
        api.get<DashboardStats>("/stats"),

    getRecentActivities: (limit = 10) =>
        api.get<RecentActivitiesResponse>(
            `/recent-activities?limit=${limit}`,
        ),
};
