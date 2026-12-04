import os
import json
from datetime import datetime
from flask import Flask, request, jsonify
import boto3
from botocore.exceptions import ClientError

app = Flask(__name__)

BUCKET_NAME = os.environ.get("BUCKET_NAME", "cc-loans-bintangdanes-2026")
OBJECT_KEY = "loans_data.json"
LOCAL_FALLBACK = "/tmp/loans_data.json"

s3 = boto3.client("s3", region_name="us-east-1")

def read_data():
    try:
        obj = s3.get_object(Bucket=BUCKET_NAME, Key=OBJECT_KEY)
        return json.loads(obj["Body"].read().decode("utf-8")), "Amazon S3"
    except Exception:
        if os.path.exists(LOCAL_FALLBACK):
            with open(LOCAL_FALLBACK, "r") as f:
                return json.load(f), "Container Storage (Sandbox Fallback)"
        return [], "Empty"

def write_data(loans):
    payload = json.dumps(loans, indent=2)
    try:
        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=OBJECT_KEY,
            Body=payload,
            ContentType="application/json"
        )
        return "Amazon S3"
    except ClientError:
        with open(LOCAL_FALLBACK, "w") as f:
            f.write(payload)
        return "Container Storage (Sandbox Fallback)"

@app.route("/", methods=["GET"])
def health_check():
    return jsonify({
        "service": "Equipment Loans API (Track C - ECS Fargate)",
        "status": "healthy",
        "bucket": BUCKET_NAME
    }), 200

@app.route("/loans", methods=["GET"])
def get_loans():
    loans, source = read_data()
    return jsonify({"source": source, "count": len(loans), "data": loans}), 200

@app.route("/loans", methods=["POST"])
def create_loan():
    body = request.get_json(silent=True) or {}
    if not body.get("item_name") or not body.get("borrower_name"):
        return jsonify({"error": "item_name dan borrower_name wajib diisi"}), 400

    loans, _ = read_data()
    new_loan = {
        "loan_id": body.get("loan_id", f"LN-{len(loans)+1:03d}"),
        "item_name": body["item_name"],
        "borrower_name": body["borrower_name"],
        "status": "BORROWED",
        "loan_date": datetime.now().strftime("%Y-%m-%d")
    }
    loans.append(new_loan)
    saved_to = write_data(loans)
    return jsonify({"message": "Peminjaman berhasil dicatat", "storage": saved_to, "data": new_loan}), 201

@app.route("/loans", methods=["PUT"])
def update_loan():
    body = request.get_json(silent=True) or {}
    loan_id = body.get("loan_id")
    if not loan_id:
        return jsonify({"error": "loan_id wajib disertakan"}), 400

    loans, _ = read_data()
    for item in loans:
        if item["loan_id"] == loan_id:
            item["status"] = body.get("status", "RETURNED")
            saved_to = write_data(loans)
            return jsonify({"message": "Status diperbarui", "storage": saved_to, "data": item}), 200

    return jsonify({"error": "Loan ID tidak ditemukan"}), 404

@app.route("/loans", methods=["DELETE"])
def delete_loan():
    body = request.get_json(silent=True) or {}
    loan_id = body.get("loan_id")
    if not loan_id:
        return jsonify({"error": "loan_id wajib disertakan"}), 400

    loans, _ = read_data()
    filtered = [item for item in loans if item["loan_id"] != loan_id]
    if len(filtered) == len(loans):
        return jsonify({"error": "Loan ID tidak ditemukan"}), 404

    saved_to = write_data(filtered)
    return jsonify({"message": f"Data {loan_id} berhasil dihapus", "storage": saved_to}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
