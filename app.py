from flask import Flask, jsonify
from flask_cors import CORS, cross_origin
from models import db
from datetime import datetime, timedelta
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv
from flask_migrate import Migrate
#from flask_session import Session
#import cron_schedule
from flask_restful import Api
import os
import redis
from cachetools import TTLCache

# from flask_limiter import Limiter
# from flask_limiter.util import get_remote_address
import redis
import hashlib

from views.dv_get_uploaded_file import DownloadDecryptedFile
from views.dv_login import Login, RefreshToken
from views.dv_upload import UploadFile
from views.dv_logout import Logout
from views.encyption_status import EncryptionStatus
from views.fetch_encryption_status import FetchEncryptionStatus

load_dotenv()

app = Flask(__name__)
cors = CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)
app.config['UPLOADED_FILES_DEST'] = 'uploads'
app.config['SECRET_KEY'] = 'mysecretkey12345'
app.config['SQLALCHEMY_DATABASE_URI']= os.getenv('MYSQL_URL')
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    "pool_size": 20,         # Increase pool size
    "max_overflow": 30,      # Allow extra connections
    "pool_timeout": 60,      # Increase wait time
    "pool_recycle": 1800,    # Prevent stale connections
}
# app.config['SQLALCHEMY_ECHO'] = True
#token_cache = TTLCache(maxsize=1000, ttl=1200)  # Cache for 20 minutes
app.config['TOKEN_CACHE'] = TTLCache(maxsize=1000, ttl=1200)

r = redis.Redis(host='10.101.104.140', port=6379, db=0)

# Ideally defined globally in your Flask app startup code:
TOKEN_BLACKLIST = TTLCache(maxsize=10000, ttl=3*60*60)
app.config['TOKEN_BLACKLIST'] = TOKEN_BLACKLIST

db.init_app(app)
bcrypt = Bcrypt()

with app.app_context():
    db.create_all()
migrate = Migrate(app, db)

api = Api(app)

api.add_resource(Login, '/login', methods=['POST'], resource_class_kwargs={
        # 'app': app,
        'token_cache': app.config['TOKEN_CACHE']
    })
# api.add_resource(Logout, '/logout', methods=['POST'], resource_class_kwargs={
#         'app': app,
#         'token_cache': app.config['TOKEN_CACHE']
#     })
api.add_resource(RefreshToken, '/refresh_token', methods=['POST'])
api.add_resource(UploadFile, "/upload", methods=['POST'], resource_class_kwargs={'flask_app': app})
api.add_resource(DownloadDecryptedFile, "/download", methods=['GET'])
api.add_resource(Logout, "/logout", methods=['POST'], resource_class_kwargs={
        'app': app,
        'token_cache': app.config['TOKEN_CACHE']
    })
api.add_resource(EncryptionStatus, '/encryption_status', methods=['POST'])
api.add_resource(FetchEncryptionStatus, '/fetch_encryption_status', methods=['GET'])

# if __name__ == "__main__":
#     app.run(host='0.0.0.0', port=5000, debug=True)
