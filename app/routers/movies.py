# app/routers/movies.py
from typing import Annotated

from fastapi import Path, HTTPException, Query, APIRouter, Depends, UploadFile
from app.services.file import FileUploadService
from app.models.movies import Movie
from app.schemas.movies import MovieResponse, CreateMovieRequest, MovieSearchParams, MovieUpdateRequest

movie_router = APIRouter(prefix="/movies", tags=["movies"])


@movie_router.post('', response_model=MovieResponse, status_code=201)
async def create_movie(data: CreateMovieRequest):
    movie = Movie.create(**data.model_dump())
    return movie


@movie_router.get('', response_model=list[MovieResponse], status_code=200)
async def get_movies(query_params: Annotated[MovieSearchParams, Query()]):
    valid_query = {key: value for key, value in query_params.model_dump().items() if value is not None}

    if valid_query:
        return Movie.filter(**valid_query)

    return Movie.all()


@movie_router.get('/{movie_id}', response_model=MovieResponse, status_code=200)
async def get_movie(movie_id: int = Path(gt=0)):
    movie = Movie.get(id=movie_id)
    if movie is None:
        raise HTTPException(status_code=404)
    return movie


@movie_router.patch('/{movie_id}', response_model=MovieResponse, status_code=200)
async def edit_movie(data: MovieUpdateRequest, movie_id: int = Path(gt=0)):
    movie = Movie.get(id=movie_id)
    if movie is None:
        raise HTTPException(status_code=404)
    movie.update(**data.model_dump())
    return movie


@movie_router.delete('/{movie_id}', status_code=204)
async def delete_movie(movie_id: int = Path(gt=0)):
    movie = Movie.get(id=movie_id)
    if movie is None:
        raise HTTPException(status_code=404)
    movie.delete()
    return

@movie_router.post("/{movie_id}/poster_image")
async def register_profile_image(
    image: UploadFile, movie_id: int = Path(gt=0), file_service: FileUploadService = Depends()
) -> MovieResponse:
    movie = await Movie.get_or_none(id=movie_id)

    if movie is None:
        raise HTTPException(status_code=404)

    updated_movie = await file_service.movie_poster_image_upload(movie, image)

    return MovieResponse(
        id=updated_movie.id,
        title=updated_movie.title,
        plot=updated_movie.plot,
        cast=updated_movie.cast,
        playtime=updated_movie.playtime,
        genre=updated_movie.genre,
        poster_image_url=updated_movie.poster_image_url,
    )

@movie_router.post("/{movie_id}/poster_image")
async def register_profile_image(
    image: UploadFile, movie_id: int = Path(gt=0), file_service: FileUploadService = Depends()
) -> MovieResponse:
    movie = await Movie.get_or_none(id=movie_id)

    if movie is None:
        raise HTTPException(status_code=404)

    updated_movie = await file_service.movie_poster_image_upload(movie, image)

    return MovieResponse(
        id=updated_movie.id,
        title=updated_movie.title,
        plot=updated_movie.plot,
        cast=updated_movie.cast,
        playtime=updated_movie.playtime,
        genre=updated_movie.genre,
        poster_image_url=updated_movie.poster_image_url,
    )