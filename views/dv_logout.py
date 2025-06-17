import datetime
from flask import  request
from flask_restful import Resource
from dotenv import load_dotenv
from views.log import log_audit_action
from datetime import datetime, timedelta
from views.token_required import token_required
import os
from views.global_variables import blacklisted_tokens, cleanup_blacklisted_tokens

load_dotenv()


class Logout(Resource):
    def __init__(self, app=None, token_cache=None):
        self.app = app
        self.token_cache = token_cache

    @token_required
    def post(self, *args, **kwargs):
        try:
            print("1-->",blacklisted_tokens)
            cleanup_blacklisted_tokens()
            # current_user =kwargs.get("data['user_id']")
            # print("current user id: ", current_user)
            # if not current_user:
            #     return {"message": "User session not found"}, 401

            token = request.headers.get('x-access-token')
            
            if token:
                print("token", token)
                blacklisted_tokens[token] = datetime.now() + timedelta(hours=int(os.getenv('TOKEN_LOGOUT_EXPIRY')))

            refresh_token = request.headers.get('refresh-token')
            if refresh_token:
                print("refresh token:", refresh_token)
                blacklisted_tokens[refresh_token] = datetime.now() + timedelta(hours=int(os.getenv('TOKEN_LOGOUT_EXPIRY')))

            OAuth = request.headers.get('oauth')
            if OAuth and (OAuth in self.token_cache):
                del self.token_cache[OAuth]

            log_audit_action(
                dv_action='logout',
                dv_remote_ip=request.remote_addr,
                dv_message='User logged out successfully',
                dv_filemetadata_id=None,
                dv_voilation=None,
                # dv_user_id=current_user.dv_user_id,
                dv_status='success'
            )
            print("2-->",blacklisted_tokens)
            return {"message": "Logout successful"}, 200

        except Exception as e:
            # current_user =kwargs.get('CURRENT_USER')
            log_audit_action(
                dv_action='logout',
                dv_remote_ip=request.remote_addr,
                dv_message=str(e)[:200],
                dv_filemetadata_id=None,
                dv_voilation='exception',
                # dv_user_id=current_user.dv_user_id,
                dv_status='failed'
            )
            return {"message": "An error occurred", "error": str(e)}, 500