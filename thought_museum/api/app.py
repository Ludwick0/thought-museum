import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Callable

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from ..core import (
    DEFAULT_STORAGE_PATH,
    JsonThoughtStorage,
    StorageError,
    SupabaseThoughtStorage,
    ThoughtService,
    ThoughtStorage,
)
from .auth import (
    AuthenticationError,
    AuthVerifier,
    AuthenticatedUser,
    SupabaseAuthVerifier,
)
from .schemas import (
    ErrorResponse,
    ThoughtInput,
    ThoughtResponse,
    ValidationErrorResponse,
)


bearer_scheme = HTTPBearer(auto_error=False)


def create_app(
    storage_path=DEFAULT_STORAGE_PATH,
    *,
    auth_verifier: AuthVerifier | None = None,
    storage_factory: Callable[[AuthenticatedUser], ThoughtStorage] | None = None,
):
    storage_path = Path(storage_path)

    if storage_factory is None:
        service = ThoughtService(JsonThoughtStorage(storage_path))
    else:
        service = None

    @asynccontextmanager
    async def lifespan(app):
        if service is not None:
            try:
                service.load()
            except StorageError as error:
                raise RuntimeError(
                    f"Could not initialize Thought Museum: {error}"
                ) from error
            app.state.service = service

        app.state.auth_verifier = auth_verifier
        app.state.storage_factory = storage_factory
        yield

        if auth_verifier is not None:
            close = getattr(auth_verifier, "close", None)
            if close is not None:
                close()

    app = FastAPI(
        title="Thought Museum API",
        description="Create and manage thoughts through a persistent API.",
        lifespan=lifespan,
    )

    allowed_origins = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "").split(",")
        if origin.strip()
    ]
    if allowed_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=allowed_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    def get_current_user(
        request: Request,
        credentials: HTTPAuthorizationCredentials | None = Depends(
            bearer_scheme
        ),
    ) -> AuthenticatedUser | None:
        verifier = request.app.state.auth_verifier
        if verifier is None:
            return None
        if credentials is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="An access token is required.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        try:
            return verifier.verify(credentials.credentials)
        except AuthenticationError as error:
            raise HTTPException(
                status_code=error.status_code,
                detail=error.detail,
                headers={"WWW-Authenticate": "Bearer"},
            ) from error

    def get_service(
        request: Request,
        user: AuthenticatedUser | None = Depends(get_current_user),
    ):
        factory = request.app.state.storage_factory
        if factory is None:
            yield request.app.state.service
            return

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="An access token is required.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        storage = factory(user)
        try:
            yield ThoughtService(storage)
        finally:
            close = getattr(storage, "close", None)
            if close is not None:
                close()

    def user_id(user: AuthenticatedUser | None) -> str | None:
        return user.id if user is not None else None

    def save(service: ThoughtService, user: AuthenticatedUser | None) -> None:
        service.save(user_id=user_id(user))

    @app.exception_handler(StorageError)
    async def storage_error_handler(request: Request, error: StorageError):
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"detail": str(error)},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request,
        error: RequestValidationError,
    ):
        errors = jsonable_encoder(error.errors())
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={
                "detail": errors[0]["msg"] if errors else "Invalid request.",
                "errors": errors,
            },
        )
    @app.get("/", 
    response_model=list[ThoughtResponse], 
    responses={401: {"model": ErrorResponse}})

    @app.get(
        "/thoughts",
        response_model=list[ThoughtResponse],
        responses={401: {"model": ErrorResponse}},
    )
    def list_thoughts(
        service: ThoughtService = Depends(get_service),
        user: AuthenticatedUser | None = Depends(get_current_user),
    ):
        return service.list_thoughts(user_id=user_id(user))

    @app.post(
        "/thoughts",
        response_model=ThoughtResponse,
        status_code=status.HTTP_201_CREATED,
        responses={
            401: {"model": ErrorResponse},
            422: {"model": ValidationErrorResponse},
        },
    )
    def create_thought(
        thought: ThoughtInput,
        service: ThoughtService = Depends(get_service),
        user: AuthenticatedUser | None = Depends(get_current_user),
    ):
        created = service.create_thought(
            thought.title,
            thought.content,
            user_id=user_id(user),
        )
        save(service, user)
        return created

    @app.get(
        "/thoughts/{thought_id}",
        response_model=ThoughtResponse,
        responses={
            401: {"model": ErrorResponse},
            404: {"model": ErrorResponse},
        },
    )
    def view_thought(
        thought_id: int,
        service: ThoughtService = Depends(get_service),
        user: AuthenticatedUser | None = Depends(get_current_user),
    ):
        thought = service.view_thought(
            thought_id,
            user_id=user_id(user),
        )
        if thought is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Thought not found.",
            )
        return thought

    @app.put(
        "/thoughts/{thought_id}",
        response_model=ThoughtResponse,
        responses={
            401: {"model": ErrorResponse},
            404: {"model": ErrorResponse},
            422: {"model": ValidationErrorResponse},
        },
    )
    def edit_thought(
        thought_id: int,
        thought: ThoughtInput,
        service: ThoughtService = Depends(get_service),
        user: AuthenticatedUser | None = Depends(get_current_user),
    ):
        edited = service.edit_thought(
            thought_id,
            thought.title,
            thought.content,
            user_id=user_id(user),
        )
        if edited is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Thought not found.",
            )
        save(service, user)
        return edited

    @app.delete(
        "/thoughts/{thought_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        responses={
            401: {"model": ErrorResponse},
            404: {"model": ErrorResponse},
        },
    )
    def delete_thought(
        thought_id: int,
        service: ThoughtService = Depends(get_service),
        user: AuthenticatedUser | None = Depends(get_current_user),
    ):
        deleted = service.delete_thought(
            thought_id,
            user_id=user_id(user),
        )
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Thought not found.",
            )
        save(service, user)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return app


def create_supabase_app(
    supabase_url: str,
    supabase_key: str,
    *,
    auth_verifier: AuthVerifier | None = None,
):
    verifier = auth_verifier or SupabaseAuthVerifier(
        supabase_url,
        supabase_key,
    )

    def storage_factory(user: AuthenticatedUser):
        return SupabaseThoughtStorage(
            supabase_url,
            supabase_key,
            user.access_token,
        )

    return create_app(
        auth_verifier=verifier,
        storage_factory=storage_factory,
    )


app = create_app()
