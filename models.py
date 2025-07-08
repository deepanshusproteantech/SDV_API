from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy import text, Index, UniqueConstraint

db = SQLAlchemy()
from sqlalchemy.dialects.mysql import TINYINT, BIGINT
from sqlalchemy import ForeignKey
import uuid
from sqlalchemy import Enum, Boolean, ForeignKey


class DVLogin(db.Model):
    __tablename__ = 'dv_login'
    dv_user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_username = db.Column(db.String(50), unique=True, nullable=False)
    dv_email = db.Column(db.String(100), unique=True, nullable=False)
    dv_password_hash = db.Column(db.String(255), nullable=False)
    dv_full_name = db.Column(db.String(100))
    dv_phone = db.Column(db.String(20))
    dv_department = db.Column(db.String(100))
    dv_job_post = db.Column(db.String(100))
    dv_company_name = db.Column(db.String(100))
    dv_is_active = db.Column(TINYINT(1), nullable=False, default=1)
    dv_created_at = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())
    dv_last_login = db.Column(db.TIMESTAMP, nullable=True)
    dv_role_id = db.Column(db.Integer, ForeignKey('dv_roles.dv_role_id', ondelete='SET NULL'), nullable=True)
    __table_args__ = (
        Index('ix_dv_login_username', 'dv_username'),
        Index('ix_dv_login_email', 'dv_email'),
        Index('ix_dv_login_user_id', 'dv_user_id'),
    )


class DVLoginTrash(db.Model):
    __tablename__ = 'dv_login_trash'
    dv_user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_username = db.Column(db.String(50), unique=True, nullable=False)
    dv_email = db.Column(db.String(100), unique=True, nullable=False)
    dv_password_hash = db.Column(db.String(255), nullable=False)
    dv_full_name = db.Column(db.String(100))
    dv_phone = db.Column(db.String(20))
    dv_department = db.Column(db.String(100))
    dv_job_post = db.Column(db.String(100))
    dv_company_name = db.Column(db.String(100))
    dv_is_active = db.Column(TINYINT(1), nullable=False, default=1)
    dv_created_at = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())
    dv_last_login = db.Column(db.TIMESTAMP, nullable=True)
    dv_role_id = db.Column(db.Integer, ForeignKey('dv_roles.dv_role_id', ondelete='SET NULL'), nullable=True)


class DVGroups(db.Model):
    __tablename__ = 'dv_groups'
    dv_group_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_group_name = db.Column(db.String(100), unique=True, nullable=False)
    dv_group_description = db.Column(db.Text)
    dv_created_at = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())
    __table_args__ = (
        Index('ix_dv_groups_group_name', 'dv_group_name'),
        Index('ix_dv_groups_group_id', 'dv_group_id'),
    )


class DVUserGroupMapping(db.Model):
    __tablename__ = 'dv_user_group_mapping'
    dv_user_id = db.Column(db.Integer, ForeignKey('dv_login.dv_user_id', ondelete='CASCADE'), primary_key=True)
    dv_group_id = db.Column(db.Integer, ForeignKey('dv_groups.dv_group_id', ondelete='CASCADE'), primary_key=True)
    dv_added_at = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())
    __table_args__ = (
        Index('ix_dv_user_group_mapping_user_id', 'dv_user_id'),
        Index('ix_dv_user_group_mapping_group_id', 'dv_group_id'),
    )


class DVRoles(db.Model):
    __tablename__ = 'dv_roles'
    dv_role_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_role_name = db.Column(db.String(50), unique=True, nullable=False)
    __table_args__ = (
        Index('ix_dv_roles_role_id', 'dv_role_id'),
    )


class DVFunctions(db.Model):
    __tablename__ = 'dv_functions'
    dv_function_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_function_name = db.Column(db.String(100), unique=True, nullable=False)
    __table_args__ = (
        Index('ix_dv_functions_function_id', 'dv_function_id'),
    )


class DVRoleFunctionMapping(db.Model):
    __tablename__ = 'dv_role_function_mapping'
    dv_role_id = db.Column(db.Integer, ForeignKey('dv_roles.dv_role_id', ondelete='CASCADE'), primary_key=True)
    dv_function_id = db.Column(db.Integer, ForeignKey('dv_functions.dv_function_id', ondelete='CASCADE'),
                               primary_key=True)
    dv_is_allowed = db.Column(db.Boolean, nullable=False)
    __table_args__ = (
        Index('ix_dv_functions_mapping_function_id', 'dv_function_id'),
        Index('ix_dv_functions_mapping_role_id', 'dv_role_id'),
    )


