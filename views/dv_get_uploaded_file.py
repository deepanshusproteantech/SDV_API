from flask_restful import Resource
from flask import request, send_file
from models import DVFileUploadStatus
from minio_upload import download_minio
from werkzeug.exceptions import NotFound
from dotenv import load_dotenv
import os

from views.token_required import token_required

load_dotenv()

class DownloadDecryptedFile(Resource):
    @token_required
    def get(self, *args, **kwargs):
        try:
            current_user = kwargs.get('CURRENT_USER')
            print(current_user)
            transaction_id = request.args.get('transaction_id')
            if not transaction_id:
                return {"message": "Transaction ID is required"}, 400

            # Fetch record from DB
            record = DVFileUploadStatus.query.filter_by(transaction_id=transaction_id).first()

            if not record:
                return {"message": "Transaction ID not found"}, 404

            if record.status == "UPLOADING":
                return {"message": "File is still uploading"}, 202

            if record.status == "FAILED":
                return {"message": "No file uploaded by this transaction ID"}, 404

            filename = record.filename
            download_dir = "downloads"
            os.makedirs(download_dir, exist_ok=True)

            # Download from MinIO
            success = download_minio(filename, download_dir, bucket=os.getenv("BUCKET"))
            if not success:
                return {"message": "Failed to download file from MinIO"}, 500

            # Reconstruct original filename (remove transaction ID prefix)
            original_name = filename.split("_", 1)[-1]
            file_path = os.path.join(download_dir, filename)

            response = send_file(
                file_path,
                as_attachment=True,
                download_name=original_name
            )

            # Delete local temp file after serving
            @response.call_on_close
            def cleanup():
                try:
                    os.remove(file_path)
                    print("Temporary file cleaned up.")
                except Exception as e:
                    print("Cleanup failed:", str(e))

            return response

        except Exception as e:
            return {"message": "An error occurred", "error": str(e)}, 500
