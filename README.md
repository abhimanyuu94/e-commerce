# E-Commerce Learning Project

A hands-on project to learn **Python, Flask, PostgreSQL, Docker, GitHub, and Jenkins CI/CD** by building a real e-commerce API.

---

## Quick Start (Run the app now)

```bash
# Prerequisites: Python 3.12+, Docker Desktop (optional)

# 1. Run with SQLite (no Docker needed)
pip install -r requirements.txt
python app.py
# -> http://localhost:5000

# 2. Run with PostgreSQL via Docker
docker compose up --build
# -> http://localhost:5000
```

### Test the API

```bash
# Create a product
curl -X POST http://localhost:5000/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Laptop","price":999.99,"stock":5}'

# List products
curl http://localhost:5000/products

# Get a product
curl http://localhost:5000/products/1

# Update a product
curl -X PUT http://localhost:5000/products/1 \
  -H "Content-Type: application/json" \
  -d '{"price":899.99}'

# Delete a product
curl -X DELETE http://localhost:5000/products/1

# Orders work the same way (POST/GET/PUT/DELETE /orders)
```

---

## Learning Roadmap (Step by Step)

### Step 1 — Python & Flask CRUD (no database)

**Goal:** Understand Python web basics — routes, HTTP methods, JSON.

- `app.py` defines Flask routes for Products and Orders
- Data stored **in-memory** (SQLite by default)—no PostgreSQL yet
- Every endpoint returns JSON

**Concepts learned:** Flask routing, `@app.route()`, request/response, JSON, CRUD operations, 4 HTTP methods (GET, POST, PUT, DELETE)

```python
# Anatomy of a Flask route (from app.py)
@app.route('/products', methods=['POST'])
def create_product():
    data = request.get_json()
    product = Product(name=data['name'], price=data['price'])
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201
```

➡ **Try changing the `stock` field from integer to float** — see what breaks and fix it.

---

### Step 2 — PostgreSQL with SQLAlchemy

**Goal:** Swap SQLite for a real production database.

- `app.py` uses SQLAlchemy ORM — switch DATABASE_URL anytime
- Models: `Product` (name, price, description, stock) and `Order` (customer_name, status, total)
- With `DATABASE_URL=postgresql://ecommerce:ecommerce@localhost:5432/ecommerce`, it connects to PostgreSQL

**Concepts learned:** ORM vs raw SQL, database models, migrations, connection strings

```python
# Switch between databases by changing one environment variable
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL', 'sqlite:///ecommerce.db'
)
```

➡ **Install PostgreSQL locally** (or use Docker below) and run with the `DATABASE_URL` env var set.

---

### Step 3 — Docker & Docker Compose

**Goal:** Containerize everything — your app + PostgreSQL.

- `Dockerfile` — packages the Python app into a lightweight image
- `docker-compose.yml` — runs **web** (Flask) + **db** (PostgreSQL) together
- Health check ensures PostgreSQL is ready before Flask starts

**Concepts learned:** Images vs containers, Dockerfile layers, multi-service orchestration, volumes for data persistence, port mapping, health checks

```bash
# Build & start both services
docker compose up --build

# Run in background
docker compose up -d

# See running containers
docker ps

# View logs
docker compose logs -f

# Stop everything
docker compose down

# Stop AND delete database volume
docker compose down -v
```

**Key Docker commands cheat sheet:**

| Command | What it does |
|---|---|
| `docker build -t name .` | Build image from Dockerfile |
| `docker images` | List images |
| `docker run -p 5000:5000 name` | Run container from image |
| `docker ps` | List running containers |
| `docker compose up -d` | Start all services in bg |
| `docker compose down` | Stop all services |
| `docker exec -it <id> sh` | Shell into a container |

➡ **Add a third service** — e.g., `adminer` (a web DB client) to the `docker-compose.yml`. Look it up.

---

### Step 4 — GitHub

**Goal:** Version control and collaboration.

```bash
# 1. Create repo on github.com (don't init with README)
# 2. In your project folder:
git init
git add .
git commit -m "Initial commit: e-commerce Flask API"

# 3. Push to GitHub
git remote add origin https://github.com/YOUR_USER/ecommerce-app.git
git branch -M main
git push -u origin main
```

**Branching workflow for learning:**

```
main          ─── product-crud ─── orders ─── dockerize ─── ...
                    ↑                  ↑           ↑
feature branches    Create, edit,      Add order   Add Docker
for each step       PR to main         endpoints   files
```

