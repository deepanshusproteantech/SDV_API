
from minio import Minio
from dotenv import load_dotenv
import os
load_dotenv()

ACCESS_KEY_MINIO = os.getenv('ACCESS_KEY_MINIO')
SECRET_KEY_MINIO = os.getenv('SECRET_KEY_MINIO')
MINIO_ENDPOINT = os.getenv('MINIO_ENDPOINT')
MINIO_CLIENT = Minio(MINIO_ENDPOINT, access_key=ACCESS_KEY_MINIO, secret_key=SECRET_KEY_MINIO, secure=False)
BUCKET_NAME = os.getenv('BUCKET')


def upload_minio(minio_filename, file_path, bucket):
    try:
        found = MINIO_CLIENT.bucket_exists(BUCKET_NAME)
        if not found:
            MINIO_CLIENT.make_bucket(BUCKET_NAME)
        else:
            print("Bucket already exists")

        object_write_result = MINIO_CLIENT.fput_object(BUCKET_NAME, minio_filename, file_path)
        print("It is successfully uploaded to bucket")
        etag = object_write_result.etag
        
        return [True, str(etag)]
    except Exception as e:
        print(e)
        return [False, str(e)]

def download_minio(minio_filename,file_path, bucket):
    try:
        # Download the file
        print(file_path)
        MINIO_CLIENT.fget_object(BUCKET_NAME, minio_filename, file_path+'/'+minio_filename)
        print(f"File downloaded successfully to {file_path}")
        return True
    except Exception as e:
        print(f"Error occurred: {e}")
        return False
