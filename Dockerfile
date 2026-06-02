# Stage 1: builder — install dependencies in a virtual environment
FROM python:3.12-slim AS builder

# Set working directory inside the container
WORKDIR /app

# Copy only requirements first to leverage Docker layer caching
COPY requirements.txt .

# Install dependencies into a virtual environment to keep the runtime image small
RUN python -m venv /venv && \
    /venv/bin/pip install --no-cache-dir -r requirements.txt

# Stage 2: runtime — copy only what's needed from builder
FROM python:3.12-slim AS runtime

# Copy the virtual environment (with all installed deps) from the builder stage
COPY --from=builder /venv /venv

# Make sure scripts in the virtual env are on PATH
ENV PATH="/venv/bin:$PATH"

# Set the working directory
WORKDIR /app

# Copy the application code
COPY . .

# Expose the port the app runs on
EXPOSE 5000

# Run the app with gunicorn in production
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
