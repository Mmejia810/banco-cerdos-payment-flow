banco-cerdos-payment-flow
Microservicio de procesamiento asíncrono de pagos para la plataforma Banco Cerdo. Implementa un flujo de 3 etapas (inicio, validación de saldo y transacción) usando AWS Lambda y SQS. Infraestructura desplegada con Terraform.

Stack

AWS Lambda
AWS SQS (Simple Queue Service)
AWS DynamoDB
Terraform
Node.js


Flujo de pago
Inicio de pago
      |
  Lambda #1 — Recibe la solicitud y publica en SQS
      |
  Lambda #2 — Valida saldo disponible
      |
  Lambda #3 — Ejecuta la transacción y guarda en DynamoDB
Cada etapa se comunica de forma asíncrona a través de colas SQS. Los errores son capturados y enviados a una Dead Letter Queue (DLQ) para su seguimiento. Cada pago puede ser rastreado mediante un traceId único.

Estructura
lambdas/          # Funciones Lambda por etapa
main.tf           # Configuración principal de Terraform
lambdas.tf        # Definición de funciones Lambda
sqs.tf            # Configuración de colas SQS y DLQ
dynamodb.tf       # Tabla de transacciones
iam.tf            # Roles y permisos IAM
variables.tf      # Variables de entorno

Despliegue
bashterraform init
terraform plan
terraform apply

Autor
Mauricio José Mejía Morales — github.com/Mmejia810
