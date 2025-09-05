from fastapi import FastAPI, Query
from pydantic import BaseModel, Field
from typing import Optional
import random

app = FastAPI(
    title="Temperature API",
    description="Имитация работы температурного датчика",
    version="0.0.1"
)


# Модель для ответа API
class TemperatureResponse(BaseModel):
    location: str = Field(..., description="Название местоположения/комнаты")
    temperature: float = Field(..., description="Значение температуры")
    sensor_id: str = Field(..., description="Идентификатор датчика")


# Модель для ошибки
class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Описание ошибки")


def get_location_by_sensor_id(sensor_id: str) -> str:
    """Получить название комнаты по ID датчика"""
    mapping = {
        "1": "Living Room",
        "2": "Bedroom",
        "3": "Kitchen"
    }
    return mapping.get(sensor_id, "Unknown")


def get_sensor_id_by_location(location: str) -> str:
    """Получить ID датчика по названию комнаты"""
    mapping = {
        "Living Room": "1",
        "Bedroom": "2",
        "Kitchen": "3"
    }
    return mapping.get(location, "0")


@app.get(
    "/temperature",
    response_model=TemperatureResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Не указаны параметры запроса"}
    },
    summary="Получить данные о температуре",
    description="""
    Этот эндпоинт возвращает случайное значение температуры для указанного местоположения или датчика.

    - Если указан только **sensor_id**, location определяется автоматически
    - Если указан только **location**, sensor_id определяется автоматически
    - Если не указаны оба параметра, возвращается ошибка
    """
)
async def get_temperature(
        location: Optional[str] = Query(
            None,
            description="Название комнаты (Living Room, Bedroom, Kitchen)",
            example="Living Room"
        ),
        sensor_id: Optional[str] = Query(
            None,
            description="Идентификатор датчика (1, 2, 3)",
            example="1"
        )
):
    # Если не указан location, определяем его по sensor_id
    if not location and sensor_id:
        location = get_location_by_sensor_id(sensor_id)

    # Если не указан sensor_id, определяем его по location
    if not sensor_id and location:
        sensor_id = get_sensor_id_by_location(location)

    # Если оба параметра отсутствуют
    if not location and not sensor_id:
        return {"detail": "Необходимо указать параметр location или sensor_id"}

    # Генерируем случайную температуру
    temperature = round(random.uniform(18.0, 25.0), 1)

    return TemperatureResponse(location=location, temperature=temperature, sensor_id=sensor_id)


@app.get("/", summary="Информация о API")
async def root():
    return {"message": "Temperature API is running"}