"use client";

import { useCallback, useEffect, useState } from "react";

import { alertsApi, filesApi } from "@/lib/api";
import type { AlertItem, FileItem } from "@/types";

type DashboardState = {
  files: FileItem[];
  alerts: AlertItem[];
  isLoading: boolean;
  errorMessage: string | null;
  reload: () => Promise<void>;
};

export function useDashboardData(): DashboardState {
  const [files, setFiles] = useState<FileItem[]>([]);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const reload = useCallback(async () => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const [filesData, alertsData] = await Promise.all([
        filesApi.list(),
        alertsApi.list(),
      ]);
      setFiles(filesData);
      setAlerts(alertsData);
    } catch (error) {
      setErrorMessage(
        error instanceof Error ? error.message : "Не удалось загрузить данные"
      );
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void reload();
  }, [reload]);

  return { files, alerts, isLoading, errorMessage, reload };
}
