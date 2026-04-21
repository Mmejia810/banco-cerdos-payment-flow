import json
import os
import time
import boto3

dynamodb = boto3.resource("dynamodb")

TABLE_NAME = os.environ["DYNAMODB_TABLE"]


def get_item_from_dynamo(table, trace_id):
    response = table.get_item(Key={"traceId": trace_id})
    item = response.get("Item")
    if not item:
        raise ValueError(f"No se encontro registro para traceId={trace_id}")
    return item


def update_status(table, trace_id, status, error=None):
    update_expr = "SET #s = :s"
    expr_names  = {"#s": "status"}
    expr_values = {":s": status}

    if error:
        update_expr += ", #e = :e"
        expr_names["#e"]  = "error"
        expr_values[":e"] = error

    table.update_item(
        Key={"traceId": trace_id},
        UpdateExpression=update_expr,
        ExpressionAttributeNames=expr_names,
        ExpressionAttributeValues=expr_values,
    )
    print(f"[transaction] DynamoDB actualizado: traceId={trace_id} status={status}")


def lambda_handler(event, context):
    print(f"[transaction] Evento recibido: {json.dumps(event)}")

    table = dynamodb.Table(TABLE_NAME)

    for record in event["Records"]:
        body     = json.loads(record["body"])
        trace_id = body["traceId"]

        print(f"[transaction] Procesando traceId={trace_id}")

        # Recuperar datos de DynamoDB para confirmar que existe
        item = get_item_from_dynamo(table, trace_id)
        print(f"[transaction] Transaccion encontrada: cardId={item['cardId']}")

        # Marcar como FINISH — el cobro ya lo hizo check-balance
        update_status(table, trace_id, "FINISH")
        print(f"[transaction] Transaccion FINISH traceId={trace_id}")

        
        time.sleep(5)

    return {"statusCode": 200, "body": "transaction OK"}