import type { AlertItem, FileItem } from "@/types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    cache: "no-store",
    ...init,
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status} ${response.statusText}`);
  }
  return response.json() as Promise<T>;
}

export const filesApi = {
  list: () => request<FileItem[]>("/files"),
  upload: async (title: string, file: File): Promise<FileItem> => {
    const formData = new FormData();
    formData.append("title", title);
    formData.append("file", file);
    return request<FileItem>("/files", { method: "POST", body: formData });
  },
  downloadUrl: (fileId: string) => `${API_BASE_URL}/files/${fileId}/download`,
};

export const alertsApi = {
  list: () => request<AlertItem[]>("/alerts"),
};
