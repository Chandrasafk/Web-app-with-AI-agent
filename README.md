**AI Powered Task Manager Web App project** -

A containerized Flask task management web application paired with a Gemini-powered '/chat' agent API, fronted by Nginx, backed by AWS RDS (MySQL), provisioned with Terraform, and delivered via a 4-stage GitLab CI/CD pipeline.

**Workflow** -
Client / curl
      │
      ▼ :80
    nginx  (Reverse proxy)
      ├── /      ──►  taskmanager (Flask app:app :8000) ──► AWS RDS (MySQL via PyMySQL)
      └── /chat  ──►  agent       (Flask api:app :8001) ──► Gemini API + FLASK_BASE_URL

**Services** -
1. nginx: Exposes port 80 and routes / to taskmanager and /chat to agent.
2. taskmanager: Flask application (app:app on port 8000) handling task CRUD and MySQL persistence via PyMySQL.
3. agent: Flask API (api:app on port 8001, /health and /chat) wrapping run_agent from agent and calling FLASK_BASE_URL (http://taskmanager:8000) when bridging task operations.

Registry & Tagging: Images are built and pushed to Docker Hub using ${DOCKERHUB_USERNAME}/<repo>:${IMAGE_TAG:-latest}, with CI deploying commit-SHA tags ($CI_COMMIT_SHORT_SHA).

**Tech Stack** -
Backend & API: Python, Flask, PyMySQL
AI Layer: Gemini API (GEMINI_API_KEY, GEMINI_MODEL), custom Python run_agent tool-calling service
Reverse Proxy & Containers: Nginx, Docker, Docker Compose (compose.yaml), Docker Hub
CI/CD & Testing: GitLab CI/CD (.gitlab-ci.yml), flake8 (.flake8, max-line-length = 120), pytest with mocked AI calls (requirements-dev.txt), docker:29-dind, Alpine SSH/SCP deploy
Cloud & IaC: Terraform, AWS EC2, AWS RDS (MySQL)

**GitLab CI/CD Pipeline** -
1. lint: Runs flake8 against .flake8.
2. test: Runs pytest with mocked AI calls (no live Gemini requests).
3. build: Builds and pushes Docker images to Docker Hub via docker:29-dind using masked/protected CI/CD variables (DOCKERHUB_USERNAME, DOCKERHUB_TOKEN).
4. deploy (deploy_ec2): Uses Alpine SSH/SCP with file-based $EC2_SSH_KEY to copy compose.yaml, write ~/app/.env (umask 077) from CI/CD variables (GEMINI_API_KEY, GEMINI_MODEL, FLASK_BASE_URL, DB_HOST, DB_USER, DB_PASSWORD), pull $CI_COMMIT_SHORT_SHA, and run docker compose up -d.

Required GitLab CI/CD variables: DOCKERHUB_USERNAME, DOCKERHUB_TOKEN, GEMINI_API_KEY, GEMINI_MODEL, FLASK_BASE_URL, DB_HOST, DB_USER, DB_PASSWORD, EC2_HOST, EC2_SSH_KEY.

**Interacting with the app** -
# Check web UI
curl -i http://<EC2_PUBLIC_IP>/

# Chat with the agent
curl -X POST http://<EC2_PUBLIC_IP>/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "List my tasks"}'

**Booting up the application** -
1. Provision Amazon Linux EC2, MySQL RDS in AWS via terraform plan, apply.
2. Keep ready an API key from Gemini AI studio, DockerHub credentials.
3. Update the EC2_HOST, DB_HOST CI/CD variables in GitLab after EC2, RDS are up and running. Also update GEMINI_MODEL=gemini-3.5-flash-lite and FLASK_BASE_URL=http://taskmanager:8000 CI/CD variables.
4. SSH to the instance and download MariaDB CLI Client so a new database can be created along with a table. Below are the queries -
   sudo dnf install -y mariadb105
   mysql --version
   mysql -h <YOUR_RDS_ENDPOINT> -P 3306 -u <DB_USER> -p
   CREATE DATABASE IF NOT EXISTS taskmanager;
   USE taskmanager;
   CREATE TABLE IF NOT EXISTS tasks (
   id INT AUTO_INCREMENT PRIMARY KEY,
   title VARCHAR(255) NOT NULL);
   SHOW TABLES;
   DESCRIBE tasks;
   EXIT;
5. Run the CI/CD pipeline to bring up the application(deploy_ec2 job is run manually)

**Teardown** -
# On EC2
cd ~/app && docker compose down -v

# Locally (Terraform directory)
terraform plan -destroy
terraform destroy
