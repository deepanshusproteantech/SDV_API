# from concurrent.futures import ThreadPoolExecutor, as_completed
# from flask import Flask, request, jsonify, current_app
# from flask_restful import Resource
# from models import DVLogin, DVUserAccessControl, DVUserModuleMapping, DVModuleInfo
# from views.log import log_audit_action
# from flask_bcrypt import Bcrypt
# from datetime import datetime, timedelta
# import jwt
# import requests
# import os
# import base64
# from cryptography.hazmat.primitives.kdf.hkdf import HKDF
# from cryptography.hazmat.primitives import hashes
# from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
# from cryptography.hazmat.primitives import padding
# from cryptography.hazmat.backends import default_backend
# from views.global_variables import cleanup_blacklisted_tokens
#
# bcrypt = Bcrypt()
# executor = ThreadPoolExecutor(max_workers=10)
#
# class Login(Resource):
#     def __init__(self, app=None, token_cache=None):
#         self.app = app
#         self.token_cache = token_cache
#
#     def derive_aes_key(self, seed, salt):
#         hkdf = HKDF(
#             algorithm=hashes.SHA256(),
#             length=32,
#             salt=salt,
#             info=b"encryption",
#             backend=default_backend()
#         )
#         return hkdf.derive(seed)
#
#     def fix_base64_padding(self, b64_string):
#         return b64_string + "=" * ((4 - len(b64_string) % 4) % 4)
#
#     def encrypt_data(self, data, base64_seed):
#         try:
#             base64_seed = self.fix_base64_padding(base64_seed)
#             seed = base64.b64decode(base64_seed)
#             salt = os.urandom(16)
#             key = self.derive_aes_key(seed, salt)
#             iv = os.urandom(16)
#
#             cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
#             encryptor = cipher.encryptor()
#
#             padder = padding.PKCS7(128).padder()
#             padded_data = padder.update(data.encode()) + padder.finalize()
#             encrypted = encryptor.update(padded_data) + encryptor.finalize()
#             return base64.b64encode(salt + iv + encrypted).decode()
#         except Exception as e:
#             return f"Encryption Error: {e}"
#
#     def introspect_token(self, oauth):
#         try:
#             introspect_url = os.getenv('INTROSPECT_URL')
#             data = {
#                 'client_id': os.getenv('PICONTROL_CLIENTID'),
#                 'client_secret': os.getenv('PICONTROL_SECRET'),
#                 'token': oauth
#             }
#             headers = {'Content-Type': 'application/x-www-form-urlencoded'}
#             response = requests.post(introspect_url, headers=headers, data=data, timeout=5, verify=False)
#             return response.status_code == 200 and response.json().get('active', False)
#         except Exception:
#             return False
#
#     def fetch_user(self, username):
#         return DVLogin.query.filter_by(dv_username=username, dv_is_active=1).first()
#
#     def threaded_post(self, data, headers, remote_addr):
#         with self.app.app_context():
#             cleanup_blacklisted_tokens()
#
#             username = data.get('username')
#             password = data.get('password')
#             client_login = data.get('client_login', False)
#             seed_data = data.get('seed_data', False)
#             oauth = headers.get('Oauth')
#
#             if client_login:
#                 if not oauth:
#                     return {"message": "OAuth is required"}, 400
#
#                 with ThreadPoolExecutor(max_workers=2) as pool:
#                     future_introspect = pool.submit(self.introspect_token, oauth)
#                     future_user = pool.submit(self.fetch_user, username)
#
#                     is_valid = future_introspect.result()
#                     user = future_user.result()
#
#                 if not is_valid:
#                     return {"message": "Invalid OAuth token"}, 401
#
#                 if not user:
#                     log_audit_action('login', remote_addr, 'User not found', None, 'no user', None, 'failed')
#                     return {"message": "User not found"}, 404
#
#                 self.token_cache[oauth] = True
#             else:
#                 if not username or not password:
#                     return {"message": "Username and password are required"}, 400
#                 user = self.fetch_user(username)
#                 if not user:
#                     log_audit_action('login', remote_addr, 'User not found', None, 'no user', None, 'failed')
#                     return {"message": "User not found"}, 404
#                 if not bcrypt.check_password_hash(user.dv_password_hash, password):
#                     log_audit_action('login', remote_addr, 'Invalid username or password', None, 'wrong password', user.dv_user_id, 'failed')
#                     return {"message": "Invalid username or password"}, 401
#
#             expiry_datetime = datetime.now() + timedelta(hours=1)
#             refresh_expiry = datetime.now() + timedelta(minutes=70)
#
#             token = jwt.encode({'user_id': user.dv_user_id, 'exp': expiry_datetime}, 'mytoken12345', algorithm="HS256")
#             refresh_token = jwt.encode({'user_id': user.dv_user_id, 'exp': refresh_expiry}, 'myrefresh12345', algorithm="HS256")
#
#             user_info = {
#                 "username": user.dv_username,
#                 "department": user.dv_department,
#                 "full_name": user.dv_full_name,
#                 "job_role": user.dv_job_post,
#                 "role": user.dv_role_id,
#                 "expiry_datetime": int(expiry_datetime.timestamp())
#             }
#
#             log_audit_action('login', remote_addr, '', None, None, user.dv_user_id, 'success')
#
#             user_access = DVUserAccessControl.query.filter_by(dv_user_id=user.dv_user_id).first() is not None
#
#             encrypted_data = ""
#             if seed_data:
#                 query = DVUserModuleMapping.query.filter_by(dv_user_id=user.dv_user_id).all()
#                 module_data = []
#                 for item in query:
#                     info = DVModuleInfo.query.filter_by(dv_sr_no=item.dv_module_sr_no).first()
#                     if info:
#                         module_data.append({
#                             "module_type": info.dv_module, "minio_link": info.dv_url,
#                             "minio-access": info.dv_secretkey, "minio-secret": info.dv_accesskey,
#                             "bucket": item.dv_bucket, "path": item.dv_path, "port": info.dv_port,
#                             "token": info.dv_token, "module_username": info.dv_module_username,
#                             "module_password": info.dv_module_passwd, "authentication": True
#                         })
#                 if module_data:
#                     encrypted_data = self.encrypt_data(str(module_data), seed_data)
#
#             return {
#                 "message": "Login successful with OAuth" if client_login else "Login successful",
#                 "user_info": user_info,
#                 "token": token,
#                 "refresh_token": refresh_token,
#                 "user_access_control": user_access,
#                 "module_key": encrypted_data
#             }, 200
#
#     def post(self):
#         data = request.get_json()
#         headers = dict(request.headers)
#         remote_addr = request.remote_addr
#         future = executor.submit(self.threaded_post, data, headers, remote_addr)
#         return future.result()
#
#
#     # @limiter.limit("5 per minute")
#     def post(self):
#         try:
#
#
#
# class RefreshToken(Resource):
#
#     def threaded_refresh(self, refresh_token, headers, flask_app):
#         with flask_app.app_context():
#             try:
#                 print("inside try refresh class")
#                 auth_token = headers.get('Oauth')
#                 if not auth_token:
#                     return {"message": "Auth token missing in headers"}, 400
#                 # data = request.get_json()
#                 refresh_token = refresh_token
#
#                 if not refresh_token:
#                     return {"message": "Refresh token is required"}, 400
#
#                 try:
#                     decoded = jwt.decode(refresh_token, 'myrefresh12345', algorithms=["HS256"])
#                     user_id = decoded['user_id']
#                     user = DVLogin.query.filter_by(dv_user_id=user_id, dv_is_active=1).first()
#
#                     if user is None:
#                         return {"message": "User not found"}, 404
#
#                     expiry_datetime = datetime.now() + timedelta(hours=1)
#                     refresh_expiry_datetime = datetime.now() + timedelta(minutes=70)
#                     new_token = jwt.encode({
#                         'user_id': user.dv_user_id,
#                         'exp': expiry_datetime
#                     }, 'mytoken12345', algorithm="HS256")
#
#                     new_refresh_token = jwt.encode({
#                         'user_id': user.dv_user_id,
#                         'exp': refresh_expiry_datetime
#                     }, 'myrefresh12345', algorithm="HS256")
#
#                     return {
#                         "message": "Token refreshed successfully",
#                         "token": new_token,
#                         "refresh_token": new_refresh_token
#                     }, 200
#
#                 except jwt.ExpiredSignatureError:
#                     return {"message": "Refresh token has expired"}, 401
#                 except jwt.InvalidTokenError:
#                     return {"message": "Invalid refresh token"}, 401
#
#             except Exception as e:
#                 return {"message": "An error occurred", "error": str(e)}, 500
#
#
#     def post(self):
#         data = request.get_json()
#         refresh_token = data.get('refresh-token')
#         headers = dict(request.headers)
#         print("refresh header: ", headers)
#
#         if not refresh_token:
#             return {"message": "Refresh token is required"}, 400
#
#         future = executor.submit(self.threaded_refresh, refresh_token, headers, current_app._get_current_object())
#         return future.result()
#
#
#
#
#
# class RefreshToken(Resource):
#     def __init__(self, app=None):
#         self.app = app
#
#     def process_refresh(self, refresh_token, oauth_token):
#         try:
#             # Decode and validate refresh token
#             decoded = jwt.decode(refresh_token, 'myrefresh12345', algorithms=["HS256"])
#             user_id = decoded.get('user_id')
#
#             if not user_id:
#                 return {"message": "Invalid refresh token payload"}, 401
#
#             # Fetch user from DB
#             user = DVLogin.query.filter_by(dv_user_id=user_id, dv_is_active=1).first()
#             if not user:
#                 return {"message": "User not found"}, 404
#
#             # Generate new tokens
#             expiry_datetime = datetime.now() + timedelta(hours=1)
#             refresh_expiry_datetime = datetime.now() + timedelta(minutes=70)
#
#             new_token = jwt.encode({
#                 'user_id': user.dv_user_id,
#                 'exp': expiry_datetime
#             }, 'mytoken12345', algorithm="HS256")
#
#             new_refresh_token = jwt.encode({
#                 'user_id': user.dv_user_id,
#                 'exp': refresh_expiry_datetime
#             }, 'myrefresh12345', algorithm="HS256")
#
#             return {
#                 "message": "Token refreshed successfully",
#                 "token": new_token,
#                 "refresh_token": new_refresh_token
#             }, 200
#
#         except jwt.ExpiredSignatureError:
#             return {"message": "Refresh token has expired"}, 401
#         except jwt.InvalidTokenError:
#             return {"message": "Invalid refresh token"}, 401
#         except Exception as e:
#             return {"message": "Unexpected error", "error": str(e)}, 500
#
#     def post(self):
#         try:
#             data = request.get_json()
#             refresh_token = data.get("refresh-token")
#             oauth_token = request.headers.get("Oauth")
#
#             if not refresh_token:
#                 return {"message": "Missing refresh-token in body"}, 400
#             if not oauth_token:
#                 return {"message": "Missing Oauth header"}, 400
#
#             # Submit in background thread
#             future = executor.submit(self.process_refresh, refresh_token, oauth_token)
#             return future.result()
#
#         except Exception as e:
#             return {"message": "Unexpected error", "error": str(e)}, 500


