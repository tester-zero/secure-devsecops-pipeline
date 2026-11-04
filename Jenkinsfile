pipeline {
    agent {
        label 'securecloud-agent'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out SecureCloud source code...'
                checkout scm
            }
        }

        stage('Verify Environment') {
            steps {
                sh '''
                    echo "Python version:"
                    python3 --version

                    echo "Git version:"
                    git --version

                    echo "Docker version:"
                    docker --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv-ci

                    .venv-ci/bin/python -m pip install \
                        --no-cache-dir \
                        -r app/requirements.txt

                    .venv-ci/bin/python -m pip install \
                        --no-cache-dir pytest
                '''
            }
        }

        stage('Python Tests') {
            steps {
                sh '''
                    .venv-ci/bin/python -m pytest tests/ -v
                '''
            }
        }

        stage('Bandit Security Scan') {
            steps {
                echo 'Scanning Python application with Bandit...'

                sh '''
                    bandit -r app -lll -iii
                '''
            }
        }
    }

    post {
        always {
            sh 'rm -rf .venv-ci'
        }

        success {
            echo 'SecureCloud basic CI pipeline completed successfully.'
        }

        failure {
            echo 'SecureCloud pipeline failed. Check the stage logs.'
        }
    }
}
