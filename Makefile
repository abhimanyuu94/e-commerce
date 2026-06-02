.PHONY: run test docker docker-down lint clean

# Run the Flask app locally
run:
	python app.py

# Run tests with pytest
test:
	pytest tests/

# Build and start Docker containers
docker:
	docker compose up --build

# Stop Docker containers
docker-down:
	docker compose down

# Lint the application code
lint:
	flake8 app.py

# Clean up Python cache files and virtual environment
clean:
	rm -rf __pycache__ .venv venv
	find . -name "*.pyc" -delete
