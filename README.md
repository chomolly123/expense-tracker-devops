# Cloud-Native Expense Tracker with Automated Jenkins CI/CD

A full-stack, 3-tier **Expense Tracking Web Application** built with **Python (Flask)**, **PostgreSQL**, and **Nginx**, containerized with **Docker Compose**, and deployed automatically to an **AWS EC2** instance using a declarative **Jenkins CI/CD pipeline**.

## Architecture

```text
Developer (git push) ──▶ GitHub ──▶ Jenkins CI/CD (AWS EC2)
                                          │
                 ┌────────────────────────┼────────────────────────┐
                 ▼                        ▼                        ▼
        1. Build Docker Image    2. Run Pytest Suite     3. Deploy via Compose
                                                                   │
                                                                   ▼
Client Browser (Port 80) ──▶ Nginx Reverse Proxy ──▶ Flask REST API ──▶ PostgreSQL 16 (Persistent Volume)
```

### Tech Stack
- **Frontend & Reverse Proxy:** HTML5, CSS3, Vanilla JavaScript served by **Nginx Alpine**
- **Backend REST API:** **Python 3.11** & **Flask (`3.0.3`)**
- **Database:** **PostgreSQL 16 Alpine** with persistent Docker volumes (`expense_pgdata`)
- **Testing:** Automated unit and validation tests with **Pytest (`8.3.3`)**
- **Containerization:** **Docker** & **Docker Compose v2**
- **CI/CD & Cloud Hosting:** **Jenkins** running natively on **AWS EC2 (Ubuntu 24.04 LTS)**

## Project Structure

```text
expense-tracker-devops/
├── app.py                 # Flask REST API & PostgreSQL database logic
├── test_app.py            # Automated pytest unit tests
├── requirements.txt       # Pinned Python dependencies
├── Dockerfile             # Lightweight Python 3.11 container image definition
├── docker-compose.yml     # 3-tier orchestration, healthchecks, and named volumes
├── Jenkinsfile            # Declarative 5-stage CI/CD pipeline
├── frontend/
│   └── index.html         # Single-page Expense Tracker web interface
├── nginx/
│   └── default.conf       # Reverse proxy and static file routing rules
└── .gitignore             # Excludes local virtual environments, caches, and .env
```

## CI/CD Pipeline Stages (`Jenkinsfile`)

Every build triggered in Jenkins executes five automated stages:
1. **Checkout Code:** Pulls the latest commit from the `main` branch on GitHub.
2. **Build Docker Image:** Builds a versioned Flask API image tagged with `${BUILD_NUMBER}`.
3. **Run Unit Tests:** Executes `pytest` inside an isolated container built from the new image.
4. **Deploy Application:** Updates the 3-tier stack on port `80` using `docker compose up -d --build`.
5. **Smoke Test:** Verifies the live deployment via `curl -f http://localhost/api/health`.

## Running Locally

### Prerequisites
- Docker & Docker Compose v2

### Quick Start
1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd expense-tracker-devops
   ```

2. **Start the application stack:**
   ```bash
   docker compose up -d --build
   ```

3. **Open the app in your browser:**
   - Web UI: `http://localhost:8085`
   - Health Check: `http://localhost:8085/api/health`

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service health check |
| `GET` | `/api/expenses` | Retrieve all expenses and calculated total |
| `POST` | `/api/expenses` | Add a new expense (`title`, `amount`, `category`) |
| `DELETE` | `/api/expenses/<id>` | Delete an expense by ID |

## Cloud Deployment Setup (AWS EC2 + Jenkins)

1. Provision an **Ubuntu 24.04 EC2 instance** with inbound ports **22** (SSH), **80** (HTTP App), and **8080** (Jenkins UI) open.
2. Install **Docker**, **Docker Compose v2**, and **Jenkins**, and add the `jenkins` user to the `docker` group (`sudo usermod -aG docker jenkins`).
3. Create a Jenkins **Pipeline** job configured with **Pipeline script from SCM** pointing to this repository (`*/main`).
4. *(Optional)* Configure a **GitHub Webhook** (`http://<EC2_PUBLIC_IP>:8080/github-webhook/`) for zero-click deployments on every `git push`.
