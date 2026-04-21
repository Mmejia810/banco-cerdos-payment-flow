locals {
  lambda_runtime = "python3.11"
  lambda_timeout = 30
}

resource "aws_lambda_function" "start_payment" {
  function_name    = "start-payment"
  filename         = "${path.module}/lambdas/start_payment.zip"
  handler          = "start_payment.lambda_handler"
  runtime          = local.lambda_runtime
  role             = aws_iam_role.lambda_sqs_role.arn
  timeout          = local.lambda_timeout
  source_code_hash = filebase64sha256("${path.module}/lambdas/start_payment.zip")

  environment {
    variables = {
      DYNAMODB_TABLE        = var.dynamodb_table_name
      CHECK_BALANCE_SQS_URL = aws_sqs_queue.check_balance_sqs.url
    }
  }
}

resource "aws_lambda_function" "check_balance" {
  function_name    = "check-balance"
  filename         = "${path.module}/lambdas/check_balance.zip"
  handler          = "check_balance.lambda_handler"
  runtime          = local.lambda_runtime
  role             = aws_iam_role.lambda_sqs_role.arn
  timeout          = local.lambda_timeout
  source_code_hash = filebase64sha256("${path.module}/lambdas/check_balance.zip")

  environment {
    variables = {
      DYNAMODB_TABLE      = var.dynamodb_table_name
      TRANSACTION_SQS_URL = aws_sqs_queue.transaction_sqs.url
      FIRST_CORTE_API_URL = var.first_corte_api_url
    }
  }
}

resource "aws_lambda_function" "transaction" {
  function_name    = "transaction"
  filename         = "${path.module}/lambdas/transaction.zip"
  handler          = "transaction.lambda_handler"
  runtime          = local.lambda_runtime
  role             = aws_iam_role.lambda_sqs_role.arn
  timeout          = local.lambda_timeout
  source_code_hash = filebase64sha256("${path.module}/lambdas/transaction.zip")

  environment {
    variables = {
      DYNAMODB_TABLE      = var.dynamodb_table_name
      FIRST_CORTE_API_URL = var.first_corte_api_url
    }
  }
}