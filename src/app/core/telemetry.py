from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from prometheus_fastapi_instrumentator import Instrumentator

from app.core.config import settings


def setup_telemetry(app: FastAPI) -> None:
    # Prometheus metrics (/metrics)
    Instrumentator().instrument(app).expose(app, include_in_schema=True, tags=["Observability"])

    # OpenTelemetry tracing
    resource = Resource.create(attributes={"service.name": settings.app_name})
    provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(provider)

    FastAPIInstrumentor.instrument_app(app)
    RedisInstrumentor().instrument()
