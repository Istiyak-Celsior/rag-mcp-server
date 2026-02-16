import PyPDF2

from app.services.databae.chromadb_service import ChromadbService
from app.services.common.app_configuration import AppConfiguration
import uuid

from app.services.rag.llm_service import LLMService


class FileReaderService:
    def __init__(
        self,
        app_configuration: AppConfiguration,
        llm_service: LLMService,
        chromadb_service: ChromadbService,
    ):
        app_configuration.load_config()
        self.config = app_configuration.get_collection()
        self.llm_service = llm_service
        self.chromadb_service = chromadb_service

    def create_collection_dataset(self, file) -> str:
        # Read PDF file and create dataset for collection
        content = self.read_uploaded_pdf(file)

        # Create chunks from the content
        chunks = self.create_chunks(content, file)

        # Get collection
        self.chromadb_service.create_or_get_collection()

        # Embed chunks and add to collection
        for chunk in chunks:
            embedding = self.llm_service.text_embedding(chunk["text"])
            self.chromadb_service.update_collection(
                doc_id=chunk["id"],
                chunk=chunk["text"],
                embedding=embedding,
            )

    def read_pdf(self, file_path: str) -> str:
        text = ""
        with open(file_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text

    def read_uploaded_pdf(self, pdf_file) -> str:
        text = ""
        reader = PyPDF2.PdfReader(pdf_file.file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text

    def create_chunks(self, text, pdf_file):
        """Split text into chunks"""
        chunks = []

        start = 0
        while start < len(text):
            end = start + self.config.server.chunk_size

            chunk = text[start:end]
            chunks.append(
                {
                    "id": str(uuid.uuid4()),
                    "text": chunk.lower(),
                    "metadata": {
                        "source": pdf_file.filename,
                    },
                }
            )

            start = end
            if end < len(text) and (len(text) - end + 1) > self.config.server.overlap:
                start = end - self.config.server.overlap

        return chunks
