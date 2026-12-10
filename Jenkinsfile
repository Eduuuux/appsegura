pipeline {
    agent any

    environment {
        APP_NAME = 'appsegura'
    }

    stages {
        stage('Build') {
            steps {
                echo "Construyendo ${APP_NAME}..."
                sh 'ls -la'
                sh 'test -f app.py && echo "Codigo fuente encontrado"'
            }
        }

        stage('Test') {
            steps {
                sh '''
                    echo "Verificando estructura del proyecto..."
                    for f in README.md app.py Jenkinsfile; do
                        if [ -f "$f" ]; then echo "OK: $f"; else echo "FALTA: $f"; exit 1; fi
                    done
                    grep -q "@app.route" app.py && echo "OK: app.py define endpoints"
                '''
            }
        }

        stage('Analyze') {
            steps {
                sh '''
                    echo "Analisis estatico basico de seguridad..."
                    if grep -nEi "debug=True|password *= *[\\"']|secret *= *[\\"']" app.py; then
                        echo "ADVERTENCIA: posibles secretos o modo debug en el codigo"
                        exit 1
                    fi
                    echo "Sin secretos hardcodeados ni modo debug activo"
                '''
            }
        }

        stage('Deploy') {
            steps {
                echo "Desplegando ${APP_NAME} (simulado)..."
                echo 'Deploy completado'
            }
        }
    }

    post {
        success { echo 'Pipeline finalizado con exito' }
        failure { echo 'Pipeline fallido' }
    }
}
