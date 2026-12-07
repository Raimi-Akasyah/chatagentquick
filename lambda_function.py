import json
import os
import boto3
from difflib import SequenceMatcher
from datetime import datetime
import uuid

qs = boto3.client("quicksight", region_name="ap-southeast-2")
s3 = boto3.client("s3", region_name="ap-southeast-2")

CORS = {
    "Access-Control-Allow-Origin": os.environ.get("ALLOWED_DOMAIN", "*"),
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "POST,OPTIONS",
}

# MP Database
MP_DATABASE = {
    "demo@example.com": {
        "name": "YB Admin Test",
        "constituency": "Kawasan Test",
        "mpId": "admin001"
    },
    "demo1@parlimen.gov.my": {
        "name": "YB Dato' Ahmad Bin Khalil",
        "constituency": "Kawasan Klang",
        "mpId": "mp001"
    },
    "demo2@parlimen.gov.my": {
        "name": "YB Datin Seri Nurul Izzah",
        "constituency": "Kawasan Ampang",
        "mpId": "mp002"
    },
    "demo3@parlimen.gov.my": {
        "name": "YB Mohd Nasir Bin Abdullah",
        "constituency": "Kawasan Shah Alam",
        "mpId": "mp003"
    }
}

# Valid credentials
VALID_CREDENTIALS = {
    os.environ.get("DEMO_USERNAME", "").lower(): os.environ.get("DEMO_PASSWORD", ""),
    os.environ.get("DEMO1_USERNAME", "").lower(): os.environ.get("DEMO1_PASSWORD", ""),
    os.environ.get("DEMO2_USERNAME", "").lower(): os.environ.get("DEMO2_PASSWORD", ""),
    os.environ.get("DEMO3_USERNAME", "").lower(): os.environ.get("DEMO3_PASSWORD", "")
}

BUCKET_NAME = os.environ.get("QUESTIONS_BUCKET", "etanya-questions-prod")
SIMILARITY_THRESHOLD = 0.90


def resp(code, body):
    return {
        "statusCode": code,
        "headers": {"Content-Type": "application/json", **CORS},
        "body": json.dumps(body)
    }


def load_questions_from_s3():
    """Load existing questions from S3."""
    try:
        response = s3.get_object(Bucket=BUCKET_NAME, Key="questions.json")
        content = response["Body"].read().decode("utf-8")
        return json.loads(content)
    except s3.exceptions.NoSuchKey:
        return []
    except Exception as e:
        print(f"Error loading questions from S3: {str(e)}")
        return []


def calculate_similarity(text1, text2):
    """Calculate similarity ratio between two texts using SequenceMatcher."""
    return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()


def find_duplicate(question_text, existing_questions):
    """Find if question matches existing ones (threshold: 90%)."""
    for existing in existing_questions:
        similarity = calculate_similarity(question_text, existing.get("question", ""))
        if similarity >= SIMILARITY_THRESHOLD:
            return {
                "isDuplicate": True,
                "similarity": round(similarity * 100, 2),
                "matchedQuestion": existing.get("question"),
                "matchedMpName": existing.get("mpName"),
                "matchedMpId": existing.get("mpId")
            }
    return {"isDuplicate": False}


def save_question_to_s3(question_data, existing_questions):
    """Save new question to S3."""
    try:
        question_data["id"] = str(uuid.uuid4())
        question_data["timestamp"] = datetime.utcnow().isoformat()
        
        existing_questions.append(question_data)
        
        s3.put_object(
            Bucket=BUCKET_NAME,
            Key="questions.json",
            Body=json.dumps(existing_questions, indent=2)
        )
        return True
    except Exception as e:
        print(f"Error saving question to S3: {str(e)}")
        return False


def handle_login(body, username, password):
    """Handle login action."""
    mp_data = MP_DATABASE.get(username)
    if not mp_data:
        return resp(401, {"error": "MP tidak dijumpai dalam sistem"})

    try:
        r = qs.generate_embed_url_for_registered_user(
            AwsAccountId=os.environ["AWS_ACCOUNT_ID"],
            UserArn=os.environ["QUICK_USER_ARN"],
            SessionLifetimeInMinutes=180,
            AllowedDomains=[os.environ["ALLOWED_DOMAIN"]],
            ExperienceConfiguration={"QuickChat": {}},
        )

        return resp(200, {
            "url": r["EmbedUrl"],
            "mpName": mp_data["name"],
            "constituency": mp_data["constituency"],
            "mpId": mp_data["mpId"]
        })
    except Exception as e:
        return resp(500, {"error": str(e)})


