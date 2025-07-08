from datetime import datetime

from flask_restful import Resource
from flask import request, current_app
import os
import threading
from werkzeug.utils import secure_filename
from models import db, DVFileUploadStatus  # assuming you have this model
from minio_upload import upload_minio  # path to your utility
from views.token_required import token_required
from flask import Flask
from flask_restful import Api

app = Flask(__name__)
api = Api(app)

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

class UploadFile(Resource):

    def __init__(self, **kwargs):
        self.flask_app = kwargs['flask_app']

    @token_required
    def post(self, *args, **kwargs):
        try:
            current_user = kwargs.get('CURRENT_USER')
            print(current_user)
            file = request.files.get('file')
            transaction_id = request.form.get('transaction_id')
            token = request.headers.get('x-access-token')  # Optional validation

            if not file or not transaction_id:
                return {"message": "Missing file or transaction_id"}, 400

            filename = secure_filename(file.filename)
            stored_filename = f"{transaction_id}_{filename}"
            stored_path = os.path.join(UPLOAD_DIR, stored_filename)

            # Save file temporarily
            file.save(stored_path)

            # Insert "PENDING" entry to DB
            file_status = DVFileUploadStatus(
                transaction_id=transaction_id,
                filename=stored_filename,
                status="PENDING"
            )
            db.session.add(file_status)
            db.session.commit()

            # Start async upload to MinIO
            thread = threading.Thread(
                target=self.upload_background,
                args=(transaction_id, stored_filename, stored_path, self.flask_app)
            )
            thread.start()

            return {"message": "File received and upload started", "transaction_id": transaction_id}, 202

        except Exception as e:
            return {"message": "Error processing file", "error": str(e)}, 500

    def upload_background(self, transaction_id, stored_filename, stored_path, app):
        with app.app_context():
            try:
                # Generate folder structure e.g. 2025/06/18
                today = datetime.now()
                subfolder = f"{today.year}/{today.month:02d}/{today.day:02d}"

                # Full object path in MinIO
                minio_object_path = f"{subfolder}/{stored_filename}"

                # Update status to UPLOADING
                status_entry = DVFileUploadStatus.query.filter_by(transaction_id=transaction_id).first()
                if status_entry:
                    status_entry.status = "UPLOADING"
                    status_entry.minio_path = minio_object_path
                    db.session.commit()

                # success, result = upload_minio(stored_filename, stored_path, bucket=os.getenv("BUCKET"))
                success, result = upload_minio(minio_object_path, stored_path, bucket=os.getenv("BUCKET"))

                if success:
                    status_entry.status = "SUCCESS"
                    status_entry.etag = result
                else:
                    status_entry.status = "FAILED"
                    status_entry.error_message = result

                db.session.commit()

                print("Stored path: ", stored_path)
                # Optionally delete local file after upload
                if os.path.exists(stored_path):
                    os.remove(stored_path)

            except Exception as e:
                print("Background upload failed:", str(e))
                status_entry = DVFileUploadStatus.query.filter_by(transaction_id=transaction_id).first()
                if status_entry:
                    status_entry.status = "FAILED"
                    status_entry.error_message = str(e)
                    db.session.commit()

