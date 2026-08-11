from fastapi import APIRouter, UploadFile, File

router = APIRouter()

@router.post("/documents")
async def upload_file(file : UploadFile = File(media_type="multipart/form-data")):
        file = await file.read()

        return {
                "filename" : file.filename,
                "content-type" : file.content_type,
                "content" : file[100]
        }