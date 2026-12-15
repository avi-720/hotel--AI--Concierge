pipeline {
    agent any

    environment {
        IMAGE_NAME = "ai-hotel-concierge"
        IMAGE_TAG = "${env.BUILD_NUMBER}"
        AWS_EC2_HOST = credentials('aws-ec2-host')
        AWS_EC2_USER = credentials('aws-ec2-user')
        DOCKER_REGISTRY = credentials('docker-registry-url')
    }

    triggers {
        githubPush()
    }

    stages {
        stage('Checkout from GitHub') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Run Django System Checks') {
            steps {
                sh '''
                    . .venv/bin/activate
                    DJANGO_SECRET_KEY=ci-check-key DEBUG=False python manage.py check
                '''
            }
        }

        stage('Run Automated Tests') {
            steps {
                withCredentials([
                    string(credentialsId: 'ci-mysql-host', variable: 'MYSQL_HOST'),
                    string(credentialsId: 'ci-mysql-db', variable: 'MYSQL_DATABASE'),
                    string(credentialsId: 'ci-mysql-user', variable: 'MYSQL_USER'),
                    string(credentialsId: 'ci-mysql-password', variable: 'MYSQL_PASSWORD')
                ]) {
                    sh '''
                        . .venv/bin/activate
                        DJANGO_SECRET_KEY=ci-test-key DEBUG=True GOOGLE_API_KEY=test-mock-key python manage.py test
                    '''
                }
            }
        }

        stage('Build & Push Docker Image') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'docker-registry-creds',
                    usernameVariable: 'REG_USER',
                    passwordVariable: 'REG_PASS'
                )]) {
                    sh '''
                        echo "$REG_PASS" | docker login "$DOCKER_REGISTRY" -u "$REG_USER" --password-stdin
                        docker build -t "${DOCKER_REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG}" -t "${DOCKER_REGISTRY}/${IMAGE_NAME}:latest" .
                        docker push "${DOCKER_REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG}"
                        docker push "${DOCKER_REGISTRY}/${IMAGE_NAME}:latest"
                    '''
                }
            }
        }

        stage('Deploy to AWS EC2') {
            steps {
                sshagent(credentials: ['aws-ec2-ssh-key']) {
                    sh '''
                        ssh -o StrictHostKeyChecking=no "${AWS_EC2_USER}@${AWS_EC2_HOST}" "
                            cd /opt/hotel-concierge &&
                            docker pull ${DOCKER_REGISTRY}/${IMAGE_NAME}:latest &&
                            docker compose up -d --no-deps --force-recreate web &&
                            docker image prune -f
                        "
                    '''
                }
            }
        }
    }

    post {
        always {
            cleanWs()
        }
    }
}
