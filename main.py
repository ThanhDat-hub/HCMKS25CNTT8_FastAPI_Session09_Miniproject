from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
from datetime import datetime, timezone

app = FastAPI()

courses_db = [
    {
        "id": 1,
        "course_name": "FastAPI Masterclass",
        "duration_hours": 32,
        "price": 1500000,
        "status": "active",
        "created_at": "2026-07-01T02:00:00Z"
    },
    {
        "id": 2,
        "course_name": "NextJS Next-Level",
        "duration_hours": 45,
        "price": 1800000,
        "status": "active",
        "created_at": "2026-07-01T03:15:00Z"
    }
]

class CourseCreate(BaseModel):
    course_name: str = Field(..., min_length=5)
    duration_hours: int = Field(..., gt=0)
    price: int = Field(..., ge=0)

def get_time():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "message": exc.detail["message"],
            "data": None,
            "error": exc.detail["error"],
            "timestamp": get_time(),
            "path": request.url.path
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "statusCode": 422,
            "message": "Dữ liệu không hợp lệ!",
            "data": None,
            "error": exc.errors(),
            "timestamp": get_time(),
            "path": request.url.path
        }
    )

@app.get("/courses")
def get_courses(request: Request):
    return {
        "statusCode": 200,
        "message": "Lấy danh sách khóa học thành công!",
        "data": courses_db,
        "error": None,
        "timestamp": get_time(),
        "path": request.url.path
    }

@app.delete("/courses/{course_id}")
def delete_course(course_id: int, request: Request):

    for c in courses_db:
        if c["id"] == course_id:
            courses_db.remove(c)

            return {
                "statusCode": 200,
                "message": "Xóa khóa học thành công!",
                "data": None,
                "error": None,
                "timestamp": get_time(),
                "path": request.url.path
            }

    raise HTTPException(
        status_code=404,
        detail={
            "message": "Không tìm thấy khóa học!",
            "error": "ERR-EDU-02"
        }
    )