class DVFileMetadata(db.Model):
    __tablename__ = 'dv_file_metadata'
    dv_sr_no = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_filename = db.Column(db.String(255), nullable=True)
    dv_bucket_name = db.Column(db.String(100), nullable=True)
    dv_bucket_path = db.Column(db.String(500))
    dv_enc_file_size = db.Column(BIGINT, nullable=True)
    dv_enc_file_hash = db.Column(db.String(255), nullable=True)
    dv_user_metadata = db.Column(db.Text)
    dv_acl_metadata = db.Column(db.Text)
    dv_client_transaction = db.Column(db.String(255))
    dv_transaction_no = db.Column(db.String(50), default=lambda: str(uuid.uuid4()), nullable=True)
    dv_filename_in_s3 = db.Column(db.String(255), nullable=True)
    dv_file_version = db.Column(db.Integer, default=1)
    dv_etag = db.Column(db.String(255))
    dv_owner_userid = db.Column(db.Integer, ForeignKey('dv_login.dv_user_id'))
    dv_s3_upload_status = db.Column(TINYINT(1), nullable=True, default=0)
    dv_upload_datetime = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())
    dv_last_health_check_datetime = db.Column(db.TIMESTAMP, nullable=True)
    dv_health_status = db.Column(db.Boolean, nullable=True, default=True)
    dv_remark = db.Column(db.Text)
    dv_is_present = db.Column(Enum('1', '2', '3', name='is_present_enum'), nullable=True,
                              default='1')  ## 1 - present  0 - softdelete  2 - hard delete
    dv_delete_date = db.Column(db.TIMESTAMP, nullable=True)
    dv_user_module_mapping_id = db.Column(db.Integer, nullable=True)

    owner = db.relationship('DVLogin', backref='files', lazy=True)
    __table_args__ = (
        Index('ix_dv_file_metadata_sr_no', 'dv_sr_no'),
        Index('ix_dv_file_metadata_filename', 'dv_filename'),
        Index('ix_dv_file_metadata_etag', 'dv_etag'),
        Index('ix_dv_file_metadata_enc_file_hash', 'dv_enc_file_hash'),
        Index('ix_dv_file_metadata_transaction_no', 'dv_transaction_no'),
        Index('ix_dv_file_metadata_filename_in_s3', 'dv_filename_in_s3'),
    )


class DVVisibility(db.Model):
    __tablename__ = 'dv_visibility'
    dv_visibility_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_data_id = db.Column(db.Integer, ForeignKey('dv_file_metadata.dv_sr_no', ondelete='CASCADE'), nullable=False)
    dv_user_id = db.Column(db.Integer, ForeignKey('dv_login.dv_user_id', ondelete='SET NULL'), nullable=True)
    dv_group_id = db.Column(db.Integer, ForeignKey('dv_groups.dv_group_id', ondelete='SET NULL'), nullable=True)
    __table_args__ = (
        Index('ix_dv_visibility_visibility_id', 'dv_visibility_id'),
        Index('ix_dv_visibility_data_id', 'dv_data_id'),
        Index('ix_dv_visibility_user_id', 'dv_user_id'),
        Index('ix_dv_visibility_group_id', 'dv_group_id'),
    )


class HealthCheck(db.Model):
    __tablename__ = 'dv_health_check'
    dv_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_status = db.Column(db.String(100), nullable=False)
    dv_start_date = db.Column(db.DateTime, nullable=True)
    dv_missing_count = db.Column(db.Integer, nullable=True)
    dv_job_id = db.Column(db.String(50), nullable=False)
    dv_files_scanned = db.Column(db.Integer, nullable=True)
    dv_end_date = db.Column(db.DateTime, nullable=True)
    dv_corrupted_count = db.Column(db.Integer, nullable=True)
    dv_action = db.Column(db.String(100), nullable=True)
    dv_file_start_index = db.Column(db.BigInteger)
    dv_file_end_index = db.Column(db.BigInteger)
    dv_not_scanned = db.Column(db.Text)
    dv_corrupted_files = db.Column(db.Text)
    dv_missing_files = db.Column(db.Text)
    dv_remark = db.Column(db.String(100), nullable=True)
    dv_progress = db.Column(db.Integer, nullable=True)
    __table_args__ = (
        Index('ix_dv_health_check_id', 'dv_id'),
        Index('ix_dv_health_check_status', 'dv_status'),
        Index('ix_dv_health_check_job_id', 'dv_job_id'),
    )


