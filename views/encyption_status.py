from flask import request
from flask_restful import Resource
from models import db, DVEncryptionStatus
from datetime import datetime

from views.token_required import token_required


class EncryptionStatus(Resource):
    @token_required
    def post(self, *args, **kwargs):
        try:
            current_user = kwargs.get('CURRENT_USER')
            print(current_user)

            data = request.get_json()

            transaction_id = data.get("transaction_id")
            status = data.get("status")  # ENCRYPTING / SUCCESS / FAILED
            message = data.get("message", None)

            if not transaction_id or not status:
                return {"message": "Missing required fields"}, 400

            # Check if transaction already exists
            existing = DVEncryptionStatus.query.filter_by(transaction_id=transaction_id).first()

            if existing:
                existing.status = status
                # existing.message = message
                existing.updated_at = datetime.now()
            else:
                entry = DVEncryptionStatus(
                    transaction_id=transaction_id,
                    status=status,
                    message=message
                )
                db.session.add(entry)

            db.session.commit()

            return {"message": "Encryption status updated", "transaction_id": transaction_id}, 200

        except Exception as e:
            return {"message": "Error", "error": str(e)}, 500
