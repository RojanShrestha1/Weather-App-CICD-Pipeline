pipeline {
    agent any
    
    environment {
        // Docker configuration
        DOCKER_IMAGE = 'weather-app'
        DOCKER_TAG = "${BUILD_NUMBER}"
        DOCKER_REGISTRY = 'docker.io'  // Change to your registry
        
        // Application configuration
        APP_NAME = 'weather-app'
        APP_PORT = '5000'
        
        // Credentials (configure these in Jenkins)
        DOCKERHUB_CREDENTIALS = credentials('dockerhub-credentials')
        WEATHER_API_KEY = credentials('weather-api-key')
    }
    
    stages {
        stage('Checkout') {
            steps {
                echo '🔍 Checking out source code...'
                checkout scm
                sh 'ls -la'
            }
        }
        
        stage('Code Linting') {
            steps {
                echo '🔎 Linting Python code...'
                script {
                    // Install linting tools
                    sh '''
                        pip3 install --user flake8 pylint || true
                        export PATH=$PATH:~/.local/bin
                        
                        # Flake8 - Style guide enforcement
                        echo "Running Flake8..."
                        flake8 app.py --max-line-length=120 --exclude=venv || true
                        
                        # Pylint - Code quality checker
                        echo "Running Pylint..."
                        pylint app.py --disable=C0111,C0103 || true
                    '''
                }
            }
        }
        
        stage('Build Docker Image') {
            steps {
                echo '🐳 Building Docker image...'
                script {
                    sh """
                        docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} .
                        docker tag ${DOCKER_IMAGE}:${DOCKER_TAG} ${DOCKER_IMAGE}:latest
                    """
                }
            }
        }
        
        stage('Security Scan') {
            steps {
                echo '🔒 Scanning image for vulnerabilities...'
                script {
                    // Install Trivy if not present
                    sh '''
                        if ! command -v trivy &> /dev/null; then
                            echo "Installing Trivy..."
                            wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | sudo apt-key add -
                            echo "deb https://aquasecurity.github.io/trivy-repo/deb $(lsb_release -sc) main" | sudo tee -a /etc/apt/sources.list.d/trivy.list
                            sudo apt-get update
                            sudo apt-get install -y trivy
                        fi
                    '''
                    
                    // Run security scan
                    sh """
                        trivy image --severity HIGH,CRITICAL ${DOCKER_IMAGE}:${DOCKER_TAG} || true
                    """
                }
            }
        }
        
        stage('Test') {
            steps {
                echo '🧪 Running tests...'
                script {
                    // Start container for testing
                    sh """
                        # Stop any existing test container
                        docker stop ${APP_NAME}-test 2>/dev/null || true
                        docker rm ${APP_NAME}-test 2>/dev/null || true
                        
                        # Run container in detached mode
                        docker run -d \
                            --name ${APP_NAME}-test \
                            -p 5001:5000 \
                            -e WEATHER_API_KEY=${WEATHER_API_KEY} \
                            ${DOCKER_IMAGE}:${DOCKER_TAG}
                        
                        # Wait for app to be ready
                        sleep 10
                        
                        # Test health endpoint
                        curl -f http://localhost:5001/health || exit 1
                        
                        # Test main endpoint
                        curl -f http://localhost:5001/ || exit 1
                        
                        echo "✅ All tests passed!"
                        
                        # Cleanup test container
                        docker stop ${APP_NAME}-test
                        docker rm ${APP_NAME}-test
                    """
                }
            }
        }
        
        stage('Push to Registry') {
            when {
                branch 'main'  // Only push from main branch
            }
            steps {
                echo '📤 Pushing image to Docker Hub...'
                script {
                    sh """
                        echo ${DOCKERHUB_CREDENTIALS_PSW} | docker login -u ${DOCKERHUB_CREDENTIALS_USR} --password-stdin
                        docker push ${DOCKER_IMAGE}:${DOCKER_TAG}
                        docker push ${DOCKER_IMAGE}:latest
                        docker logout
                    """
                }
            }
        }
        
        stage('Deploy') {
            steps {
                echo '🚀 Deploying application...'
                script {
                    sh """
                        # Stop existing container
                        docker stop ${APP_NAME} 2>/dev/null || true
                        docker rm ${APP_NAME} 2>/dev/null || true
                        
                        # Run new container
                        docker run -d \
                            --name ${APP_NAME} \
                            -p ${APP_PORT}:5000 \
                            -e WEATHER_API_KEY=${WEATHER_API_KEY} \
                            --restart unless-stopped \
                            ${DOCKER_IMAGE}:${DOCKER_TAG}
                        
                        # Verify deployment
                        sleep 5
                        docker ps | grep ${APP_NAME}
                        curl -f http://localhost:${APP_PORT}/health
                    """
                }
            }
        }
        
        stage('Cleanup') {
            steps {
                echo '🧹 Cleaning up old images...'
                script {
                    // Keep only last 3 builds
                    sh """
                        docker images ${DOCKER_IMAGE} --format '{{.Tag}}' | \
                        grep -v latest | \
                        sort -rn | \
                        tail -n +4 | \
                        xargs -I {} docker rmi ${DOCKER_IMAGE}:{} 2>/dev/null || true
                    """
                }
            }
        }
    }
    
    post {
        success {
            echo '✅ Pipeline completed successfully!'
            echo "🌐 Application available at: http://localhost:${APP_PORT}"
        }
        failure {
            echo '❌ Pipeline failed!'
        }
        always {
            // Cleanup workspace
            cleanWs()
        }
    }
}