class CrontabTiming(db.Model):
    __tablename__ = 'dv_crontab_timing'
    dv_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_cron_name = db.Column(db.String(100), nullable=False)
    dv_timing_type = db.Column(Enum('daily', 'weekly', 'monthly', 'yearly', name='timing_type_enum'), nullable=False)
    dv_cron_time = db.Column(db.String(10), nullable=False)  # Format: HH:MM
    dv_day_of_week = db.Column(db.String(10), nullable=True)  # For weekly
    dv_date_of_month = db.Column(db.String(10), nullable=True)  # For monthly
    dv_date_of_year = db.Column(db.String(10), nullable=True)  # For yearly
    dv_created_at = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    dv_is_active = db.Column(db.Boolean, nullable=False)
    __table_args__ = (
        Index('ix_dv_crontab_timing_cron_name', 'dv_cron_name'),
        Index('ix_dv_crontab_timing_timing_type', 'dv_timing_type'),
        Index('ix_dv_crontab_timing_day_of_week', 'dv_day_of_week'),
        Index('ix_dv_crontab_timing_date_of_month', 'dv_date_of_month'),
        Index('ix_dv_crontab_timing_date_of_year', 'dv_date_of_year'),
        Index('ix_dv_crontab_timing_created_at', 'dv_created_at'),
        Index('ix_dv_crontab_timing_is_active', 'dv_is_active'),
    )


class DVAuditLogs(db.Model):
    __tablename__ = 'dv_audit_logs'
    dv_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_action = db.Column(db.String(255), nullable=False)
    dv_remote_ip = db.Column(db.String(255))
    dv_message = db.Column(db.Text)
    dv_filemetadata_id = db.Column(db.BigInteger)
    dv_folder_idd = db.Column(db.BigInteger)
    dv_voilation = db.Column(db.String(255))
    dv_datetime = db.Column(db.TIMESTAMP, default=db.func.current_timestamp())
    dv_user_id = db.Column(db.Integer)
    dv_status = db.Column(db.String(255))
    dv_remark1 = db.Column(db.String(255))
    dv_remark2 = db.Column(db.String(255))

    __table_args__ = (
        Index('ix_dv_audit_logs_action', 'dv_action'),
        Index('ix_dv_audit_logs_remote_ip', 'dv_remote_ip'),
        Index('ix_dv_audit_logs_filemetadata_id', 'dv_filemetadata_id'),
        Index('ix_dv_audit_logs_voilation', 'dv_voilation'),
        Index('ix_dv_audit_logs_datetime', 'dv_datetime'),
        Index('ix_dv_audit_logs_user_id', 'dv_user_id'),
        Index('ix_dv_audit_logs_status', 'dv_status'),
    )


class DVStorageInfo(db.Model):
    __tablename__ = 'dv_storage_info'
    dv_sr_no = db.Column(db.Integer, primary_key=True, autoincrement=True, index=True)
    dv_insert_datetime = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp(), index=True)
    dv_total_file_size = db.Column(BIGINT, nullable=True)
    dv_s3_total_size = db.Column(BIGINT, nullable=True)
    dv_s3_available_size = db.Column(BIGINT, nullable=True)
    dv_s3_occupied_size = db.Column(BIGINT, nullable=True)
    dv_db_total_size = db.Column(BIGINT, nullable=True)
    dv_db_available_size = db.Column(BIGINT, nullable=True)
    dv_db_occupied_size = db.Column(BIGINT, nullable=True)
    __table_args__ = (
        Index('ix_dv_storage_info_sr_no', 'dv_sr_no'),
        Index('ix_dv_storage_info_insert_datetime', 'dv_insert_datetime'),
    )


