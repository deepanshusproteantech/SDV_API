import datetime
from flask import Flask, request
from flask_restful import Resource
from dotenv import load_dotenv

from views.log import log_audit_action
from datetime import datetime, timedelta
from views.token_required import token_required
import os


# from views.global_variables import blacklisted_tokens, cleanup_blacklisted_tokens

load_dotenv()


class Logout(Resource):
    def __init__(self, app=None, token_cache=None):
        self.app = app
        self.token_cache = token_cache

    @token_required
    def post(self, *args, **kwargs):
        try:
            # print("1-->",blacklisted_tokens)
            # cleanup_blacklisted_tokens()
            current_user = kwargs.get('CURRENT_USER')
            if not current_user:
                return {"message": "User session not found"}, 401

            token = request.headers.get('x-access-token')

            # Access your global blacklist from app context
            token_blacklist = self.app.config.get("TOKEN_BLACKLIST")
            # if token_blacklist is None:
            #     token_blacklist = TOKEN_BLACKLIST  # fallback to your global definition

            if token:
                print("token", token)
                # blacklisted_tokens[token] = datetime.now() + timedelta(hours=int(os.getenv('TOKEN_LOGOUT_EXPIRY')))
                # self.token_cache.set(token, 1, ttl=12000)  #
                self.token_cache[token] = 1
                print("Token logged out and cached for 3 hours")
                token_blacklist[token] = True
                print("Token added to blacklist.")

            refresh_token = request.headers.get('refresh-token')
            if refresh_token:
                print("refresh token:", refresh_token)
                # blacklisted_tokens[refresh_token] = datetime.now() + timedelta(hours=int(os.getenv('TOKEN_LOGOUT_EXPIRY')))
                # self.token_cache.set(refresh_token, 1, ttl=12000)  # 3 hours
                self.token_cache[refresh_token] = 1
                print("Refresh token logged out and cached for 3 hours")
                token_blacklist[refresh_token] = True
                print("Refresh token added to blacklist.")

            # Remove OAuth token from cache if it exists
            OAuth = request.headers.get('oauth')
            if OAuth and (self.token_cache.exists(OAuth)):
                self.token_cache.delete(OAuth)

            log_audit_action(
                dv_action='logout',
                dv_remote_ip=request.remote_addr,
                dv_message='User logged out successfully',
                dv_filemetadata_id=None,
                dv_voilation=None,
                dv_user_id=current_user.dv_user_id,
                dv_status='success'
            )
            # print("2-->",blacklisted_tokens)
            return {"message": "Logout successful"}, 200

        except Exception as e:
            current_user = kwargs.get('CURRENT_USER')
            log_audit_action(
                dv_action='logout',
                dv_remote_ip=request.remote_addr,
                dv_message=str(e)[:200],
                dv_filemetadata_id=None,
                dv_voilation='exception',
                dv_user_id=current_user.dv_user_id,
                dv_status='failed'
            )
            return {"message": "An error occurred", "error": str(e)}, 500
