from __future__ import annotations
import logging
from backend.app.core.config import settings

logger = logging.getLogger("ashkanerp.otel")


def configure_otel(app):
    if not settings.otel_enabled:
        return {"enabled": False, "provider": "disabled"}
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
        from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
        resource = Resource.create({"service.name": settings.otel_service_name, "service.version": "1.0.0"})
        provider = TracerProvider(resource=resource)
        exporter_name = "console"
        if settings.otel_exporter_otlp_endpoint:
            try:
                from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
                provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=settings.otel_exporter_otlp_endpoint)))
                exporter_name = "otlp-http"
            except Exception:
                logger.exception("OTLP exporter could not be initialized; using console exporter")
                provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
        else:
            provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
        trace.set_tracer_provider(provider)
        FastAPIInstrumentor.instrument_app(app, excluded_urls="/metrics,/api/v1/observability.*")
        return {"enabled": True, "provider": exporter_name, "service_name": settings.otel_service_name}
    except Exception:
        logger.exception("OpenTelemetry initialization failed")
        return {"enabled": False, "provider": "error"}
