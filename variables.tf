variable "aws_region" {
  default = "us-east-1"
}

variable "dynamodb_table_name" {
  type    = string
  default = "payment"
}

variable "first_corte_api_url" {
  type = string
}