pipeline {
    agent any
    
    environment {
        DOCKER_IMAGE = 'weather-app'
        DOCKER_TAG = "${BUILD_NUMBER}"
        APP_NAME = 'weather-app'
        APP_PORT = '5000'
        WEATHER_API_KEY = credentials('weather-api-key')
    }
    
    stages {
        stage('Checkout') {
            steps {
                echo '🔍 Checking out source code...'
                checkout scm
                sh 'ls -la'
                sh 'pwd'
            }
        }
        
        stage('Build Docker Image') {
            steps {
                echo '🐳 Building Docker image...'
                script {
                    sh """
                        docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} .
                        docker tag ${DOCKER_IMAGE}:${DOCKER_TAG} ${DOCKER_IMAGE}:latest
                        docker images | grep ${DOCKER_IMAGE}
                    """
                }
            }
        }
        
        stage('Test') {
            steps {
                echo '🧪 Running tests...'
                script {
                    sh """
                        # Stop any existing test container
                        docker stop ${APP_NAME}-test 2>/dev/null || true
                        docker rm ${APP_NAME}-test 2>/dev/null || true
                        
                        # Run container for testing
                        docker run -d \
                            --name ${APP_NAME}-test \
                            -p 5001:5000 \
                            -e WEATHER_API_KEY=${WEATHER_API_KEY} \
                            ${DOCKER_IMAGE}:${DOCKER_TAG}
                        
                        # Wait for app to start
                        echo "Waiting for app to start..."
                        sleep 15
                        
                        # Test health endpoint
                        echo "Testing health endpoint..."
                        curl -f http://localhost:5001/health || exit 1
                        
                        # Test main endpoint
                        echo "Testing main endpoint..."
                        curl -f http://localhost:5001/ || exit 1
                        
                        echo "✅ All tests passed!"
                        
                        # View logs
                        docker logs ${APP_NAME}-test
                        
                        # Cleanup test container
                        docker stop ${APP_NAME}-test
                        docker rm ${APP_NAME}-test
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
                        echo "Waiting for deployment..."
                        sleep 10
                        
                        # Check container is running
                        docker ps | grep ${APP_NAME}
                        
                        # Test deployed app
                        curl -f http://localhost:${APP_PORT}/health
                        
                        echo "✅ Deployment successful!"
                    """
                }
            }
        }
        
        stage('Cleanup Old Images') {
            steps {
                echo '🧹 Cleaning up old images...'
                script {
                    sh """
                        # Keep only last 3 builds
                        docker images ${DOCKER_IMAGE} --format '{{.Tag}}' | \
                        grep -v latest | \
                        grep '^[0-9]' | \
                        sort -rn | \
                        tail -n +4 | \
                        xargs -I {} docker rmi ${DOCKER_IMAGE}:{} 2>/dev/null || true
                        
                        echo "Remaining images:"
                        docker images ${DOCKER_IMAGE}
                    """
                }
            }
        }
    }
    
    post {
        success {
            echo '✅ Pipeline completed successfully!'
            echo "🌐 Application: http://localhost:${APP_PORT}"
            echo "📊 Build: #${BUILD_NUMBER}"
        }
        failure {
            echo '❌ Pipeline failed!'
            echo 'Check console output for errors'
        }
    }
}