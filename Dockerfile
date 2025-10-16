# AutoBoros.ai Production Dockerfile - Latest Best Practices
# Multi-stage build for optimized production image

# =============================================================================
# Stage 1: Builder - Install dependencies and build artifacts
# =============================================================================
FROM python:3.12-slim as builder

# Set build arguments
ARG BUILDPLATFORM
ARG TARGETPLATFORM
ARG BUILD_DATE
ARG VCS_REF
ARG VERSION

# Add metadata labels
LABEL maintainer="AutoBoros.ai <dev@autoboros.ai>" \
      org.opencontainers.image.title="AutoBoros.ai" \
      org.opencontainers.image.description="AI-powered business automation platform" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.created="${BUILD_DATE}" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.vendor="AutoBoros.ai" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.url="https://autoboros.ai" \
      org.opencontainers.image.documentation="https://docs.autoboros.ai" \
      org.opencontainers.image.source="https://github.com/autoboros/autoboros"

# Install system dependencies for building
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    gcc \
    g++ \
    git \
    libpq-dev \
    libffi-dev \
    libssl-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Upgrade pip and install wheel
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# =============================================================================
# Stage 2: Runtime - Minimal production image
# =============================================================================
FROM python:3.12-slim as runtime

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PATH="/opt/venv/bin:$PATH" \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install runtime dependencies only
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libpq5 \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean \
    && apt-get autoremove -y

# Create non-root user with specific UID/GID for security
RUN groupadd -r -g 1001 autoboros && \
    useradd -r -g autoboros -u 1001 -d /app -s /bin/bash autoboros

# Create app directory and set permissions
WORKDIR /app
RUN mkdir -p /app/logs /app/data /app/web/static /app/web/templates && \
    chown -R autoboros:autoboros /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Copy application code
COPY --chown=autoboros:autoboros . .

# Create necessary directories and set permissions
RUN chmod -R 755 /app && \
    chmod -R 644 /app/web/static /app/web/templates

# Switch to non-root user
USER autoboros

# Health check with proper timeout and retry logic
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

# Expose port
EXPOSE 8000

# Use exec form for proper signal handling
CMD ["python", "-m", "uvicorn", "web.app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4", "--access-log", "--log-level", "info"]