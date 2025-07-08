
from minio import Minio
from dotenv import load_dotenv
import os
load_dotenv()

ACCESS_KEY_MINIO = os.getenv('ACCESS_KEY_MINIO')
SECRET_KEY_MINIO = os.getenv('SECRET_KEY_MINIO')
MINIO_ENDPOINT = os.getenv('MINIO_ENDPOINT')
MINIO_CLIENT = Minio(MINIO_ENDPOINT, access_key=ACCESS_KEY_MINIO, secret_key=SECRET_KEY_MINIO, secure=False)
BUCKET_NAME = os.getenv('BUCKET')


def upload_minio(minio_object_path, file_path, bucket):
    """
        Upload file to Minio under the given object path (including folders).

        :param minio_object_path: e.g. "2025/06/18/transactionid_file.pdf"
        :param file_path: Local path to upload
        :param bucket: Minio bucket
        :return: tuple (True, etag) on success, (False, error_message) on failure
    """
    try:
        found = MINIO_CLIENT.bucket_exists(BUCKET_NAME)
        if not found:
            MINIO_CLIENT.make_bucket(BUCKET_NAME)
        else:
            print("Bucket already exists")

        object_write_result = MINIO_CLIENT.fput_object(BUCKET_NAME, minio_object_path, file_path)
        # print("It is successfully uploaded to bucket")
        etag = object_write_result.etag
        print("✅ Uploaded to bucket:", minio_object_path)
        
        return [True, str(etag)]
    except Exception as e:
        print(e)
        return [False, str(e)]

# def download_minio(minio_filename,file_path, bucket):
#     try:
#         # Download the file
#         print(file_path)
#         MINIO_CLIENT.fget_object(BUCKET_NAME, minio_filename, file_path+'/'+minio_filename)
#         print(f"File downloaded successfully to {file_path}")
#         return True
#     except Exception as e:
#         print(f"Error occurred: {e}")
#         return False

def download_minio(minio_object_path, local_dir, bucket):
    """
    Download an object from MinIO to local directory.

    :param minio_object_path: e.g. "2025/06/18/abc123_filename.pdf"
    :param local_dir: local directory path
    :param bucket: minio bucket name
    :return: (success, local_file_path)
    """
    try:
        os.makedirs(local_dir, exist_ok=True)

        local_filename = os.path.basename(minio_object_path)
        local_path = os.path.join(local_dir, local_filename)

        MINIO_CLIENT.fget_object(bucket, minio_object_path, local_path)

        print(f"✅ File downloaded successfully to {local_path}")
        return True, local_path
    except Exception as e:
        print(f"❌ Error occurred during MinIO download: {e}")
        return False, str(e)
