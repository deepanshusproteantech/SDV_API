
from models import DVAuditLogs,db


def log_audit_action(dv_action, dv_remote_ip, dv_message, dv_filemetadata_id=0, dv_voilation=None, dv_user_id=None, dv_status=None, dv_remark1=None, dv_remark2=None,dv_folder_id=None):
    new_log = DVAuditLogs(
        dv_action=dv_action,
        dv_remote_ip=dv_remote_ip,
        dv_message=dv_message,
        dv_filemetadata_id=dv_filemetadata_id,
        dv_voilation=dv_voilation,
        dv_user_id=dv_user_id,
        dv_status=dv_status,
        dv_remark1=dv_remark1,
        dv_remark2=dv_remark2,
        dv_folder_idd=dv_folder_id
    )
    db.session.add(new_log)
    db.session.commit()