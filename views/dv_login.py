import datetime
from flask import Flask, request, jsonify, current_app
from flask_restful import Resource
from models import DVLogin, DVUserAccessControl, DVUserModuleMapping, DVModuleInfo
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
from views.log import log_audit_action
from flask_bcrypt import Bcrypt
from datetime import datetime, timedelta
import jwt
from views.global_variables import cleanup_blacklisted_tokens
import requests
import os

from concurrent.futures import ThreadPoolExecutor
import functools

import base64
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# appnew = Flask(__name__)

bcrypt = Bcrypt()
load_dotenv()


# limiter = Limiter(
#                 get_remote_address,
#                 app=appnew,
#                 storage_uri="redis://10.101.104.140:6379",
#                 storage_options={"socket_connect_timeout": 30},
#                 strategy="fixed-window", # or "moving-window"
#                 )

# @appnew.errorhandler(429)
# def ratelimit_handler(e):
#     return jsonify({
#         "error": "Too many requests",
#         "message": "You have exceeded the allowed number of requests. Please try again later."
#     }), 429

executor = ThreadPoolExecutor(max_workers=10)

class Login(Resource):
    def __init__(self, app=None, token_cache=None):
        self.app = app
        self.token_cache = token_cache

    def derive_aes_key(self, seed, salt):
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,  # 256-bit AES key
            salt=salt,
            info=b"encryption",
            backend=default_backend()
        )
        return hkdf.derive(seed)

    def fix_base64_padding(self, b64_string):
        missing_padding = len(b64_string) % 4
        if missing_padding:
            b64_string += "=" * (4 - missing_padding)
        return b64_string

    # Encrypt Data
    def encrypt_data(self, data, base64_seed):
        try:
            base64_seed = self.fix_base64_padding(base64_seed)  # Fix padding
            seed = base64.b64decode(base64_seed)  # Decode base64 seed
            salt = os.urandom(16)  # Generate a random 16-byte salt
            key = self.derive_aes_key(seed, salt)  # Derive AES key from seed + salt
            iv = os.urandom(16)  # Generate a random 16-byte IV

            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
            encryptor = cipher.encryptor()

            # Apply PKCS7 padding
            padder = padding.PKCS7(128).padder()
            padded_data = padder.update(data.encode()) + padder.finalize()

            encrypted = encryptor.update(padded_data) + encryptor.finalize()
            encrypted_message = base64.b64encode(salt + iv + encrypted).decode()  # Encode as base64

            return encrypted_message
        except Exception as e:
            return f"Encryption Error: {e}"

    def threaded_post(self, data, headers, remote_addr):
        with self.app.app_context():
            try:
                cleanup_blacklisted_tokens()
                # data = request.get_json()
                username = data.get('username')
                password = data.get('password')
                client_login = data.get('client_login', False)
                seed_data = data.get('seed_data', False)

                encrypted_data = None

                if client_login:
                    OAuth = headers.get('Oauth')
                    if not OAuth:
                        return {"message": "OAuth is required"}, 400

                    introspect_url = os.getenv('INTROSPECT_URL')
                    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
                    data = {
                        'client_id': '15000000040017',
                        'client_secret': '4LxgyCcT9k74pXwMQNAs4k/QFB1cwwhiWcGbHmKmK+o=',
                        'token': OAuth
                    }
                    response = requests.post(introspect_url, headers=headers, data=data, timeout=5, verify=False)
                    if response.status_code == 200:
                        token_info = response.json()
                        if token_info.get('active'):

                            self.token_cache[OAuth] = True
                            user = DVLogin.query.filter_by(dv_username=username, dv_is_active=1).first()
                            if user is None:
                                log_audit_action(
                                    dv_action='login',
                                    dv_remote_ip=remote_addr,
                                    dv_message='User not found',
                                    dv_filemetadata_id=None,
                                    dv_voilation='no user',
                                    dv_user_id=None,
                                    dv_status='failed'
                                )
                                return {"message": "User not found"}, 404
                            expiry_datetime = datetime.now() + timedelta(hours=1)
                            token = jwt.encode({
                                'user_id': user.dv_user_id,
                                'exp': expiry_datetime
                            }, 'mytoken12345', algorithm="HS256")

                            refresh_expiry_datetime = datetime.now() + timedelta(minutes=70)
                            refresh_token = jwt.encode({
                                'user_id': user.dv_user_id,
                                'exp': refresh_expiry_datetime
                            }, 'myrefresh12345', algorithm="HS256")

                            user_info = {
                                "username": user.dv_username,
                                "department": user.dv_department,
                                "full_name": user.dv_full_name,
                                "job_role": user.dv_job_post,
                                "role": user.dv_role_id,
                                "expiry_datetime": int(expiry_datetime.timestamp())
                            }
                            log_audit_action(
                                dv_action='login',
                                dv_remote_ip=remote_addr,
                                dv_message='',
                                dv_filemetadata_id=None,
                                dv_voilation=None,
                                dv_user_id=user.dv_user_id,
                                dv_status='success'
                            )

                            # Check if the user ID is present in the DVUserAccessControl table
                            user_access = DVUserAccessControl.query.filter_by(dv_user_id=user.dv_user_id).first()
                            user_access_present = True if user_access else False

                            encrypted_data = ""
                            if seed_data:
                                print("seed available sending module info in response...")
                                query = DVUserModuleMapping.query.filter_by(dv_user_id=user.dv_user_id).all()

                                module_data = []
                                for item in query:
                                    module_info = DVModuleInfo.query.filter_by(dv_sr_no=item.dv_module_sr_no).first()
                                    if not module_info:
                                        return {"message": "Module info not found or action is not 'download'"}, 404

                                    random_key = {"module_type": module_info.dv_module, "minio_link": module_info.dv_url,
                                                  "minio-access": module_info.dv_secretkey,
                                                  "minio-secret": module_info.dv_accesskey, "bucket": item.dv_bucket,
                                                  "path": item.dv_path, "port": module_info.dv_port,
                                                  "token": module_info.dv_token,
                                                  "module_username": module_info.dv_module_username,
                                                  "module_password": module_info.dv_module_passwd, "authentication": True}
                                    module_data.append(random_key)

                                if len(module_data) > 1:
                                    encrypted_data = self.encrypt_data(str(module_data), seed_data)
                                    print(encrypted_data)
                            print("Module key is: ", encrypted_data)

                            return {"message": "Login successful with OAuth", "user_info": user_info, "token": token,
                                    "refresh_token": refresh_token, "user_access_control": user_access_present,
                                    "module_key": encrypted_data}, 200
                        else:
                            return {"message": "Invalid OAuth token"}, 401
                    else:
                        return {"message": "Failed to introspect token"}, response.status_code
                else:
                    print(username, password)
                    if not username or not password:
                        return {"message": "Username and password are required"}, 400
                    user = DVLogin.query.filter_by(dv_username=username, dv_is_active=1).first()
                    if user is None:
                        log_audit_action(
                            dv_action='login',
                            dv_remote_ip=remote_addr,
                            dv_message='User not found',
                            dv_filemetadata_id=None,
                            dv_voilation='no user',
                            dv_user_id=None,
                            dv_status='failed'
                        )
                        return {"message": "User not found"}, 404

                    if bcrypt.check_password_hash(user.dv_password_hash, password):
                        expiry_datetime = datetime.now() + timedelta(hours=1)
                        token = jwt.encode({
                            'user_id': user.dv_user_id,
                            'exp': expiry_datetime
                        }, 'mytoken12345', algorithm="HS256")

                        refresh_expiry_datetime = datetime.now() + timedelta(minutes=70)
                        refresh_token = jwt.encode({
                            'user_id': user.dv_user_id,
                            'exp': refresh_expiry_datetime
                        }, 'myrefresh12345', algorithm="HS256")

                        user_info = {
                            "username": user.dv_username,
                            "department": user.dv_department,
                            "full_name": user.dv_full_name,
                            "job_role": user.dv_job_post,
                            "role": user.dv_role_id,
                            "expiry_datetime": int(expiry_datetime.timestamp())
                        }

                        log_audit_action(
                            dv_action='login',
                            dv_remote_ip=remote_addr,
                            dv_message='',
                            dv_filemetadata_id=None,
                            dv_voilation=None,
                            dv_user_id=user.dv_user_id,
                            dv_status='success'
                        )

                        # Check if the user ID is present in the DVUserAccessControl table
                        user_access = DVUserAccessControl.query.filter_by(dv_user_id=user.dv_user_id).first()
                        user_access_present = True if user_access else False

                        encrypted_data = ""
                        if seed_data:
                            print("seed available sending module info in response...")
                            query = DVUserModuleMapping.query.filter_by(dv_user_id=user.dv_user_id).all()

                            module_data = []
                            for item in query:
                                module_info = DVModuleInfo.query.filter_by(dv_sr_no=item.dv_module_sr_no).first()
                                if not module_info:
                                    return {"message": "Module info not found or action is not 'download'"}, 404

                                random_key = {"module_type": module_info.dv_module, "minio_link": module_info.dv_url,
                                              "minio-access": module_info.dv_secretkey,
                                              "minio-secret": module_info.dv_accesskey, "bucket": item.dv_bucket,
                                              "path": item.dv_path, "port": module_info.dv_port,
                                              "token": module_info.dv_token,
                                              "module_username": module_info.dv_module_username,
                                              "module_password": module_info.dv_module_passwd, "authentication": True}
                                module_data.append(random_key)

                            if len(module_data) > 1:
                                print(module_data)
                                encrypted_data = self.encrypt_data(str(module_data), seed_data)
                                print(encrypted_data)

                        return {"message": "Login successful", "user_info": user_info, "token": token,
                                "refresh_token": refresh_token, "user_access_control": user_access_present,
                                "module_key": encrypted_data}, 200
                    else:
                        log_audit_action(
                            dv_action='login',
                            dv_remote_ip=remote_addr,
                            dv_message='Invalid username or password',
                            dv_filemetadata_id=None,
                            dv_voilation='wrong password',
                            dv_user_id=user.dv_user_id,
                            dv_status='failed'
                        )
                        return {"message": "Invalid username or password"}, 401

            except Exception as e:
                print(e)

                return {"message": "An error occurred", "error": str(e)}, 500
            except Exception as e:
                return {"message": "An error occurred", "error": str(e)}, 500

    def post(self):
        data = request.get_json()
        headers = dict(request.headers)
        # print("login header: ", headers)
        remote_addr = request.remote_addr
        future = executor.submit(self.threaded_post, data, headers, remote_addr)
        return future.result()

    # # @limiter.limit("5 per minute")
    # def post(self):
    #     try:
    #


