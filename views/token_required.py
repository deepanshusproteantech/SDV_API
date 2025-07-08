
from flask import Flask, request, jsonify, current_app


from models import db, DVLogin
from datetime import datetime, timedelta
from functools import wraps
import jwt
import os
import requests

from dotenv import load_dotenv
load_dotenv()

def token_required(f):
    def get_token_validation(OAuth):
        introspect_url = os.getenv('INTROSPECT_URL')
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
        data = {
            'client_id': os.getenv('PICONTROL_CLIENTID'),
            'client_secret': os.getenv('PICONTROL_SECRET'),
            'token': OAuth
        }
        response = requests.post(introspect_url, headers=headers, data=data, timeout=5, verify=False)
        if response.status_code == 200:
            token_info = response.json()
            if token_info.get('active'):
                return True
            else:
                return False
        
        return False
            


    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('x-access-token')
        if not token:
            return {"message": "Token is missing!"}, 401
        token_blacklist = current_app.config.get("TOKEN_BLACKLIST")
        if token_blacklist and token in token_blacklist:
            print("Token has been revoked. Please log in again.")
            return {"message": "Token has been revoked. Please log in again."}, 401
        try:
            data = jwt.decode(token, 'mytoken12345', algorithms=["HS256"])
            print("token data: ",data)
            current_user = DVLogin.query.filter_by(dv_user_id=data['user_id']).first()
            
            endpoints =[]
            # endpoints = ['searchfilesfolder', 'updatefolderdetails', 'getfolderfiledetails', 'display_file_shared_by_owner', 'display_shared_owners', 'displaysharedfiles', 'deletefile', 'renamefolder', 'deletefolder',
            #              'listfoldersandfiles', 'dvfolderfiledownloaddetails', 'dvupdateuploadstatus', 'dvuploadentryfile', 'dvcreatefolder',
            #              'filedownloadapi', 'uploadfileapi']
            print(request.endpoint)

            if request.endpoint in endpoints:
                OAuth = request.headers.get('oauth')
                if not OAuth or OAuth == 'None':
                    print('OAuth is missing...')
                    return {"message": "OAuth is missing!"}, 401
                #cache the token ----------    
                token_cache = current_app.config['TOKEN_CACHE']

                if OAuth in token_cache:
                    print('Token found in cache...')
                elif get_token_validation(OAuth):
                    print('Token is valid using api...')
                else:
                    return {"message": "Unable to verify OAuth"}, 401
            else:
                print('Endpoint not in list...')

        except jwt.ExpiredSignatureError:
            return {"message": "Token has expired!"}, 401
        except jwt.InvalidTokenError:
            return {"message": "Token is invalid!"}, 401
        finally:
            db.session.close()
            
        kwargs['CURRENT_USER'] = current_user
        return f(*args, **kwargs)
    return decorated


