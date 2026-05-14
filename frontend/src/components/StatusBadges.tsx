"use client";

import { Badge } from "react-bootstrap";

import {
  getAlertVariant,
  getProcessingVariant,
} from "@/lib/format";

export function ProcessingStatusBadge({ status }: { status: string }) {
  return <Badge bg={getProcessingVariant(status)}>{status}</Badge>;
}

export function ScanStatusBadge({
  scanStatus,
  requiresAttention,
}: {
  scanStatus: string | null;
  requiresAttention: boolean;
}) {
  return (
    <Badge bg={requiresAttention ? "warning" : "success"}>
      {scanStatus ?? "pending"}
    </Badge>
  );
}

export function AlertLevelBadge({ level }: { level: string }) {
  return <Badge bg={getAlertVariant(level)}>{level}</Badge>;
}
