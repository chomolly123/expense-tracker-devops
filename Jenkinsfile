pipeline {
    agent any

    stages {
        stage('1. Checkout Code') {
            steps {
                checkout scm
            }
        }

        stage('2. Run Unit Tests') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install -q -r requirements.txt
                    pytest
                '''
            }
        }

        stage('3. Build Docker Image') {
            steps {
                sh 'docker build -t expense-tracker-api:${BUILD_NUMBER} .'
            }
        }

        stage('4. Deploy Application') {
            steps {
                sh '''
                    sed -i 's/"8085:80"/"80:80"/' docker-compose.yml
                    docker compose -p expense-tracker up -d --build
                '''
            }
        }

        stage('5. Smoke Test') {
            steps {
                sh '''
                    sleep 4
                    curl -f http://localhost/api/health
                '''
            }
        }
    }

    post {
        success {
            echo "Deployment succeeded! Expense Tracker is live on port 80."
        }
        failure {
            echo "Pipeline failed! Check the console logs."
        }
    }
}
