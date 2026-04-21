# ============================================================
# PARTE 3 — Colas SQS + DLQs
# ============================================================

# ---------- Dead Letter Queues ----------

resource "aws_sqs_queue" "start_payment_dlq" {
  name                      = "start-payment-dlq"
  message_retention_seconds = 1209600 # 14 días
  tags = {
    Project = "parcial-2"
    Part    = "3"
  }
}

resource "aws_sqs_queue" "check_balance_dlq" {
  name                      = "check-balance-dlq"
  message_retention_seconds = 1209600
  tags = {
    Project = "parcial-2"
    Part    = "3"
  }
}

resource "aws_sqs_queue" "transaction_dlq" {
  name                      = "transaction-dlq"
  message_retention_seconds = 1209600
  tags = {
    Project = "parcial-2"
    Part    = "3"
  }
}

# ---------- Colas principales ----------

resource "aws_sqs_queue" "start_payment_sqs" {
  name                       = "start-payment-sqs"
  visibility_timeout_seconds = 30
  message_retention_seconds  = 86400 # 1 día

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.start_payment_dlq.arn
    maxReceiveCount     = 3
  })

  tags = {
    Project = "parcial-2"
    Part    = "3"
  }
}

resource "aws_sqs_queue" "check_balance_sqs" {
  name                       = "check-balance-sqs"
  visibility_timeout_seconds = 30
  message_retention_seconds  = 86400

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.check_balance_dlq.arn
    maxReceiveCount     = 3
  })

  tags = {
    Project = "parcial-2"
    Part    = "3"
  }
}

resource "aws_sqs_queue" "transaction_sqs" {
  name                       = "transaction-sqs"
  visibility_timeout_seconds = 30
  message_retention_seconds  = 86400

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.transaction_dlq.arn
    maxReceiveCount     = 3
  })

  tags = {
    Project = "parcial-2"
    Part    = "3"
  }
}

# ============================================================
# Event Source Mappings — conecta cada cola a su Lambda
# ============================================================

resource "aws_lambda_event_source_mapping" "start_payment_trigger" {
  event_source_arn = aws_sqs_queue.start_payment_sqs.arn
  function_name    = aws_lambda_function.start_payment.arn
  batch_size       = 1
  enabled          = true
}

resource "aws_lambda_event_source_mapping" "check_balance_trigger" {
  event_source_arn = aws_sqs_queue.check_balance_sqs.arn
  function_name    = aws_lambda_function.check_balance.arn
  batch_size       = 1
  enabled          = true
}

resource "aws_lambda_event_source_mapping" "transaction_trigger" {
  event_source_arn = aws_sqs_queue.transaction_sqs.arn
  function_name    = aws_lambda_function.transaction.arn
  batch_size       = 1
  enabled          = true
}

# ============================================================
# Outputs — los ARNs que necesitan las otras personas
# ============================================================

output "start_payment_sqs_url" {
  value = aws_sqs_queue.start_payment_sqs.url
}

output "check_balance_sqs_url" {
  value = aws_sqs_queue.check_balance_sqs.url
}

output "transaction_sqs_url" {
  value = aws_sqs_queue.transaction_sqs.url
}

output "start_payment_sqs_arn" {
  value = aws_sqs_queue.start_payment_sqs.arn
}

output "check_balance_sqs_arn" {
  value = aws_sqs_queue.check_balance_sqs.arn
}

output "transaction_sqs_arn" {
  value = aws_sqs_queue.transaction_sqs.arn
}
