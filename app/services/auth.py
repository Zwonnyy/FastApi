# app/services/auth.py

from fastapi import HTTPException, Request, Response, status

from app.models.users import User
from app.services.jwt import JWTService
from starlette.middleware.base import BaseHTTPMiddleware


class AuthService:
    def __init__(self) -> None:
        self.jwt_service = JWTService()

    def login(self, username: str, password: str) -> Response:
        user = User.authenticate(username, password)
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")

        access_token = self.jwt_service.create_access_token(data={"user_id": user.id})
        refresh_token = self.jwt_service.create_refresh_token(data={"user_id": user.id})

        response = self._get_login_response(access_token, refresh_token)

        return response

    def _get_login_response(self, access_token: str, refresh_token: str) -> Response:
        response = Response(status_code=204)
        self.jwt_service.attach_jwt_token_in_response_cookie(access_token, refresh_token, response)
        return response

    def get_current_user(self, request: Request) -> Request:
        access_token = request.cookies.get("access_token")
        if not access_token:
            raise HTTPException(status_code=401, detail="Unauthorized.")

        decoded = self.jwt_service._decode(access_token)

        user = User.get(id=decoded["user_id"])
        if not user:
            raise HTTPException(status_code=401, detail="Unauthorized.")

        request.state.user = user

        return request


class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        # 요청 전 처리
        token = request.headers.get("Authorization")
        if not token:
            return Response("Unauthorized", status_code=401)

        # 다음 미들웨어 또는 실제 엔드포인트 실행
        response = await call_next(request)

        # 요청 후 처리 (필요 시)
        return response