**Git cheat sheet:**

| Command | What it does |
|---|---|
| `git status` | See changed files |
| `git add -A` | Stage all changes |
| `git commit -m "msg"` | Commit staged changes |
| `git push` | Push commits to GitHub |
| `git pull` | Pull latest from GitHub |
| `git checkout -b branch` | Create & switch to new branch |
| `git merge branch` | Merge branch into current |

➡ **Create branches for each step** — `step-1-basic-crud`, `step-2-postgres`, `step-3-docker` — then merge each to main via Pull Requests.

---

### Step 5 — Jenkins CI/CD

**Goal:** Automate testing, building, and deploying.

The `Jenkinsfile` defines a pipeline with these stages:

```
Checkout → Install Dependencies → Lint → Test → Build Docker → Deploy
```

**Jenkins setup instructions:**

1. Install Jenkins (https://jenkins.io/download)
2. Install plugins: **Pipeline**, **Docker Pipeline**, **Git**
3. Create a **New Item** → **Pipeline**
4. Under **Pipeline** → **Definition**: `Pipeline script from SCM`
5. **SCM**: Git → your repo URL
6. **Script Path**: `Jenkinsfile`

**What each pipeline stage does:**

| Stage | Purpose |
|---|---|
| Checkout | Pulls latest code from Git |
| Install Dependencies | Creates venv, installs requirements |
| Lint | Runs flake8 to check code style |
| Test | Runs pytest (our `tests/test_app.py`) |
| Build Docker | Builds the Docker image |
| Deploy | (main only) Runs `docker compose up -d` |

**Jenkinsfile snippet (from `Jenkinsfile`):**

```groovy
stage('Test') {
    steps {
        sh '. venv/bin/activate && python -m pytest tests/'
    }
}
```

**CI/CD concepts learned:** Continuous Integration (auto-test every push), Continuous Deployment (auto-deploy main branch), pipeline as code, build artifacts (Docker images)

➡ **Make a code change, push to GitHub, watch Jenkins auto-build.** Break a test on purpose and see the pipeline fail.

---

## Project Structure

```
ecommerce-app/
├── app.py              # Flask application (models + routes)
├── Dockerfile          # Docker image definition
├── docker-compose.yml  # Multi-service orchestration
├── Jenkinsfile         # CI/CD pipeline definition
├── requirements.txt    # Python dependencies
├── .gitignore          # Git ignore rules
├── tests/
│   └── test_app.py     # Pytest test suite
└── README.md           # You are here
```

---

## API Reference

### Products

| Method | Endpoint | Description |
|---|---|---|
| GET | `/products` | List all products |
| GET | `/products/:id` | Get one product |
| POST | `/products` | Create product |
| PUT | `/products/:id` | Update product |
| DELETE | `/products/:id` | Delete product |

### Orders

| Method | Endpoint | Description |
|---|---|---|
| GET | `/orders` | List all orders |
| GET | `/orders/:id` | Get one order |
| POST | `/orders` | Create order |
| PUT | `/orders/:id` | Update order |
| DELETE | `/orders/:id` | Delete order |

---

## What You Will Have Learned

After completing all 5 steps, you will understand:

| Technology | You'll Know |
|---|---|
| **Python** | Flask web framework, routes, JSON handling, ORM with SQLAlchemy |
| **PostgreSQL** | Running Postgres, connecting from apps, data persistence with volumes |
| **Docker** | Writing Dockerfiles, docker-compose for multi-service apps, container lifecycle |
| **Git & GitHub** | Repos, branches, commits, pushes, pull requests, .gitignore |
| **Jenkins** | Pipeline-as-code (Jenkinsfile), CI/CD stages, automated testing & deployment |
| **CRUD** | Full Create/Read/Update/Delete pattern in a REST API |

---

## Next Steps & Challenges

- [ ] Add user authentication (JWT tokens)
- [ ] Add `OrderItem` model linking orders to products
- [ ] Write more tests (test error cases, 404s)
- [ ] Deploy to a cloud (AWS EC2, DigitalOcean, Render)
- [ ] Add a frontend (React, Vue, or even just HTML+JS)
- [ ] Add GitHub Actions as an alternative CI/CD to Jenkins
- [ ] Add a Makefile with shortcuts: `make run`, `make test`, `make docker`
