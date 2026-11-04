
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
                    python3 --version
                    git --version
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
                sh '.venv-ci/bin/python -m pytest tests/ -v'
            }
        }

        stage('Bandit Security Scan') {
            steps {
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    sh 'bandit -r app -lll -iii'
                }
            }
        }

        stage('Gitleaks Secret Scan') {
            steps {
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    sh '''
                        WORKSPACE_RELATIVE="${WORKSPACE#/home/jenkins/agent}"

                        docker run --rm \
                            --network none \
                            -v securecloud_agent_work:/agent:ro \
                            -w "/agent${WORKSPACE_RELATIVE}" \
                            zricethezav/gitleaks:latest \
                            git . --redact --verbose
                    '''
                }
            }
        }

        stage('Dependency Security Scan') {
            steps {
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    sh 'pip-audit -r app/requirements.txt'
                }
            }
        }

        stage('Terraform Security Scan') {
            steps {
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    sh 'checkov -d terraform --framework terraform'
                }
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    docker build \
                        --platform linux/amd64 \
                        --provenance=false \
                        --sbom=false \
                        -t securecloud:${BUILD_NUMBER} .
                '''
            }
        }

        stage('Trivy Container Scan') {
            steps {
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    sh '''
                        docker run --rm \
                            -v /var/run/docker.sock:/var/run/docker.sock \
                            -v trivy-cache:/root/.cache/ \
                            aquasec/trivy:latest \
                            image \
                            --scanners vuln \
                            --severity HIGH,CRITICAL \
                            --exit-code 1 \
                            securecloud:${BUILD_NUMBER}
                    '''
                }
            }
        }

        stage('Security Gate') {
            steps {
                script {
                    if (currentBuild.result == 'UNSTABLE') {
                        error('Security checks failed. Deployment is blocked.')
                    }

                    echo 'All security checks passed.'
                }
            }
        }
    }

    post {
        always {
            sh 'rm -rf .venv-ci'
        }

        success {
            echo 'SecureCloud CI and security checks completed successfully.'
        }

        failure {
            echo 'Pipeline failed. Review the failed stages and console logs.'
        }
    }
}
