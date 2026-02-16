from fastapi import APIRouter, Depends, HTTPException, UploadFile, File

from app.services.common.file_reader_service import FileReaderService
from app.core.di import get_file_reader_service
from fastapi.responses import JSONResponse


config_router = APIRouter(prefix="/mcpais/api/config", tags=["Chat"])


@config_router.post("/upload-file")
async def upload_file(file: UploadFile = File(...), 
                      file_reader_service: FileReaderService = Depends(get_file_reader_service)
                      ):
    # Validate file type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    file_reader_service.create_collection_dataset(file)

    return JSONResponse(
        status_code=200,
        content={
            "isSuccess": True,
            "message": "PDF uploaded successfully",
            "fileName": file.filename
        }
    )    