# app/routers/users.py

from typing import Annotated

from fastapi import Path, HTTPException, Query, APIRouter, Depends, Response, Request

from app.models.users import UserModel
from app.schemas.users import UserCreateRequest, UserUpdateRequest, UserSearchParams, UserLoginRequest, UserResponse
from app.services.auth import AuthService

auth_service = AuthService()

def get_current_user(request: Request):
    request = auth_service.get_current_user(request)
    return request.state.user


user_router = APIRouter(prefix="/users", tags=["user"])


@user_router.post('')
async def create_user(data: UserCreateRequest):
    user = UserModel.create(**data.model_dump())
    return user.id


@user_router.get('')
async def get_all_users():
    result = UserModel.all()
    if not result:
        raise HTTPException(status_code=404)
    return result


@user_router.get('/search')
async def search_users(query_params: Annotated[UserSearchParams, Query()]):
    valid_query = {key: value for key, value in query_params.model_dump().items() if value is not None}
    filtered_users = UserModel.filter(**valid_query)
    if not filtered_users:
        raise HTTPException(status_code=404)
    return filtered_users

@user_router.post("/login", status_code=204)
async def login(data: UserLoginRequest, auth_service: AuthService = Depends()) -> Response:
    return auth_service.login(data.username, data.password)

@user_router.get('/me')
async def get_user(user: Annotated[UserModel, Depends(get_current_user)]):
	return user


@user_router.patch('/me')
async def update_user(
	user: Annotated[UserModel, Depends(get_current_user)],
	data: UserUpdateRequest,
):
	if user is None:
		raise HTTPException(status_code=404)
	user.update(**data.model_dump())
	return user


@user_router.delete('/me')
async def delete_user(user: Annotated[UserModel, Depends(get_current_user)]):
	user.delete()
	return {'detail': 'Successfully Deleted.'}

@user_router.get("/me", response_model=UserResponse)
async def get_user(request: Request) -> UserModel:
    assert isinstance(request.state.user, UserModel)
    return request.state.user


@user_router.patch("/me", response_model=UserResponse)
async def update_user(data: UserUpdateRequest, request: Request) -> UserModel:
    assert isinstance(request.state.user, UserModel)
    user = request.state.user
    user.update(**data.model_dump())
    return user


@user_router.delete("/me")
async def delete_user(request: Request) -> dict[str, str]:
    assert isinstance(request.state.user, UserModel)
    user = request.state.user
    user.delete()

    return {"detail": "Successfully Deleted."}