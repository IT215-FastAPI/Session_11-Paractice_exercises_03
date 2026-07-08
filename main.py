from fastapi import FastAPI, status, HTTPException, Depends, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from database import get_db
from models import MedicalDeviceModel
from schemas import MedicalDeviceCreate
from response_utils import build_response

app = FastAPI(title="Medical Devices Management API")


def resolve_error_label(status_code: int) -> str:
    if status_code == status.HTTP_404_NOT_FOUND:
        return "Not Found"
    if status_code == status.HTTP_400_BAD_REQUEST:
        return "Bad Request"
    if status_code == status.HTTP_500_INTERNAL_SERVER_ERROR:
        return "Internal Server Error"
    return "Error"


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=build_response(
            status_code=exc.status_code,
            message=exc.detail,
            error=resolve_error_label(exc.status_code),
            data=None,
            path=str(request.url.path)
        )
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    first_error = exc.errors()[0]
    field_name = first_error["loc"][-1]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=build_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message=f"Invalid value for field '{field_name}'",
            error="Unprocessable Entity",
            data=None,
            path=str(request.url.path)
        )
    )


@app.post("/devices", status_code=status.HTTP_201_CREATED)
def create_device(payload: MedicalDeviceCreate, request: Request, db: Session = Depends(get_db)):
    new_device = MedicalDeviceModel(
        device_code=payload.device_code,
        device_name=payload.device_name,
        department=payload.department,
        status=payload.status
    )

    try:
        db.add(new_device)
        db.commit()
        db.refresh(new_device)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Device code already exists")
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

    return build_response(
        status_code=status.HTTP_201_CREATED,
        message="Thêm thiết bị y tế thành công",
        error=None,
        data={
            "id": new_device.id,
            "device_code": new_device.device_code,
            "device_name": new_device.device_name,
            "department": new_device.department,
            "status": new_device.status
        },
        path=str(request.url.path)
    )


@app.get("/devices", status_code=status.HTTP_200_OK)
def get_all_devices(request: Request, db: Session = Depends(get_db)):
    devices = db.query(MedicalDeviceModel).all()

    return build_response(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách thiết bị y tế thành công",
        error=None,
        data=[
            {
                "id": device.id,
                "device_code": device.device_code,
                "device_name": device.device_name,
                "department": device.department,
                "status": device.status
            }
            for device in devices
        ],
        path=str(request.url.path)
    )


@app.get("/devices/{device_id}", status_code=status.HTTP_200_OK)
def get_device_detail(device_id: int, request: Request, db: Session = Depends(get_db)):
    device = db.query(MedicalDeviceModel).filter(MedicalDeviceModel.id == device_id).first()

    if device is None:
        raise HTTPException(status_code=404, detail="Device not found")

    return build_response(
        status_code=status.HTTP_200_OK,
        message="Lấy thông tin chi tiết thiết bị y tế thành công",
        error=None,
        data={
            "id": device.id,
            "device_code": device.device_code,
            "device_name": device.device_name,
            "department": device.department,
            "status": device.status
        },
        path=str(request.url.path)
    )
