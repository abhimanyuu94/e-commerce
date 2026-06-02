# E-Commerce Learning Project

A hands-on project to learn Python, Flask, PostgreSQL, Docker, Git, GitHub, and Jenkins CI/CD by building a real e-commerce API from scratch. Each step introduces a new technology so you can understand how modern web applications are built, tested, containerized, and deployed.

---

## Project Structure

```
ecommerce-app/
├── .dockerignore         # Files excluded from Docker build context
├── .env.example          # Template for environment variables
├── .gitignore            # Git ignore rules
├── app.py                # Flask application (models + routes + validation)
├── docker-compose.yml    # Multi-service orchestration (web, db, adminer, redis)
├── Dockerfile            # Multi-stage Docker image definition
├── Jenkinsfile           # CI/CD pipeline-as-code (5 stages)
├── README.md             # You are here
├── requirements.txt      # Python dependencies
├── scripts/
│   └── setup.ps1         # Educational PowerShell setup script
└── tests/
    └── test_app.py       # Pytest test suite (12+ tests)
```

---

## Quick Start

Choose one of three ways to run the app:

### a) Python only (SQLite)

```bash
pip install -r requirements.txt
python app.py
# -> http://localhost:5000
```

### b) Docker Compose (PostgreSQL)

```bash
docker compose up --build
# -> http://localhost:5000
```

### c) Docker Compose dev mode (hot-reload)

```bash
docker compose --profile dev up --build
# -> http://localhost:5000
```

---

## API Reference

### Products

| Method | Endpoint                    | Description              | Request Body                                  | Response        |
|--------|-----------------------------|--------------------------|-----------------------------------------------|-----------------|
| GET    | `/products`                 | List all products        | —                                             | 200 + array     |
| GET    | `/products/search?q=`       | Search products by name/description | —                                  | 200 + array     |
| GET    | `/products/<id>`            | Get a single product     | —                                             | 200 / 404       |
| POST   | `/products`                 | Create a product         | `{name, price, description?, stock?}`         | 201 / 400       |
| PUT    | `/products/<id>`            | Update a product         | `{name?, price?, description?, stock?}`       | 200 / 404       |
| DELETE | `/products/<id>`            | Delete a product         | —                                             | 200 / 404       |

### Orders

| Method | Endpoint                 | Description              | Request Body                      | Response        |
|--------|--------------------------|--------------------------|-----------------------------------|-----------------|
| GET    | `/orders`                | List all orders          | —                                 | 200 + array     |
| GET    | `/orders/<id>`           | Get a single order       | —                                 | 200 / 404       |
| POST   | `/orders`                | Create an order          | `{customer_name, total?}`        | 201 / 400       |
| PUT    | `/orders/<id>`           | Update an order          | `{customer_name?, status?, total?}` | 200 / 404       |
| DELETE | `/orders/<id>`           | Delete an order          | —                                             | 200 / 404       |
| POST   | `/orders/<id>/items`     | Add item to order        | `{product_id, quantity}`                      | 201 / 400 / 404 |

### Other

| Method | Endpoint | Description       | Response  |
|--------|----------|-------------------|-----------|
| GET    | `/`      | API home / health | 200       |

---

## Step-by-Step Learning Roadmap

### Step 1 — Python & Flask CRUD

**Concepts:** Flask routes, HTTP methods (GET/POST/PUT/DELETE), JSON request/response, in-memory vs database storage.

Start by reading `app.py`. Notice how each endpoint is a function with a decorator. The `Product` and `Order` models define the database schema. Data flows: HTTP request → Flask route → SQLAlchemy ORM → SQLite database → JSON response.

➡ **Try changing the `stock` field from integer to float** — see what breaks and fix it.

### Step 2 — PostgreSQL with SQLAlchemy

**Concepts:** ORM vs raw SQL, connection strings (`DATABASE_URL`), database migrations, model relationships.

SQLAlchemy abstracts the database so you can swap SQLite for PostgreSQL by changing one environment variable. The models (`Product`, `Order`) are plain Python classes. Flask-Migrate tracks schema changes.

➡ **Set `DATABASE_URL` to a local PostgreSQL instance** and run the app. Notice that no code changes are needed.

### Step 3 — Docker & Containerization

**Concepts:** Dockerfile layers (multi-stage builds), images vs containers, `docker-compose` for multi-service orchestration, volumes for data persistence, health checks.

The `Dockerfile` uses a two-stage build: a builder stage installs dependencies into a virtual environment, and a runtime stage copies only what's needed. `docker-compose.yml` ties together Flask, PostgreSQL, Adminer (web DB client), and an optional Redis cache.

