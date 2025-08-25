# app/models/movies.py

from enum import StrEnum
from typing import Any

from pydantic import BaseModel as PydanticBaseModel
from tortoise import Model, fields

from app.models.base import BaseModel
from app.models.users import GenderEnum


class GenreEnum(StrEnum):
    SF = "SF"
    ADVENTURE = "Adventure"
    ROMANCE = "Romance"
    COMIC = "Comic"
    FANTASY = "Fantasy"
    SCIENCE = "Science"
    MYSTERY = "Mystery"
    ACTION = "Action"
    HORROR = "Horror"


class CastModel(PydanticBaseModel):
    name: str
    age: int
    agency: str
    gender: GenderEnum


class Movie(BaseModel, Model):
    title = fields.CharField(max_length=255)
    plot = fields.TextField()
    cast: list[CastModel] = fields.JSONField(field_type=list[CastModel])
    playtime = fields.IntField()
    genre = fields.CharEnumField(GenreEnum)
    poster_image_url = fields.CharField(max_length=255, null=True)  # 추가된 필드

    class Meta:
        table = "movies"