def handle_submit_question(body, username, mp_data):
    """Handle question submission with duplicate detection."""
    question_text = body.get("question", "").strip()
    question_type = body.get("type", "lisan")  # lisan or bertulis
    
    if not question_text:
        return resp(400, {
            "error": "Soalan tidak boleh kosong",
            "errorMalay": "Soalan tidak boleh kosong"
        })
    
    # Load existing questions
    existing_questions = load_questions_from_s3()
    
    # Check for duplicates
    duplicate_check = find_duplicate(question_text, existing_questions)
    
    if duplicate_check["isDuplicate"]:
        return resp(200, {
            "success": False,
            "warning": "Soalan ini serupa dengan soalan yang telah dikemukakan sebelumnya",
            "warningEnglish": "This question is similar to a previously submitted question",
            "similarity": duplicate_check["similarity"],
            "matchedQuestion": duplicate_check["matchedQuestion"],
            "matchedMpName": duplicate_check["matchedMpName"],
            "matchedMpId": duplicate_check["matchedMpId"]
        })
    
    # No duplicate, save the question
    question_data = {
        "mpId": mp_data["mpId"],
        "mpName": mp_data["name"],
        "mpEmail": username,
        "question": question_text,
        "type": question_type
    }
    
    if save_question_to_s3(question_data, existing_questions):
        return resp(200, {
            "success": True,
            "message": "Soalan telah disimpan dengan berjaya",
            "messageEnglish": "Question has been saved successfully",
            "questionId": question_data["id"]
        })
    else:
        return resp(500, {
            "error": "Gagal menyimpan soalan",
            "errorEnglish": "Failed to save question"
        })


def handle_agent_submit(body):
    """Submission from the Amazon Quick chat agent (OpenAPI action).
    The agent knows the MP name/constituency from context, not the password."""
    question_text = (body.get("question") or "").strip()
    mp_name = (body.get("mpName") or "").strip() or "Ahli Parlimen"
    constituency = (body.get("constituency") or "").strip()
    question_type = (body.get("questionType") or "lisan").strip().lower()
    force = str(body.get("forceSubmit", "false")).lower() == "true"

    if not question_text:
        return resp(400, {"status": "error", "success": False,
                          "message": "Soalan tidak boleh kosong."})

    existing_questions = load_questions_from_s3()
    dup = find_duplicate(question_text, existing_questions)

    if dup["isDuplicate"] and not force:
        return resp(200, {
            "status": "duplicate",
            "success": False,
            "similarity": dup["similarity"],
            "matchedMpName": dup["matchedMpName"] or "",
            "matchedQuestion": dup["matchedQuestion"] or "",
            "questionId": "",
            "message": (f"Soalan ini {dup['similarity']}% sama dengan soalan yang telah "
                        f"dikemukakan oleh {dup['matchedMpName']}: \"{dup['matchedQuestion']}\". "
                        "Soalan belum disimpan.")
        })

    question_data = {
        "mpId": "",
        "mpName": mp_name,
        "constituency": constituency,
        "question": question_text,
        "type": question_type,
        "source": "quick-agent",
    }
    if not save_question_to_s3(question_data, existing_questions):
        return resp(500, {"status": "error", "success": False,
                          "message": "Gagal menyimpan soalan."})

    return resp(200, {
        "status": "saved",
        "success": True,
        "similarity": 0,
        "matchedMpName": "",
        "matchedQuestion": "",
        "questionId": question_data["id"],
        "message": "Soalan telah direkodkan dalam sistem e-Tanya."
    })


def lambda_handler(event, context):
    """Main Lambda handler."""
    method = (event.get("httpMethod")
              or event.get("requestContext", {}).get("http", {}).get("method", "POST"))
    if method == "OPTIONS":
        return resp(200, {})

    try:
        raw_body = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            import base64
            raw_body = base64.b64decode(raw_body).decode("utf-8")
        body = json.loads(raw_body)
    except Exception:
        return resp(400, {"error": "Permintaan tidak sah / Bad request"})

    path = event.get("path") or event.get("rawPath") or "/"
    if path.rstrip("/").endswith("/submit-question"):
        return handle_agent_submit(body)

    username = body.get("username", "").lower()
    password = body.get("password", "")

    # Check credentials
    if username not in VALID_CREDENTIALS or VALID_CREDENTIALS[username] != password:
        return resp(401, {"error": "Nama pengguna atau kata laluan salah"})

    # Get MP data
    mp_data = MP_DATABASE.get(username)
    if not mp_data:
        return resp(401, {"error": "MP tidak dijumpai dalam sistem"})

    # Determine action
    action = body.get("action", "login")

    if action == "submit-question":
        return handle_submit_question(body, username, mp_data)
    else:  # default to login
        return handle_login(body, username, password)
