"use client";

import { useState } from "react";
import { Alert, Col, Container, Row } from "react-bootstrap";

import { AlertsTable } from "@/components/AlertsTable";
import { FilesTable } from "@/components/FilesTable";
import { Header } from "@/components/Header";
import { UploadModal } from "@/components/UploadModal";
import { useDashboardData } from "@/hooks/useDashboardData";

export default function Page() {
  const { files, alerts, isLoading, errorMessage, reload } = useDashboardData();
  const [showModal, setShowModal] = useState(false);

  return (
    <Container fluid className="py-4 px-4 bg-light min-vh-100">
      <Row className="justify-content-center">
        <Col xxl={10} xl={11}>
          <Header onReload={() => void reload()} onAdd={() => setShowModal(true)} />
          {errorMessage ? (
            <Alert variant="danger" className="shadow-sm">
              {errorMessage}
            </Alert>
          ) : null}
          <FilesTable files={files} isLoading={isLoading} />
          <AlertsTable alerts={alerts} isLoading={isLoading} />
        </Col>
      </Row>

      <UploadModal
        show={showModal}
        onClose={() => setShowModal(false)}
        onUploaded={reload}
      />
    </Container>
  );
}
