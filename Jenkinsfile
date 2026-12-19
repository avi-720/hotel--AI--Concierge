pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        timestamps()
    }

    environment {
        AWS_REGION = 'ap-south-1'
        AWS_ACCOUNT_ID = '053214907219'
        ECR_REPOSITORY = 'hotel-concierge'
        ECR_REGISTRY = '053214907219.dkr.ecr.ap-south-1.amazonaws.com'
    }

    stages {

        stage('Checkout GitHub') {
            steps {
                checkout scm
                echo 'Source code checked out successfully'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirments.txt
                '''
            }
        }

        stage('Django System Check') {
            steps {
                sh '''
                    . .venv/bin/activate

                    DJANGO_SECRET_KEY=ci-check-secret-key \
                    DEBUG=False \
                    MYSQL_HOST=127.0.0.1 \
                    MYSQL_DATABASE=ci_db \
                    MYSQL_USER=ci_user \
                    MYSQL_PASSWORD=ci_password \
                    GOOGLE_API_KEY=test-key \
                    python manage.py check
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    env.IMAGE_TAG = sh(
                        script: 'printf "%s-%s" "$BUILD_NUMBER" "$(git rev-parse --short=7 HEAD)"',
                        returnStdout: true
                    ).trim()
                }

                sh '''
                    docker build \
                        -t ${ECR_REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG} .
                '''
            }
        }

        stage('Login to AWS ECR') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'aws-ecr-credentials',
                        usernameVariable: 'AWS_ACCESS_KEY_ID',
                        passwordVariable: 'AWS_SECRET_ACCESS_KEY'
                    )
                ]) {
                    sh '''
                        export AWS_DEFAULT_REGION=${AWS_REGION}

                        aws sts get-caller-identity

                        aws ecr get-login-password \
                            --region ${AWS_REGION} | \
                        docker login \
                            --username AWS \
                            --password-stdin ${ECR_REGISTRY}
                    '''
                }
            }
        }

        stage('Push Docker Image to ECR') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'aws-ecr-credentials',
                        usernameVariable: 'AWS_ACCESS_KEY_ID',
                        passwordVariable: 'AWS_SECRET_ACCESS_KEY'
                    )
                ]) {
                    sh '''
                        export AWS_DEFAULT_REGION=${AWS_REGION}

                        docker push \
                            ${ECR_REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: Docker image pushed to AWS ECR!'
            echo "Image: ${ECR_REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}"
        }

        failure {
            echo 'Pipeline failed. Check the Jenkins console output.'
        }

        always {
            cleanWs()
        }
    }
}