class DVUserAccessControl(db.Model):
    __tablename__ = 'dv_user_access_control'
    dv_sr_no = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_user_id = db.Column(db.Integer, nullable=False)
    dv_ip = db.Column(db.String(45), nullable=True, default="*")  # IPv6 compatible
    dv_mac = db.Column(db.String(17), nullable=True, default="*")
    dv_os = db.Column(db.String(100), nullable=True, default="*")
    dv_os_version = db.Column(db.String(100), nullable=True, default="*")
    dv_processor_count = db.Column(db.Integer, nullable=True)
    dv_memory_max = db.Column(db.BigInteger, nullable=True)
    dv_total_memory = db.Column(db.BigInteger, nullable=True)
    dv_ram_id = db.Column(db.String(100), nullable=True)
    dv_cpu_id = db.Column(db.String(100), nullable=True)
    dv_subnet = db.Column(db.String(100), nullable=True, default="*")
    dv_approval = db.Column(db.Boolean, nullable=True)
    dv_inst_date = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())
    dv_is_active = db.Column(db.Boolean, nullable=True)
    dv_remark = db.Column(db.Text, nullable=True)
    dv_longitude = db.Column(db.String(50), nullable=True, default="*")
    dv_latitude = db.Column(db.String(50), nullable=True, default="*")
    dv_city = db.Column(db.String(100), nullable=True, default="*")
    dv_state = db.Column(db.String(100), nullable=True, default="*")
    dv_country = db.Column(db.String(100), nullable=True, default="*")

    __table_args__ = (
        Index('ix_dv_system_info_srno', 'dv_sr_no'),
        Index('ix_dv_system_info_user_id', 'dv_user_id'),
        Index('ix_dv_system_info_is_active', 'dv_is_active')
    )


class DVModuleInfo(db.Model):
    __tablename__ = 'dv_module_info'
    dv_sr_no = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_module = db.Column(db.String(100), nullable=False)
    dv_url = db.Column(db.String(255), nullable=True)
    dv_secretkey = db.Column(db.String(255), nullable=True)
    dv_accesskey = db.Column(db.String(255), nullable=True)
    dv_port = db.Column(db.Integer, nullable=True)
    dv_token = db.Column(db.String(255), nullable=True)
    dv_action = db.Column(db.String(100), nullable=True)  ## upload , download
    dv_user_id = db.Column(db.Integer, nullable=True)
    dv_module_username = db.Column(db.String(100), nullable=True)
    dv_module_passwd = db.Column(db.String(255), nullable=True)
    dv_inst_date = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())
    dv_active = db.Column(db.Boolean, nullable=False, default=True)
    dv_bucket = db.Column(db.String(255), nullable=False, default='datavault')

    __table_args__ = (
        Index('ix_dv_module_info_sr_no', 'dv_sr_no'),
        Index('ix_dv_module_info_module', 'dv_module'),
        Index('ix_dv_module_info_user_id', 'dv_user_id'),
        Index('ix_dv_module_info_active', 'dv_active')
    )


class DVUserModuleMapping(db.Model):
    __tablename__ = 'dv_user_module_mapping'
    dv_sr_no = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_user_id = db.Column(db.Integer, ForeignKey('dv_login.dv_user_id'), nullable=True)
    dv_group_id = db.Column(db.Integer, ForeignKey('dv_groups.dv_group_id'), nullable=True, )
    dv_module_sr_no = db.Column(db.Integer, ForeignKey('dv_module_info.dv_sr_no'), nullable=False)
    dv_bucket = db.Column(db.String(255), nullable=True)  # bucket name in case of minio
    dv_path = db.Column(db.String(255), nullable=True)  # folder path in case of sftp and path in case of minio upload
    dv_action = db.Column(db.String(100), nullable=True)  ## upload , download
    dv_module = db.Column(db.String(100), nullable=False)
    dv_inst_date = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())

    __table_args__ = (
        Index('ix_dv_user_module_mapping_sr_no', 'dv_sr_no'),
        Index('ix_dv_user_module_mapping_user_id', 'dv_user_id'),
        Index('ix_dv_user_module_mapping_module_sr_no', 'dv_module_sr_no'),
        Index('ix_dv_user_module_mapping_group_id', 'dv_group_id'),  # Index for new column
        UniqueConstraint('dv_path', 'dv_module', 'dv_bucket', 'dv_action', 'dv_user_id',
                         name='uq_dv_user_module_mapping')
    )


