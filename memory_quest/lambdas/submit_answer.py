import os
import boto3
import json

dynamo = boto3.resource("dynamodb")
table = dynamo.Table(os.environ["TABLE_NAME"])

def lambda_handler(event, context):
    body = json.loads(event.get("body", "{}"))
    quest_id = body["questId"]
    user = body["user"]
    answer = body["answer"].lower().strip()

    progress_key = {"PK": f"USER#{user}", "SK": f"QUEST#{quest_id}"}
    progress = table.get_item(Key=progress_key).get("Item", {})
    current_clue = progress.get("current_clue", "CLUE#1")

    clue_key = {"PK": f"QUEST#{quest_id}", "SK": current_clue}
    clue = table.get_item(Key=clue_key).get("Item", {})

    if not clue:
        return {"statusCode": 404, "body": json.dumps({"error": "Clue not found"})}

    correct = answer == clue.get("answer", "").lower()

    if correct:
        next_clue = clue.get("next_clue_id", "COMPLETE")
        table.update_item(
            Key=progress_key,
            UpdateExpression="SET current_clue=:c",
            ExpressionAttributeValues={":c": next_clue}
        )
        return {
            "statusCode": 200,
            "body": json.dumps({
                "correct": True,
                "nextClue": next_clue,
                "rewardUrl": clue.get("reward_url", None)
            })
        }

    return {"statusCode": 200, "body": json.dumps({"correct": False, "hint": clue.get("hint")})}
