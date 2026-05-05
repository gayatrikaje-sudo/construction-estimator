import json

def parse_data(data_str):
    try:
        return json.loads(data_str)
    except:
        return {}