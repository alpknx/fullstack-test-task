class DomainError(Exception):
    """Base class for domain-layer errors. API layer translates these to HTTP."""


class FileNotFoundError(DomainError):
    pass


class StoredFileMissingError(DomainError):
    pass


class EmptyUploadError(DomainError):
    pass
