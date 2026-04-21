import json
import os
import time
import uuid
import boto3
from datetime import datetime

dynamodb = boto3.resource("dynamodb")
sqs = boto3.client("sqs")

TABLE_NAME            = os.environ["DYNAMODB_TABLE"]
CHECK_BALANCE_SQS_URL = os.environ["CHECK_BALANCE_SQS_URL"]


def lambda_handler(event, context):
    print(f"[start-payment] Evento recibido: {json.dumps(event)}")

    table = dynamodb.Table(TABLE_NAME)

    for record in event["Records"]:
        body = json.loads(record["body"])

        user_id = body["userId"]
        card_id = body["cardId"]
        service = body["service"]

        
        trace_id  = body.get("traceId", str(uuid.uuid4()))
        timestamp = str(int(datetime.utcnow().timestamp()))

        print(f"[start-payment] Generado traceId={trace_id} para cardId={card_id}")

        
        table.put_item(Item={
            "traceId":   trace_id,
            "userId":    user_id,
            "cardId":    card_id,
            "service":   service,
            "status":    "INITIAL",
            "timestamp": timestamp,
        })
        print(f"[start-payment] Guardado en DynamoDB con status=INITIAL")

        
        time.sleep(5)

        
        sqs.send_message(
            QueueUrl=CHECK_BALANCE_SQS_URL,
            MessageBody=json.dumps({"traceId": trace_id}),
        )
        print(f"[start-payment] traceId={trace_id} enviado a check-balance-sqs")

    return {"statusCode": 200, "body": "start-payment OK"}