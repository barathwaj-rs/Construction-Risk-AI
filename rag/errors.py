class PDFProcessingError(Exception):
    status_code = 422


class InvalidPDFError(PDFProcessingError):
    status_code = 400


class EncryptedPDFError(PDFProcessingError):
    status_code = 422


class NoExtractableTextError(PDFProcessingError):
    status_code = 422


class OCREngineUnavailableError(PDFProcessingError):
    status_code = 503


class OCRTimeoutError(PDFProcessingError):
    status_code = 504


class OCRProcessingError(PDFProcessingError):
    status_code = 422


class EmbeddingError(Exception):
    pass


class VectorStoreError(Exception):
    pass


class RetrievalError(Exception):
    pass