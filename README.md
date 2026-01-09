# 🌤️ Weather Check App - DevOps Portfolio Project

A production-grade containerized weather application with a complete CI/CD pipeline demonstrating modern DevOps practices.

## 🎯 Project Goals

This project demonstrates:
- ✅ **Infrastructure as Code (IaC)** - Dockerfile, docker-compose.yml
- ✅ **Containerization** - Multi-stage Docker builds
- ✅ **CI/CD Pipeline** - Automated build, test, and deployment
- ✅ **Security** - Non-root containers, vulnerability scanning
- ✅ **Best Practices** - Code linting, health checks, proper logging

---

## 🏗️ Architecture

```
┌─────────────┐
│   GitHub    │ (Webhook triggers on push)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Jenkins   │ (Reads Jenkinsfile)
└──────┬──────┘
       │
       ├──► Lint Code (flake8, pylint)
       ├──► Build Docker Image (Multi-stage)
       ├──► Security Scan (Trivy)
       ├──► Run Tests (Health checks)
       ├──► Push to Registry (Docker Hub)
       └──► Deploy Container
              │
              ▼
       ┌──────────────┐
       │ Weather App  │ (Running on port 5001) #in Apple port 5000 is used by Apple AirPlay
       └──────────────┘
```

---

## 📦 Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Application** | Python (Flask) | Web framework |
| **Containerization** | Docker | Application packaging |
| **CI/CD** | Jenkins | Automation server |
| **Security Scanning** | Trivy | Vulnerability detection |
| **Code Quality** | flake8, pylint | Linting and code analysis |
| **Web Server** | Gunicorn | Production WSGI server |
| **Version Control** | Git/GitHub | Source code management |

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose installed
- OpenWeatherMap API key ([Get free key](https://openweathermap.org/api))

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/weather-app.git
cd weather-app
```

### 2. Build and Run Locally
```bash
# Build the image
docker build -t weather-app:v1 .

# Run the container
docker run -d \
  -p 5000:5000 \
  -e WEATHER_API_KEY=your_api_key_here \
  --name weather-app \
  weather-app:v1

# Access at http://localhost:5000
```

### 3. Start Jenkins Environment
```bash
# Start Jenkins and Portainer
docker-compose up -d

# Get Jenkins initial password
docker exec jenkins-server cat /var/jenkins_home/secrets/initialAdminPassword

# Access Jenkins at http://localhost:8080
# Access Portainer at http://localhost:9000
```

---

## 🔧 Jenkins Setup

### 1. Install Required Plugins
- Docker Pipeline
- GitHub Integration
- Credentials Binding

### 2. Configure Credentials
Go to **Jenkins → Manage Jenkins → Credentials → Add**

**Add Docker Hub credentials:**
- ID: `dockerhub-credentials`
- Username: Your Docker Hub username
- Password: Your Docker Hub password

**Add Weather API Key:**
- ID: `weather-api-key`
- Secret: Your OpenWeatherMap API key

### 3. Create Pipeline Job
1. New Item → Pipeline
2. Configure GitHub webhook (or poll SCM)
3. Pipeline Definition: **Pipeline script from SCM**
4. SCM: Git
5. Repository URL: Your GitHub repo
6. Script Path: `Jenkinsfile`

---

## 📁 Project Structure

```
weather-app/
├── app.py                  # Flask application
├── requirements.txt        # Python dependencies
├── Dockerfile             # Multi-stage build definition
├── .dockerignore          # Build context optimization
├── Jenkinsfile            # CI/CD pipeline definition
├── docker-compose.yml     # Jenkins infrastructure
└── README.md              # This file
```

---

## 🐳 Dockerfile Explained

**Multi-Stage Build Benefits:**
- **Builder Stage**: Installs build tools (gcc) - ~500MB
- **Production Stage**: Only runtime dependencies - ~200MB
- **Result**: 60% smaller image, better security

**Security Features:**
- Non-root user (UID 1000)
- Minimal base image (python:3.11-slim)
- Health checks for monitoring
- No cache directories

---

## 🔄 CI/CD Pipeline Stages

| Stage | Purpose | Tools |
|-------|---------|-------|
| **Checkout** | Clone source code | Git |
| **Linting** | Code quality check | flake8, pylint |
| **Build** | Create Docker image | Docker |
| **Security Scan** | Find vulnerabilities | Trivy |
| **Test** | Verify functionality | curl, health checks |
| **Push** | Upload to registry | Docker Hub |
| **Deploy** | Run container | Docker |
| **Cleanup** | Remove old images | Docker |

---

## 🔒 Security Highlights

1. **Container Security**
   - Runs as non-root user (`appuser`)
   - Minimal attack surface (slim base image)
   - No unnecessary packages

2. **Image Scanning**
   - Trivy scans for CVEs
   - Fails on HIGH/CRITICAL vulnerabilities

3. **Secrets Management**
   - API keys via environment variables
   - Jenkins credentials store

4. **Network Isolation**
   - Custom Docker network
   - Exposed ports minimal

---

## 📊 Monitoring & Health Checks

### Health Endpoint
```bash
curl http://localhost:5000/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-09T10:30:00",
  "service": "weather-app"
}
```

### Docker Health Check
- Interval: Every 30 seconds
- Timeout: 10 seconds
- Retries: 3 attempts
- Auto-restart on failure

---

## 🧪 Testing

### Manual Testing
```bash
# Health check
curl http://localhost:5000/health

# Get weather for London
curl "http://localhost:5000/api/weather?city=London"

# View logs
docker logs weather-app

# Check container health
docker inspect --format='{{.State.Health.Status}}' weather-app
```

### Automated Testing (in Pipeline)
- Endpoint availability tests
- Health check validation
- Response format verification

---

## 🎓 Interview Talking Points

### Why Multi-Stage Builds?
"I used multi-stage builds to optimize the container image. The builder stage handles compilation with necessary tools like gcc, but the production stage only contains runtime dependencies. This reduces the final image size by 60%, improves security by minimizing the attack surface, and speeds up deployment."

### Why Non-Root User?
"Running containers as root violates the principle of least privilege. I created a dedicated user with UID 1000 to minimize the impact of potential container breakouts. Even if an attacker compromises the application, they won't have root access."

### Why Docker-out-of-Docker (DooD)?
"I mounted the Docker socket instead of using Docker-in-Docker because it's more efficient and simpler. Jenkins can build images using the host's Docker daemon without nested virtualization overhead. This is the industry-standard approach for CI/CD systems."

### Why Trivy for Security Scanning?
"Trivy is fast, accurate, and integrates easily into CI/CD pipelines. It scans for OS package vulnerabilities and application dependencies, providing actionable security insights without manual intervention."

---

## 🔄 Continuous Improvement

Future enhancements:
- [ ] Kubernetes deployment (Helm charts)
- [ ] Prometheus monitoring integration
- [ ] Grafana dashboards
- [ ] Unit tests with pytest
- [ ] Integration tests
- [ ] Blue-green deployment strategy
- [ ] Automated rollback on failure

---

## 📚 Resources

- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [Jenkins Pipeline Syntax](https://www.jenkins.io/doc/book/pipeline/syntax/)
- [Trivy Documentation](https://aquasecurity.github.io/trivy/)
- [12-Factor App Methodology](https://12factor.net/)

---

## 🤝 Contributing

This is a portfolio project, but suggestions are welcome!

1. Fork the repository
2. Create feature branch (`git checkout -b feature/improvement`)
3. Commit changes (`git commit -m 'Add improvement'`)
4. Push to branch (`git push origin feature/improvement`)
5. Open Pull Request

---

## 📄 License

This project is for educational and portfolio purposes.

---

## 👤 Author

**Your Name**
- Portfolio: [yourportfolio.com](https://yourportfolio.com)
- LinkedIn: [linkedin.com/in/yourprofile](https://linkedin.com/in/yourprofile)
- GitHub: [@yourusername](https://github.com/yourusername)

---

**Built with ❤️ to demonstrate DevOps expertise**