class RefreshToken(Resource):

    def threaded_refresh(self, refresh_token, headers, flask_app):
        with flask_app.app_context():
            try:
                print("inside try refresh class")
                auth_token = headers.get('Oauth')
                if not auth_token:
                    return {"message": "Auth token missing in headers"}, 400
                # data = request.get_json()
                refresh_token = refresh_token

                if not refresh_token:
                    return {"message": "Refresh token is required"}, 400

                try:
                    decoded = jwt.decode(refresh_token, 'myrefresh12345', algorithms=["HS256"])
                    user_id = decoded['user_id']
                    user = DVLogin.query.filter_by(dv_user_id=user_id, dv_is_active=1).first()

                    if user is None:
                        return {"message": "User not found"}, 404

                    expiry_datetime = datetime.now() + timedelta(hours=1)
                    refresh_expiry_datetime = datetime.now() + timedelta(minutes=70)
                    new_token = jwt.encode({
                        'user_id': user.dv_user_id,
                        'exp': expiry_datetime
                    }, 'mytoken12345', algorithm="HS256")

                    new_refresh_token = jwt.encode({
                        'user_id': user.dv_user_id,
                        'exp': refresh_expiry_datetime
                    }, 'myrefresh12345', algorithm="HS256")

                    return {
                        "message": "Token refreshed successfully",
                        "token": new_token,
                        "refresh_token": new_refresh_token
                    }, 200

                except jwt.ExpiredSignatureError:
                    return {"message": "Refresh token has expired"}, 401
                except jwt.InvalidTokenError:
                    return {"message": "Invalid refresh token"}, 401

            except Exception as e:
                return {"message": "An error occurred", "error": str(e)}, 500


    def post(self):
        data = request.get_json()
        refresh_token = data.get('refresh-token')
        headers = dict(request.headers)
        print("refresh header: ", headers)

        if not refresh_token:
            return {"message": "Refresh token is required"}, 400

        future = executor.submit(self.threaded_refresh, refresh_token, headers, current_app._get_current_object())
        return future.result()