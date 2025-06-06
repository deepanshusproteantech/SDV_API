
from flask import Flask, request, jsonify
from models import db,DVUserAccessControl
from dotenv import load_dotenv
from flask_restful import Resource
from views.token_required import token_required
from views.log import log_audit_action
import json
from views import encdec


key_mapping = {
    'max_memory_mb': 'dv_memory_max',
    'cpu_id': 'dv_cpu_id',
    'total_memory_mb': 'dv_total_memory',
    'processor_count': 'dv_processor_count',
    'mac_address': 'dv_mac',
    'os_version': 'dv_os_version',
    'os_name': 'dv_os',
    'ip_address': 'dv_ip',
    'ram_id': 'dv_ram_id'
}
fixed_key = b'kbewfujcdsmabcnalhehugr2y3hebsja'


def check_access(current_user):
    
    sys_graph = request.headers.get('sys-graph')
    if not sys_graph:
        return {"message": "sys-graph header missing"}, 400
    print(sys_graph)
    sys_info = json.loads(encdec.decrypt_json(sys_graph,fixed_key))
    print(sys_info)

    user_access = DVUserAccessControl.query.filter_by(dv_user_id=current_user.dv_user_id, dv_is_active=True).all()
    if not user_access:
        return {"message": "User access not found"}, 402

    user_access_list = [{
        "dv_ip": record.dv_ip,
        "dv_mac": record.dv_mac,
        "dv_os": record.dv_os,
        "dv_os_version": record.dv_os_version,
        "dv_processor_count": record.dv_processor_count,
        "dv_memory_max": record.dv_memory_max,
        "dv_total_memory": record.dv_total_memory,
        "dv_ram_id": record.dv_ram_id,
        "dv_cpu_id": record.dv_cpu_id,
        "dv_longitude": record.dv_longitude,
        "dv_latitude": record.dv_latitude,
        "dv_city": record.dv_city,
        "dv_state": record.dv_state,
        "dv_country": record.dv_country
    } for record in user_access]

    #print(user_access_list)
    temp_keys = {}
    for i in user_access_list:
        for key, value in i.items():
            if value == '*' or value == 0:
                temp_keys[key] = value
    for i in user_access_list:
        for key in list(i.keys()): 
            if key in temp_keys:
                del i[key]
    result = [item for item in user_access_list if item]
    #print(result)

    if len(result) != 0:
        converted_sys_info = {key_mapping.get(k, k): v for k, v in sys_info.items()}
        result_keys = set(result[0].keys())
        filtered_sys_info = {k: v for k, v in converted_sys_info.items() if k in result_keys}
        is_present = filtered_sys_info in result

        if is_present:
            print("Access Granted1!")
        else:
            return {"message": "User access not allowed on this device."}, 404

    else:
        print("All are * access granted!")

