"use client";

import { useCallback, useState } from "react";

import { filesApi } from "@/lib/api";

type UploadResult = {
  isSubmitting: boolean;
  errorMessage: string | null;
  reset: () => void;
  upload: (title: string, file: File) => Promise<boolean>;
};

export function useUploadFile(): UploadResult {
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const upload = useCallback(async (title: string, file: File) => {
    if (!title.trim() || !file) {
      setErrorMessage("Укажите название и выберите файл");
      return false;
    }
    setIsSubmitting(true);
    setErrorMessage(null);
    try {
      await filesApi.upload(title.trim(), file);
      return true;
    } catch (error) {
      setErrorMessage(
        error instanceof Error ? error.message : "Не удалось загрузить файл"
      );
      return false;
    } finally {
      setIsSubmitting(false);
    }
  }, []);

  const reset = useCallback(() => setErrorMessage(null), []);

  return { isSubmitting, errorMessage, upload, reset };
}