class DVUploadLimits(db.Model):
    __tablename__ = 'dv_upload_limits'
    dv_sr_no = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_user_id = db.Column(db.Integer, ForeignKey('dv_login.dv_user_id', ondelete='CASCADE'), nullable=False)
    dv_upload_limit_size = db.Column(BIGINT, nullable=False)  # Size in bytes
    dv_consumed_limit = db.Column(BIGINT, nullable=False, default=0)  # Consumed size in bytes
    dv_created_at = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())
    __table_args__ = (
        Index('ix_dv_upload_limits_user_id', 'dv_user_id'),
        Index('ix_dv_upload_limits_sr_no', 'dv_sr_no'),
        UniqueConstraint('dv_user_id', name='uq_dv_user_id')
    )


##---------------------------------------------------------------------------------------------------------------------
##----------------------------------------------Folder Structure-----------------------------------------------------------------------
##---------------------------------------------------------------------------------------------------------------------

### DVFolderStr Model

class DVFolderStr(db.Model):
    __tablename__ = 'dv_folder'
    dv_id = db.Column(db.Integer, primary_key=True)
    dv_folder_name = db.Column(db.String(255), nullable=False)
    dv_parent_folder_id = db.Column(db.Integer, db.ForeignKey('dv_folder.dv_id'), nullable=True)
    dv_created_at = db.Column(db.DateTime, default=datetime.now)
    dv_updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    dv_children = db.relationship('DVFolderStr', backref=db.backref('dv_parent', remote_side=[dv_id]), lazy=True)
    dv_user_metadata = db.Column(db.Text)
    dv_acl_metadata = db.Column(db.Text)
    dv_client_transaction = db.Column(db.String(255))
    dv_transaction_no = db.Column(db.String(50), default=lambda: str(uuid.uuid4()), nullable=True)
    dv_owner_userid = db.Column(db.Integer)
    dv_folder_create_status = db.Column(db.String(50))
    dv_remark = db.Column(db.Text)
    dv_user_module_mapping_id = db.Column(db.Integer)
    dv_folder_type = db.Column(db.String(50), nullable=True)  # New column for folder type-- sync or normal
    dv_local_machine_path = db.Column(db.Text, nullable=True)  # New column for local machine path
    dv_files = db.relationship('DVFileStr', backref='dv_folder', cascade="all, delete", lazy=True)
    # for folder sync save the client transaction number at client side
    # for each sync job check the client transaction number is same

    __table_args__ = (
        db.Index('ix_dv_folder_id', 'dv_id'),
        db.Index('ix_dv_folder_parent_folder_id', 'dv_parent_folder_id'),
        db.Index('ix_dv_folder_owner_userid', 'dv_owner_userid'),
    )


### DVFileStr Model

class DVFileStr(db.Model):
    __tablename__ = 'dv_files'
    dv_id = db.Column(db.Integer, primary_key=True)
    dv_file_name = db.Column(db.String(255), nullable=False)
    dv_folder_id = db.Column(db.Integer, db.ForeignKey('dv_folder.dv_id'), nullable=False)
    dv_path = db.Column(db.String(255), nullable=False)
    dv_version = db.Column(db.Integer, default=1, nullable=False)
    dv_created_at = db.Column(db.DateTime, default=datetime.now, nullable=True)
    dv_file_size = db.Column(db.BigInteger, nullable=True)
    dv_file_hash = db.Column(db.String(255), nullable=True)
    dv_user_metadata = db.Column(db.Text, nullable=True)
    dv_acl_metadata = db.Column(db.Text, nullable=True)
    dv_client_transaction = db.Column(db.String(255), nullable=True)
    dv_transaction_no = db.Column(db.String(50), default=lambda: str(uuid.uuid4()), nullable=True)
    dv_etag = db.Column(db.String(255), nullable=True)
    dv_owner_userid = db.Column(db.Integer, nullable=True)
    dv_upload_status = db.Column(db.Boolean, nullable=True)
    dv_upload_datetime = db.Column(db.DateTime, default=datetime.now, nullable=True)
    dv_health_check_status = db.Column(db.Boolean, default=True, nullable=True)
    dv_last_healthcheck_date = db.Column(db.DateTime, nullable=True)
    dv_remark = db.Column(db.Text, nullable=True)
    dv_health_remark = db.Column(db.Text, nullable=True)
    dv_is_present = db.Column(db.Boolean, default=True)
    dv_user_module_mapping_id = db.Column(db.Integer, nullable=True)
    dv_file_type = db.Column(db.String(50), nullable=True)  # New column for file type -- sync or normal
    dv_local_machine_path = db.Column(db.Text, nullable=True)  # New column for local machine path
    dv_view_type = db.Column(db.String(50), nullable=True,
                             default='download')  # New column for view type download or view

    __table_args__ = (
        db.Index('ix_dv_files_id', 'dv_id'),
        db.Index('ix_dv_files_folder_id', 'dv_folder_id'),
        db.Index('ix_dv_files_version', 'dv_version'),
        db.Index('ix_dv_files_owner_userid', 'dv_owner_userid'),
        db.Index('ix_dv_files_upload_status', 'dv_upload_status'),
        db.Index('ix_dv_files_is_present', 'dv_is_present'),
    )


