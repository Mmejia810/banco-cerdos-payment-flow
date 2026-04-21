import json
import os
import time
import boto3
import urllib.request
import urllib.error

dynamodb = boto3.resource("dynamodb")
sqs = boto3.client("sqs")

TABLE_NAME          = os.environ["DYNAMODB_TABLE"]
TRANSACTION_SQS_URL = os.environ["TRANSACTION_SQS_URL"]
FIRST_CORTE_API_URL = os.environ["FIRST_CORTE_API_URL"].rstrip("/")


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
    print(f"[check-balance] DynamoDB actualizado: traceId={trace_id} status={status}")


def try_purchase(card_id, amount, merchant):
    url = f"{FIRST_CORTE_API_URL}/transactions/purchase"

    payload = json.dumps({
        "cardId":   card_id,
        "amount":   int(amount),
        "merchant": merchant,
    }).encode("utf-8")

    print(f"[check-balance] POST /transactions/purchase cardId={card_id} amount={amount}")

    req = urllib.request.Request(
        url, data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            print(f"[check-balance] 200 OK: {json.dumps(data)}")
            return True, None

    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"[check-balance] Error HTTP {e.code}: {body}")
        try:
            error_msg = json.loads(body).get("message", f"Error {e.code}")
        except Exception:
            error_msg = f"Error HTTP {e.code}"
        return False, error_msg

    except Exception as ex:
        print(f"[check-balance] Error inesperado: {ex}")
        return False, str(ex)


def lambda_handler(event, context):
    print(f"[check-balance] Evento recibido: {json.dumps(event)}")

    table = dynamodb.Table(TABLE_NAME)

    for record in event["Records"]:
        body     = json.loads(record["body"])
        trace_id = body["traceId"]

        print(f"[check-balance] Procesando traceId={trace_id}")

        
        update_status(table, trace_id, "IN_PROGRESS")

        #  Recuperar datos completos de DynamoDB
        item      = get_item_from_dynamo(table, trace_id)
        card_id   = item["cardId"]
        amount    = item["service"]["precio_mensual"]
        servicio  = item["service"].get("servicio", "Servicio")
        proveedor = item["service"].get("proveedor", "Proveedor")
        merchant  = f"{proveedor} - {servicio}"

        #  Llamar al 1er parcial para ejecutar el cobro
        # Si retorna 200 = cobro exitoso
        # Si retorna 400 = saldo insuficiente o tarjeta no activada
        exito, error_msg = try_purchase(card_id, amount, merchant)

        if exito:
            # Enviar traceId a transaction-sqs para que marque FINISH
            sqs.send_message(
                QueueUrl=TRANSACTION_SQS_URL,
                MessageBody=json.dumps({"traceId": trace_id}),
            )
            print(f"[check-balance] Cobro OK -> enviado a transaction-sqs traceId={trace_id}")
        else:
            # Marcar FAILED y terminar el flujo
            update_status(table, trace_id, "FAILED", error=error_msg)
            print(f"[check-balance] FAILED traceId={trace_id}: {error_msg}")

        
        time.sleep(5)

    return {"statusCode": 200, "body": "check-balance OK"}