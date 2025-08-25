from typing import Annotated

from fastapi import HTTPException, Query, APIRouter, Depends, UploadFile, Request
from app.services.file import FileUploadService

from app.models.users import User
from app.schemas.users import (
    UserCreateRequest,
    UserUpdateRequest,
    UserSearchParams,
    UserLoginRequest,
    UserResponse,
)
from app.services.auth import AuthService

auth_service = AuthService()

def get_current_user(request: Request) -> User:
    """현재 로그인한 유저 반환 (없으면 401)"""
    user = auth_service.get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


user_router = APIRouter(prefix="/users", tags=["user"])


# 회원가입
@user_router.post("", response_model=int)
async def create_user(data: UserCreateRequest):
    user = await User.create(**data.model_dump())
    return user.id


# 모든 유저 조회
@user_router.get("", response_model=list[UserResponse])
async def get_all_users():
    result = await User.all()
    if not result:
        raise HTTPException(status_code=404, detail="No users found")
    return result


# 조건 검색
@user_router.get("/search", response_model=list[UserResponse])
async def search_users(query_params: Annotated[UserSearchParams, Query()]):
    valid_query = {
        key: value for key, value in query_params.model_dump().items() if value is not None
    }
    filtered_users = await User.filter(**valid_query)
    if not filtered_users:
        raise HTTPException(status_code=404, detail="No matching users found")
    return filtered_users


# 로그인
@user_router.post("/login")
async def login(data: UserLoginRequest, auth_service: AuthService = Depends()):
    token = await auth_service.login(data.username, data.password)
    return {"access_token": token, "token_type": "bearer"}


# 현재 로그인한 유저 정보
@user_router.get("/me", response_model=UserResponse)
async def get_me(user: Annotated[User, Depends(get_current_user)]):
    return user


# 현재 유저 정보 수정
@user_router.patch("/me", response_model=UserResponse)
async def update_me(user: Annotated[User, Depends(get_current_user)], data: UserUpdateRequest):
    user.update_from_dict(data.model_dump())
    await user.save()
    return user


# 현재 유저 삭제
@user_router.delete("/me")
async def delete_me(user: Annotated[User, Depends(get_current_user)]):
    await user.delete()
    return {"detail": "Successfully Deleted."}

@user_router.post("/me/profile_image")
async def register_profile_image(
    request: Request, image: UploadFile, file_service: FileUploadService = Depends()
) -> UserResponse:
    updated_user = await file_service.user_profile_image_upload(request.state.user, image)

    return UserResponse(
        id=updated_user.id,
        username=updated_user.username,
        age=updated_user.age,
        gender=updated_user.gender,
        profile_image_url=updated_user.profile_image_url,
    )