### DVVisibilityForFolder Model

class DVVisibilityForFolder(db.Model):
    __tablename__ = 'dv_visibility_for_folder'
    dv_visibility_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_folder_id = db.Column(db.Integer, db.ForeignKey('dv_folder.dv_id', ondelete='CASCADE'), nullable=False)
    dv_user_id = db.Column(db.Integer, db.ForeignKey('dv_login.dv_user_id', ondelete='SET NULL'), nullable=True)
    dv_group_id = db.Column(db.Integer, db.ForeignKey('dv_groups.dv_group_id', ondelete='SET NULL'), nullable=True)

    __table_args__ = (
        db.Index('ix_dv_visibility_for_folder_visibility_id', 'dv_visibility_id'),
        db.Index('ix_dv_visibility_for_folder_folder_id', 'dv_folder_id'),
        db.Index('ix_dv_visibility_for_folder_user_id', 'dv_user_id'),
        db.Index('ix_dv_visibility_for_folder_group_id', 'dv_group_id'),
    )


### DVVisibilityForFile Model
class DVVisibilityForFile(db.Model):
    __tablename__ = 'dv_visibility_for_file'
    dv_visibility_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_file_id = db.Column(db.Integer, db.ForeignKey('dv_files.dv_id', ondelete='CASCADE'), nullable=False)
    dv_user_id = db.Column(db.Integer, db.ForeignKey('dv_login.dv_user_id', ondelete='SET NULL'), nullable=True)
    dv_group_id = db.Column(db.Integer, db.ForeignKey('dv_groups.dv_group_id', ondelete='SET NULL'), nullable=True)

    __table_args__ = (
        db.Index('ix_dv_visibility_for_file_visibility_id', 'dv_visibility_id'),
        db.Index('ix_dv_visibility_for_file_file_id', 'dv_file_id'),
        db.Index('ix_dv_visibility_for_file_user_id', 'dv_user_id'),
        db.Index('ix_dv_visibility_for_file_group_id', 'dv_group_id'),
    )


class DVFileTrash(db.Model):
    __tablename__ = 'dv_file_trash'
    dv_id = db.Column(db.Integer, primary_key=True)
    dv_file_name = db.Column(db.String(255), nullable=False)
    dv_folder_id = db.Column(db.Integer, nullable=False)
    dv_path = db.Column(db.String(255), nullable=False)
    dv_version = db.Column(db.Integer, default=1, nullable=False)
    dv_created_at = db.Column(db.DateTime, default=datetime.now)
    dv_file_size = db.Column(db.BigInteger)
    dv_file_hash = db.Column(db.String(255))
    dv_user_metadata = db.Column(db.Text)
    dv_acl_metadata = db.Column(db.Text)
    dv_client_transaction = db.Column(db.String(255))
    dv_transaction_no = db.Column(db.String(50), default=lambda: str(uuid.uuid4()), nullable=True)
    dv_etag = db.Column(db.String(255))
    dv_owner_userid = db.Column(db.Integer)
    dv_upload_status = db.Column(db.Boolean)
    dv_upload_datetime = db.Column(db.DateTime, default=datetime.now)
    dv_health_check_status = db.Column(db.Boolean)
    dv_last_healthcheck_date = db.Column(db.DateTime)
    dv_remark = db.Column(db.Text)
    dv_is_present = db.Column(db.Boolean)
    dv_user_module_mapping_id = db.Column(db.Integer)
    dv_delete_datetime = db.Column(db.DateTime, default=datetime.now)
    dv_view_type = db.Column(db.String(50), nullable=True,
                             default='download')  # New column for view type download or view

    __table_args__ = (
        db.Index('ix_dv_trash_id', 'dv_id'),
        db.Index('ix_dv_trash_folder_id', 'dv_folder_id'),
        db.Index('ix_dv_trash_version', 'dv_version'),
        db.Index('ix_dv_trash_owner_userid', 'dv_owner_userid'),
        db.Index('ix_dv_trash_upload_status', 'dv_upload_status'),
        db.Index('ix_dv_trash_is_present', 'dv_is_present'),
    )