➡ **Add a third service** — e.g., `pgadmin` — to `docker-compose.yml` for another database admin UI.

### Step 4 — Git & GitHub

**Concepts:** Repositories, branching, commits, pull requests, `.gitignore`, collaboration workflows.

Use feature branches for each step (`step-1-basic-crud`, `step-2-postgres`, `step-3-docker`) and merge them to `main` via Pull Requests. This mirrors real team workflows.

➡ **Create branches for each learning step** and practice the PR workflow with a partner.

### Step 5 — Testing with pytest

**Concepts:** Test fixtures, assertions, edge cases, CI integration, in-memory databases for speed.

The `tests/test_app.py` file uses an in-memory SQLite database so tests run fast without external dependencies. Each test function targets one behavior — happy paths, missing fields (400), and not-found (404).

➡ **Add a test for updating an order status** and verify the pipeline catches regressions.

### Step 6 — Jenkins & CI/CD Pipeline

**Concepts:** Pipeline-as-code, automated stages (lint → test → build → deploy), continuous integration and deployment.

The `Jenkinsfile` defines 5 stages: Checkout → Install Dependencies → Lint (flake8) → Test (pytest) → Build Docker → Deploy. Every push triggers the pipeline; pushes to `main` also deploy.

➡ **Break a test on purpose** and push to see Jenkins mark the build as failed.

---

## Docker Commands Cheat Sheet

| Command | What it does |
|---------|-------------|
| `docker build -t name .` | Build an image from a Dockerfile |
| `docker images` | List all images on your machine |
| `docker run -p 5000:5000 name` | Run a container from an image |
| `docker ps` | List running containers |
| `docker ps -a` | List all containers (including stopped) |
| `docker stop <id>` | Stop a running container |
| `docker rm <id>` | Remove a stopped container |
| `docker rmi <name>` | Remove an image |
| `docker compose up --build` | Build and start all services |
| `docker compose up -d` | Start all services in the background |
| `docker compose down` | Stop and remove all containers |
| `docker compose down -v` | Stop and remove containers + volumes |
| `docker compose logs -f` | Follow log output from all services |
| `docker exec -it <id> sh` | Open a shell inside a running container |
| `docker system prune -a` | Remove all unused images, containers, networks |

---

## Git Commands Cheat Sheet

| Command | What it does |
|---------|-------------|
| `git init` | Initialize a new Git repository |
| `git status` | See changed and unstaged files |
| `git add -A` | Stage all changes for commit |
| `git commit -m "message"` | Commit staged changes with a message |
| `git log --oneline` | View commit history (compact) |
| `git diff` | See unstaged changes line by line |
| `git branch` | List branches (active one is marked) |
| `git checkout -b <name>` | Create and switch to a new branch |
| `git checkout <name>` | Switch to an existing branch |
| `git merge <branch>` | Merge a branch into the current branch |
| `git remote add origin <url>` | Link local repo to a GitHub remote |
| `git push -u origin main` | Push and set upstream tracking |
| `git push` | Push commits to the remote |
| `git pull` | Pull latest commits from the remote |
| `git clone <url>` | Clone a remote repository locally |

---

## Exercises

1. **Add pagination** to `GET /products` — accept `?page=1&per_page=10` query params and return only that slice.
2. **Create an `OrderItem` model** with `product_id`, `order_id`, and `quantity` — then add `POST /orders/<id>/items` to add items to an order.
3. **Add a search endpoint** `GET /products/search?q=laptop` that filters products by name (case-insensitive `LIKE` query).
4. **Write a GitHub Actions workflow** (`.github/workflows/ci.yml`) that mirrors the Jenkins pipeline — run tests on every push.
5. **Add JWT authentication** — protect all `/orders` routes so only authenticated users can create or view orders.
6. **Deploy to a cloud platform** (Render, Railway, or a VPS) using the Docker image built in Step 3.

---

## What You'll Learn

| Technology | What You'll Know |
|-----------|------------------|
| **Python / Flask** | Routing, request handling, JSON serialization, error responses |
| **SQLAlchemy** | ORM models, database sessions, querying, migrations with Flask-Migrate |
| **PostgreSQL** | Running Postgres, connection strings, data persistence with Docker volumes |
| **Docker** | Multi-stage Dockerfiles, image layering, compose for multi-service apps |
| **Git & GitHub** | Branching strategies, commits, pull requests, `.gitignore` best practices |
| **pytest** | Test fixtures, in-memory databases, assertion messages, edge case coverage |
| **Jenkins** | Pipeline-as-code with `Jenkinsfile`, automated CI/CD stages, build artifacts |
| **CRUD API Design** | Resource modeling, RESTful conventions, status codes, input validation |
