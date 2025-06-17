from flask_restful import Resource, reqparse
from flask import request
from models import DVFileUploadStatus  # adjust the import path if needed
from models import db  # SQLAlchemy session
from views.token_required import token_required


class FetchEncryptionStatus(Resource):
    @token_required
    def get(self, *args, **kwargs):
        try:
            transaction_id = request.args.get("transaction_id")
            if not transaction_id:
                return {"message": "Missing transaction_id"}, 400

            record = DVFileUploadStatus.query.filter_by(transaction_id=transaction_id).first()

            if not record:
                return {"transaction_id": transaction_id, "status": "NOT_FOUND"}, 404

            return {
                "transaction_id": transaction_id,
                "status": record.status
            }, 200

        except Exception as e:
            return {"message": "Server error", "error": str(e)}, 500