from concurrent.futures import ThreadPoolExecutor
from flask import request, current_app
from flask_restful import Resource
from datetime import datetime, timedelta
import jwt
import requests
import os
import base64

# Import your models and the 'db' instance
from models import db, DVLogin, DVUserAccessControl, DVUserModuleMapping, DVModuleInfo
from flask_bcrypt import Bcrypt


# Assuming these are in a separate file as they were before
# from views.log import log_audit_action
# from views.global_variables import cleanup_blacklisted_tokens

# A placeholder for the log function if it's not available
def log_audit_action(*args, **kwargs):
    print(f"AUDIT: {args}, {kwargs}")


# A placeholder for the cleanup function
def cleanup_blacklisted_tokens():
    pass


# Other crypto imports
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

bcrypt = Bcrypt()
executor = ThreadPoolExecutor(max_workers=10)


class Login(Resource):
    def __init__(self, token_cache=None):
        self.token_cache = token_cache

    # ... your helper methods like _introspect_token and encrypt_data ...

    def derive_aes_key(self, seed, salt):
        hkdf = HKDF(
                    algorithm=hashes.SHA256(),
                    length=32,
                    salt=salt,
                    info=b"encryption",
                    backend=default_backend()
                )
        return hkdf.derive(seed)

        def fix_base64_padding(self, b64_string):
            return b64_string + "=" * ((4 - len(b64_string) % 4) % 4)

        def encrypt_data(self, data, base64_seed):
            try:
                base64_seed = self.fix_base64_padding(base64_seed)
                seed = base64.b64decode(base64_seed)
                salt = os.urandom(16)
                key = self.derive_aes_key(seed, salt)
                iv = os.urandom(16)

                cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
                encryptor = cipher.encryptor()

                padder = padding.PKCS7(128).padder()
                padded_data = padder.update(data.encode()) + padder.finalize()
                encrypted = encryptor.update(padded_data) + encryptor.finalize()
                return base64.b64encode(salt + iv + encrypted).decode()
            except Exception as e:
                return f"Encryption Error: {e}"

        def introspect_token(self, oauth):
            try:
                introspect_url = os.getenv('INTROSPECT_URL')
                data = {
                    'client_id': os.getenv('PICONTROL_CLIENTID'),
                    'client_secret': os.getenv('PICONTROL_SECRET'),
                    'token': oauth
                }
                headers = {'Content-Type': 'application/x-www-form-urlencoded'}
                response = requests.post(introspect_url, headers=headers, data=data, timeout=5, verify=False)
                return response.status_code == 200 and response.json().get('active', False)
            except Exception:
                return False

        def fetch_user(self, username):
            return DVLogin.query.filter_by(dv_username=username, dv_is_active=1).first()

    def _get_module_data(self, user_id):
        """This still needs the app context, so we'll call it from the main thread."""
        return db.session.query(
            DVUserModuleMapping, DVModuleInfo
        ).join(
            DVModuleInfo, DVUserModuleMapping.dv_module_sr_no == DVModuleInfo.dv_sr_no
        ).filter(
            DVUserModuleMapping.dv_user_id == user_id
        ).all()

    def _threaded_task(self, user_id, seed_data=None, module_data=None):
        """
        MODIFIED: This function now only performs tasks that DON'T need the app context.
        """
        # --- Generate Tokens ---
        expiry_datetime = datetime.now() + timedelta(hours=1)
        token = jwt.encode({'user_id': user_id, 'exp': expiry_datetime}, 'mytoken12345', algorithm="HS256")
        refresh_token = jwt.encode({'user_id': user_id, 'exp': datetime.now() + timedelta(minutes=70)},
                                   'myrefresh12345', algorithm="HS256")

        # --- Encrypt Data (if needed) ---
        encrypted_data = ""
        if seed_data and module_data:
            encrypted_data = self.encrypt_data(str(module_data), seed_data)

        return {
            "token": token,
            "refresh_token": refresh_token,
            "encrypted_data": encrypted_data,
            "expiry_timestamp": int(expiry_datetime.timestamp())
        }

    def post(self):
        """
        MODIFIED: All database and context-aware logic is now in the main thread.
        """
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')

        # --- Step 1: Authentication (uses the database) ---
        user = DVLogin.query.filter_by(dv_username=username, dv_is_active=1).first()

        if not user or not bcrypt.check_password_hash(user.dv_password_hash, password):
            # log_audit_action(...)
            return {"message": "Invalid username or password"}, 401

        # --- Step 2: Fetch all other data from the database ---
        user_access_present = DVUserAccessControl.query.filter_by(dv_user_id=user.dv_user_id).first() is not None

        module_data_to_pass = None
        seed_data = data.get('seed_data')
        if seed_data:
            # Fetch module data here, inside the app context
            module_data_results = self._get_module_data(user.dv_user_id)
            module_data_to_pass = [{
                "module_type": info.dv_module, "minio_link": info.dv_url,  # ...etc
            } for mapping, info in module_data_results]

        # --- Step 3: Offload only CPU-bound tasks to the background thread ---
        future = executor.submit(
            self._threaded_task,
            user.dv_user_id,  # Pass the user ID
            seed_data,
            module_data_to_pass
        )

        # --- Step 4: Assemble the final response ---
        user_info = {
            "username": user.dv_username,
            "department": user.dv_department,
            "full_name": user.dv_full_name,
            "job_role": user.dv_job_post,
            "role": user.dv_role_id
        }

        # Get the results from the background thread
        thread_results = future.result()
        user_info["expiry_datetime"] = thread_results["expiry_timestamp"]

        # log_audit_action(...)

        return {
            "message": "Login successful",
            "user_info": user_info,
            "token": thread_results["token"],
            "refresh_token": thread_results["refresh_token"],
            "user_access_control": user_access_present,
            "module_key": thread_results["encrypted_data"]
        }, 200

class RefreshToken(Resource):
    """A single, clean version of the RefreshToken resource."""

    def _process_refresh(self, refresh_token):
        try:
            decoded = jwt.decode(refresh_token, 'myrefresh12345', algorithms=["HS256"])
            user = DVLogin.query.filter_by(dv_user_id=decoded['user_id'], dv_is_active=1).first()
            if not user: return {"message": "User not found"}, 404

            expiry = datetime.now() + timedelta(hours=1)
            new_token = jwt.encode({'user_id': user.dv_user_id, 'exp': expiry}, 'mytoken12345', algorithm="HS256")
            new_refresh = jwt.encode({'user_id': user.dv_user_id, 'exp': datetime.now() + timedelta(minutes=70)},
                                     'myrefresh12345', algorithm="HS256")

            return {"message": "Token refreshed", "token": new_token, "refresh_token": new_refresh}, 200
        except jwt.ExpiredSignatureError:
            return {"message": "Refresh token has expired"}, 401
        except jwt.InvalidTokenError:
            return {"message": "Invalid refresh token"}, 401

    def post(self):
        data = request.get_json()
        if not data or not data.get("refresh-token"): return {"message": "Missing refresh-token"}, 400
        return self._process_refresh(data.get("refresh-token"))