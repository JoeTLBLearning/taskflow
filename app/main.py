"""TaskFlow : une petite API de gestion de tâches, support du projet DevOps."""

import os
import uuid
from functools import lru_cache

import redis
from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse
from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel, Field

APP_VERSION = os.getenv("APP_VERSION", "dev")
TASKS_KEY = "taskflow:tasks"

app = FastAPI(title="TaskFlow", version=APP_VERSION)

# Expose /metrics au format Prometheus (nombre de requêtes, latence, codes HTTP).
Instrumentator().instrument(app).expose(app, include_in_schema=False)

# Métrique métier : nombre de tâches créées depuis le démarrage.
TASKS_CREATED = Counter("taskflow_tasks_created_total", "Nombre de tâches créées")


class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class Task(TaskIn):
    id: str
    done: bool = False


@lru_cache
def _redis_client() -> redis.Redis:
    """Un seul client Redis par processus, configuré par variables d'environnement."""
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        password=os.getenv("REDIS_PASSWORD") or None,
        decode_responses=True,
        socket_connect_timeout=2,
    )


def get_redis() -> redis.Redis:
    return _redis_client()


@app.exception_handler(redis.RedisError)
async def redis_error_handler(request: Request, exc: redis.RedisError) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": "redis unavailable"})


@app.get("/health")
def health() -> dict:
    """Liveness : le processus répond. Ne dépend de rien d'autre."""
    return {"status": "ok"}


@app.get("/ready")
def ready(r: redis.Redis = Depends(get_redis)) -> dict:
    """Readiness : l'API peut servir du trafic seulement si Redis répond.
    Si Redis est injoignable, redis_error_handler renvoie un 503."""
    r.ping()
    return {"status": "ready"}


@app.get("/version")
def version() -> dict:
    return {"version": APP_VERSION}


@app.get("/tasks", response_model=list[Task])
def list_tasks(r: redis.Redis = Depends(get_redis)) -> list[Task]:
    return [Task.model_validate_json(raw) for raw in r.hvals(TASKS_KEY)]


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskIn, r: redis.Redis = Depends(get_redis)) -> Task:
    task = Task(id=uuid.uuid4().hex[:8], title=payload.title)
    r.hset(TASKS_KEY, task.id, task.model_dump_json())
    TASKS_CREATED.inc()
    return task


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: str, r: redis.Redis = Depends(get_redis)) -> Task:
    raw = r.hget(TASKS_KEY, task_id)
    if raw is None:
        raise HTTPException(status_code=404, detail="task not found")
    return Task.model_validate_json(raw)


@app.patch("/tasks/{task_id}/done", response_model=Task)
def complete_task(task_id: str, r: redis.Redis = Depends(get_redis)) -> Task:
    task = get_task(task_id, r)
    task.done = True
    r.hset(TASKS_KEY, task.id, task.model_dump_json())
    return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str, r: redis.Redis = Depends(get_redis)) -> Response:
    if r.hdel(TASKS_KEY, task_id) == 0:
        raise HTTPException(status_code=404, detail="task not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
