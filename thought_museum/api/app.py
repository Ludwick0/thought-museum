from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response, status

from ..core import DEFAULT_STORAGE_PATH, StorageError, ThoughtManager
from .schemas import ThoughtInput, ThoughtResponse


def create_app(storage_path=DEFAULT_STORAGE_PATH):
    storage_path = Path(storage_path)

    @asynccontextmanager
    async def lifespan(app):
        manager = ThoughtManager()
        try:
            manager.load_thoughts(storage_path)
        except StorageError as error:
            raise RuntimeError(f"Could not initialize Thought Museum: {error}") from error

        app.state.manager = manager
        yield

    app = FastAPI(
        title="Thought Museum API",
        description="Create and manage thoughts through a JSON-backed API.",
        lifespan=lifespan,
    )

    def get_manager(request: Request):
        return request.app.state.manager

    def save(manager):
        try:
            manager.save_thoughts(storage_path)
        except StorageError as error:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=str(error),
            ) from error

    @app.get("/thoughts", response_model=list[ThoughtResponse])
    def list_thoughts(request: Request):
        return get_manager(request).list_thoughts()

    @app.post(
        "/thoughts",
        response_model=ThoughtResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def create_thought(thought: ThoughtInput, request: Request):
        manager = get_manager(request)
        try:
            created = manager.create_thought(thought.title, thought.content)
        except ValueError as error:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(error),
            ) from error

        save(manager)
        return created

    @app.get("/thoughts/{thought_id}", response_model=ThoughtResponse)
    def view_thought(thought_id: int, request: Request):
        thought = get_manager(request).view_thought(thought_id)
        if thought is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Thought not found.",
            )
        return thought

    @app.put("/thoughts/{thought_id}", response_model=ThoughtResponse)
    def edit_thought(
        thought_id: int,
        thought: ThoughtInput,
        request: Request,
    ):
        manager = get_manager(request)
        try:
            edited = manager.edit_thought(
                thought_id,
                thought.title,
                thought.content,
            )
        except ValueError as error:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(error),
            ) from error

        if edited is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Thought not found.",
            )

        save(manager)
        return edited

    @app.delete("/thoughts/{thought_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_thought(thought_id: int, request: Request):
        manager = get_manager(request)
        if not manager.delete_thought(thought_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Thought not found.",
            )

        save(manager)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return app


app = create_app()