class DVFolderTrash(db.Model):
    __tablename__ = 'dv_folder_trash'
    dv_id = db.Column(db.Integer, primary_key=True)
    dv_folder_name = db.Column(db.String(255), nullable=False)
    dv_parent_folder_id = db.Column(db.Integer, nullable=True)
    dv_created_at = db.Column(db.DateTime, default=datetime.now)
    dv_updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    dv_user_metadata = db.Column(db.Text)
    dv_acl_metadata = db.Column(db.Text)
    dv_client_transaction = db.Column(db.String(255))
    dv_transaction_no = db.Column(db.String(50), default=lambda: str(uuid.uuid4()), nullable=True)
    dv_owner_userid = db.Column(db.Integer)
    dv_folder_create_status = db.Column(db.String(50))
    dv_remark = db.Column(db.Text)
    dv_user_module_mapping_id = db.Column(db.Integer)
    dv_deleted_datetime = db.Column(db.DateTime, default=datetime.now)  # New column for delete datetime

    __table_args__ = (
        db.Index('ix_dv_folder_trash_id', 'dv_id'),
        db.Index('ix_dv_folder_trash_parent_folder_id', 'dv_parent_folder_id'),
        db.Index('ix_dv_folder_trash_owner_userid', 'dv_owner_userid'),
    )


class DVShiftOwnership(db.Model):
    __tablename__ = 'dv_shift_ownership'
    dv_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_original_owner_id = db.Column(db.Integer, nullable=False)
    dv_to_owner_id = db.Column(db.Integer, nullable=False)
    dv_done_by_user_id = db.Column(db.Integer, nullable=False)
    dv_is_approved = db.Column(db.Boolean, nullable=False, default=False)
    dv_approval_user_id = db.Column(db.Integer, nullable=True)
    dv_approval_datetime = db.Column(db.DateTime, nullable=True)
    dv_datetime = db.Column(db.DateTime, default=datetime.now, nullable=False)

    __table_args__ = (
        db.Index('ix_dv_shift_ownership_original_owner_id', 'dv_original_owner_id'),
        db.Index('ix_dv_shift_ownership_to_owner_id', 'dv_to_owner_id'),
        db.Index('ix_dv_shift_ownership_done_by_user_id', 'dv_done_by_user_id'),
        db.Index('ix_dv_shift_ownership_is_approved', 'dv_is_approved'),
        db.Index('ix_dv_shift_ownership_approval_user_id', 'dv_approval_user_id'),
    )


class DVNotification(db.Model):
    __tablename__ = 'dv_notifications'
    dv_notification_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    dv_user_id_from = db.Column(db.Integer, nullable=True)
    dv_user_id_for = db.Column(db.Integer, nullable=False)
    dv_message = db.Column(db.String(255), nullable=False)
    dv_is_read = db.Column(db.Boolean, default=False, nullable=False)
    dv_created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    dv_updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    __table_args__ = (
        db.Index('ix_dv_notifications_user_id', 'dv_user_id_for'),
        db.Index('ix_dv_notifications_is_read', 'dv_is_read'),
    )



class DVFileUploadStatus(db.Model):
    __tablename__ = 'dv_file_upload_status'

    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(100), unique=True, nullable=False, index=True)
    filename = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='PENDING')  # PENDING | UPLOADING | SUCCESS | FAILED
    minio_path = db.Column(db.String(512), nullable=True)  # NEW: store full object path
    etag = db.Column(db.String(255), nullable=True)  # MinIO etag if uploaded
    error_message = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now())
    updated_at = db.Column(db.DateTime, default=datetime.now(), onupdate=datetime.now())

    __table_args__ = (
        db.Index('ix_transaction_id_status', 'transaction_id', 'status'),
    )

class DVEncryptionStatus(db.Model):
    __tablename__ = 'dv_encryption_status'
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(100), unique=True, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='PENDING')
    message = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.Index('ix_transaction_id', 'transaction_id'),
    )