
import hmac
import hashlib
import requests
import string
import random
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import json
from protobuf_decoder.protobuf_decoder import Parser
import codecs
import time
from datetime import datetime
from colorama import Fore,Style
import urllib3
import os
import sys
import base64
import concurrent.futures
from threading import Lock
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Disable only the InsecureRequestWarning
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Initialize colorama
red = Fore.RED
lg = Fore.LIGHTGREEN_EX
green = Fore.GREEN
bold = Style.BRIGHT
purpel = Fore.MAGENTA
hex_key = "32656534343831396539623435393838343531343130363762323831363231383734643064356437616639643866376530306331653534373135623764316533"
key = bytes.fromhex(hex_key)

# Telegram Bot Configuration
BOT_TOKEN = "8468940714:AAGeqJZ9ZfyL1l9uVoSsFhko9Wmyu2PLu10"
active_jobs = {}
job_lock = Lock()

REGION_LANG = {"ME": "ar","IND": "hi","ID": "id","VN": "vi","TH": "th","BD": "bn","PK": "ur","TW": "zh","EU": "en","CIS": "ru","NA": "en","SAC": "es","BR": "pt"}
REGION_URLS = {"IND": "https://client.ind.freefiremobile.com/","ID": "https://clientbp.ggblueshark.com/","BR": "https://client.us.freefiremobile.com/","ME": "https://clientbp.common.ggbluefox.com/","VN": "https://clientbp.ggblueshark.com/","TH": "https://clientbp.common.ggbluefox.com/","CIS": "https://clientbp.ggblueshark.com/","BD": "https://clientbp.ggblueshark.com/","PK": "https://clientbp.ggblueshark.com/","SG": "https://clientbp.ggblueshark.com/","NA": "https://client.us.freefiremobile.com/","SAC": "https://client.us.freefiremobile.com/","EU": "https://clientbp.ggblueshark.com/","TW": "https://clientbp.ggblueshark.com/"}

# Thread-safe file writing
file_lock = Lock()

def get_region(language_code: str) -> str:
    return REGION_LANG.get(language_code)

def get_region_url(region_code: str) -> str:
    """Return URL for a given region code"""
    return REGION_URLS.get(region_code, None)

def EnC_Vr(N):
    if N < 0: ''
    H = []
    while True:
        BesTo = N & 0x7F ; N >>= 7
        if N: BesTo |= 0x80
        H.append(BesTo)
        if not N: break
    return bytes(H)
    
def DEc_Uid(H):
    n = s = 0
    for b in bytes.fromhex(H):
        n |= (b & 0x7F) << s
        if not b & 0x80: break
        s += 7
    return n
    
def CrEaTe_VarianT(field_number, value):
    field_header = (field_number << 3) | 0
    return EnC_Vr(field_header) + EnC_Vr(value)

def CrEaTe_LenGTh(field_number, value):
    field_header = (field_number << 3) | 2
    encoded_value = value.encode() if isinstance(value, str) else value
    return EnC_Vr(field_header) + EnC_Vr(len(encoded_value)) + encoded_value

def CrEaTe_ProTo(fields):
    packet = bytearray()    
    for field, value in fields.items():
        if isinstance(value, dict):
            nested_packet = CrEaTe_ProTo(value)
            packet.extend(CrEaTe_LenGTh(field, nested_packet))
        elif isinstance(value, int):
            packet.extend(CrEaTe_VarianT(field, value))           
        elif isinstance(value, str) or isinstance(value, bytes):
            packet.extend(CrEaTe_LenGTh(field, value))           
    return packet

def E_AEs(Pc):
    Z = bytes.fromhex(Pc)
    key = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
    iv = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
    K = AES.new(key , AES.MODE_CBC , iv)
    R = K.encrypt(pad(Z , AES.block_size))
    return bytes.fromhex(R.hex())

def generate_random_name():
    characters = string.ascii_letters + string.digits
    name = 'Satyam'+''.join(random.choice(characters) for _ in range(6)).upper()
    return name

def generate_custom_password(random_length=9):
    characters = string.ascii_letters + string.digits
    random_part = ''.join(random.choice(characters) for _ in range(random_length)).upper()
    return f"J4TNXxFFIND_{random_part}"

def create_acc(region):
    password = generate_custom_password()
    data = f"password={password}&client_type=2&source=2&app_id=100067"
    message = data.encode('utf-8')
    signature = hmac.new(key, message, hashlib.sha256).hexdigest()

    url = "https://100067.connect.garena.com/oauth/guest/register"

    headers = {
        "User-Agent": "GarenaMSDK/4.0.19P8(ASUS_Z01QD ;Android 12;en;US;)",
        "Authorization": "Signature " + signature,
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept-Encoding": "gzip",
        "Connection": "Keep-Alive"
    }

    response = requests.post(url, headers=headers, data=data)
    try:
        uid = response.json()['uid']
        return token(uid, password,region)
    except Exception as e:
        return create_acc(region)

def token(uid , password , region):
    url = "https://100067.connect.garena.com/oauth/guest/token/grant"

    headers = {
        "Accept-Encoding": "gzip",
        "Connection": "Keep-Alive",
        "Content-Type": "application/x-www-form-urlencoded",
        "Host": "100067.connect.garena.com",
        "User-Agent": "GarenaMSDK/4.0.19P8(ASUS_Z01QD ;Android 12;en;US;)",
    }

    body = {
        "uid": uid,
        "password": password,
        "response_type": "token",
        "client_type": "2",
        "client_secret": key,
        "client_id": "100067"
    }

    response = requests.post(url, headers=headers, data=body)
    open_id = response.json()['open_id']
    access_token = response.json()["access_token"]
    refresh_token = response.json()['refresh_token']
    
    result = encode_string(open_id)
    field = to_unicode_escaped(result['field_14'])
    field = codecs.decode(field, 'unicode_escape').encode('latin1')
    return Major_Regsiter(access_token , open_id , field, uid, password,region)

def encode_string(original):
    keystream = [
    0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30,
    0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37,
    0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31,
    0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30
    ]
    encoded = ""
    for i in range(len(original)):
        orig_byte = ord(original[i])
        key_byte = keystream[i % len(keystream)]
        result_byte = orig_byte ^ key_byte
        encoded += chr(result_byte)
    return {
        "open_id": original,
        "field_14": encoded
        }

def to_unicode_escaped(s):
    """Convert string to Python-style Unicode escaped string"""
    return ''.join(
        c if 32 <= ord(c) <= 126 else f'\\u{ord(c):04x}'
        for c in s
    )

def Major_Regsiter(access_token , open_id , field , uid , password,region):
    url = "https://loginbp.ggblueshark.com/MajorRegister"
    name = generate_random_name()

    headers = {
        "Accept-Encoding": "gzip",
        "Authorization": "Bearer",   
        "Connection": "Keep-Alive",
        "Content-Type": "application/x-www-form-urlencoded",
        "Expect": "100-continue",
        "Host": "loginbp.ggblueshark.com",
        "ReleaseVersion": "OB50",
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_I005DA Build/PI)",
        "X-GA": "v1 1",
        "X-Unity-Version": "2018.4."
    }

    payload = {
        1: name,
        2: access_token,
        3: open_id,
        5: 102000007,
        6: 4,
        7: 1,
        13: 1,
        14: field,
        15: "en",
        16: 1,
        17: 1

    }

    payload = CrEaTe_ProTo(payload).hex()
    payload = E_AEs(payload).hex()
    body = bytes.fromhex(payload)

    response = requests.post(url, headers=headers, data=body,verify=False)
    return login(uid , password, access_token , open_id , response.content.hex() , response.status_code , name , region)

def encrypt_api(plain_text):
    plain_text = bytes.fromhex(plain_text)
    key = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
    iv = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
    cipher = AES.new(key, AES.MODE_CBC, iv)
    cipher_text = cipher.encrypt(pad(plain_text, AES.block_size))
    return cipher_text.hex()

def chooseregion(data_bytes, jwt_token):
    url = "https://loginbp.ggblueshark.com/ChooseRegion"
    payload = data_bytes
    headers = {
        'User-Agent': "Dalvik/2.1.0 (Linux; U; Android 12; M2101K7AG Build/SKQ1.210908.001)",
        'Connection': "Keep-Alive",
        'Accept-Encoding': "gzip",
        'Content-Type': "application/x-www-form-urlencoded",
        'Expect': "100-continue",
        'Authorization': f"Bearer {jwt_token}",
        'X-Unity-Version': "2018.4.11f1",
        'X-GA': "v1 1",
        'ReleaseVersion': "OB50"
    }
    response = requests.post(url, data=payload, headers=headers,verify=False)
    return response.status_code

def login(uid , password, access_token , open_id, response , status_code , name , region):
    
    lang = get_region(region)
    lang_b = lang.encode("ascii")
    headers = {
        "Accept-Encoding": "gzip",
        "Authorization": "Bearer",
        "Connection": "Keep-Alive",
        "Content-Type": "application/x-www-form-urlencoded",
        "Expect": "100-continue",
        "Host": "loginbp.ggblueshark.com",
        "ReleaseVersion": "OB50",
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_I005DA Build/PI)",
        "X-GA": "v1 1",
        "X-Unity-Version": "2018.4.11f1"
    }    

    payload = b'\x1a\x132025-08-30 05:19:21"\tfree fire(\x01:\x081.114.13B2Android OS 9 / API-28 (PI/rel.cjw.20220518.114133)J\x08HandheldR\nATM MobilsZ\x04WIFI`\xb6\nh\xee\x05r\x03300z\x1fARMv7 VFPv3 NEON VMH | 2400 | 2\x80\x01\xc9\x0f\x8a\x01\x0fAdreno (TM) 640\x92\x01\rOpenGL ES 3.2\x9a\x01+Google|dfa4ab4b-9dc4-454e-8065-e70c733fa53f\xa2\x01\x0e105.235.139.91\xaa\x01\x02'+lang_b+b'\xb2\x01 1d8ec0240ede109973f3321b9354b44d\xba\x01\x014\xc2\x01\x08Handheld\xca\x01\x10Asus ASUS_I005DA\xea\x01@afcfbf13334be42036e4f742c80b956344bed760ac91b3aff9b607a610ab4390\xf0\x01\x01\xca\x02\nATM Mobils\xd2\x02\x04WIFI\xca\x03 7428b253defc164018c604a1ebbfebdf\xe0\x03\xa8\x81\x02\xe8\x03\xf6\xe5\x01\xf0\x03\xaf\x13\xf8\x03\x84\x07\x80\x04\xe7\xf0\x01\x88\x04\xa8\x81\x02\x90\x04\xe7\xf0\x01\x98\x04\xa8\x81\x02\xc8\x04\x01\xd2\x04=/data/app/com.dts.freefireth-PdeDnOilCSFn37p1AH_FLg==/lib/arm\xe0\x04\x01\xea\x04_2087f61c19f57f2af4e7feff0b24d9d9|/data/app/com.dts.freefireth-PdeDnOilCSFn37p1AH_FLg==/base.apk\xf0\x04\x03\xf8\x04\x01\x8a\x05\x0232\x9a\x05\n2019118692\xb2\x05\tOpenGLES2\xb8\x05\xff\x7f\xc0\x05\x04\xe0\x05\xf3F\xea\x05\x07android\xf2\x05pKqsHT5ZLWrYljNb5Vqh//yFRlaPHSO9NWSQsVvOmdhEEn7W+VHNUK+Q+fduA3ptNrGB0Ll0LRz3WW0jOwesLj6aiU7sZ40p8BfUE/FI/jzSTwRe2\xf8\x05\xfb\xe4\x06\x88\x06\x01\x90\x06\x01\x9a\x06\x014\xa2\x06\x014\xb2\x06"GQ@O\x00\x0e^\x00D\x06UA\x0ePM\r\x13hZ\x07T\x06\x0cm\\V\x0ejYV;\x0bU5'
    data = payload
    data = data.replace('afcfbf13334be42036e4f742c80b956344bed760ac91b3aff9b607a610ab4390'.encode(),access_token.encode())
    data = data.replace('1d8ec0240ede109973f3321b9354b44d'.encode(),open_id.encode())
    d = encrypt_api(data.hex())
    
    Final_Payload = bytes.fromhex(d)
    if region.lower() == "me":
        URL = "https://loginbp.common.ggbluefox.com/MajorLogin"
    else:
        URL = "https://loginbp.ggblueshark.com/MajorLogin"
    RESPONSE = requests.post(URL, headers=headers, data=Final_Payload,verify=False) 

    if RESPONSE.status_code == 200:
        if len(RESPONSE.text) < 10:
            return False
        if lang.lower() not in ["ar", "en"]:
            json_result = get_available_room(RESPONSE.content.hex())
            parsed_data = json.loads(json_result)

            BASE64_TOKEN = parsed_data['8']['data']

            if region.lower() == "cis":
                region = "RU"
            fields = {1:region}
            
            fields = bytes.fromhex(encrypt_api(CrEaTe_ProTo(fields).hex()))
            r = chooseregion(fields, BASE64_TOKEN)

            
            if r == 200:
                return login_server(uid , password, access_token , open_id, response , status_code , name , region)
            
        else:
            BASE64_TOKEN = RESPONSE.text[RESPONSE.text.find("eyJhbGciOiJIUzI1NiIsInN2ciI6IjEiLCJ0eXAiOiJKV1QifQ"):-1]
        second_dot_index = BASE64_TOKEN.find(".", BASE64_TOKEN.find(".") + 1)     
        time.sleep(0.1)
        BASE64_TOKEN = BASE64_TOKEN[:second_dot_index+44]
        dat = GET_PAYLOAD_BY_DATA(BASE64_TOKEN,access_token,1,response , status_code , name , uid , password,region)
        return dat

def login_server(uid , password, access_token , open_id, response , status_code , name , region):
    lang = get_region(region)
    lang_b = lang.encode("ascii")

    headers = {
        "Accept-Encoding": "gzip",
        "Authorization": "Bearer",
        "Connection": "Keep-Alive",
        "Content-Type": "application/x-www-form-urlencoded",
        "Expect": "100-continue",
        "Host": "loginbp.ggblueshark.com",
        "ReleaseVersion": "OB50",
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_I005DA Build/PI)",
        "X-GA": "v1 1",
        "X-Unity-Version": "2018.4.11f1"
    }    

    payload = b'\x1a\x132025-08-30 05:19:21"\tfree fire(\x01:\x081.114.13B2Android OS 9 / API-28 (PI/rel.cjw.20220518.114133)J\x08HandheldR\nATM MobilsZ\x04WIFI`\xb6\nh\xee\x05r\x03300z\x1fARMv7 VFPv3 NEON VMH | 2400 | 2\x80\x01\xc9\x0f\x8a\x01\x0fAdreno (TM) 640\x92\x01\rOpenGL ES 3.2\x9a\x01+Google|dfa4ab4b-9dc4-454e-8065-e70c733fa53f\xa2\x01\x0e105.235.139.91\xaa\x01\x02'+lang_b+b'\xb2\x01 1d8ec0240ede109973f3321b9354b44d\xba\x01\x014\xc2\x01\x08Handheld\xca\x01\x10Asus ASUS_I005DA\xea\x01@afcfbf13334be42036e4f742c80b956344bed760ac91b3aff9b607a610ab4390\xf0\x01\x01\xca\x02\nATM Mobils\xd2\x02\x04WIFI\xca\x03 7428b253defc164018c604a1ebbfebdf\xe0\x03\xa8\x81\x02\xe8\x03\xf6\xe5\x01\xf0\x03\xaf\x13\xf8\x03\x84\x07\x80\x04\xe7\xf0\x01\x88\x04\xa8\x81\x02\x90\x04\xe7\xf0\x01\x98\x04\xa8\x81\x02\xc8\x04\x01\xd2\x04=/data/app/com.dts.freefireth-PdeDnOilCSFn37p1AH_FLg==/lib/arm\xe0\x04\x01\xea\x04_2087f61c19f57f2af4e7feff0b24d9d9|/data/app/com.dts.freefireth-PdeDnOilCSFn37p1AH_FLg==/base.apk\xf0\x04\x03\xf8\x04\x01\x8a\x05\x0232\x9a\x05\n2019118692\xb2\x05\tOpenGLES2\xb8\x05\xff\x7f\xc0\x05\x04\xe0\x05\xf3F\xea\x05\x07android\xf2\x05pKqsHT5ZLWrYljNb5Vqh//yFRlaPHSO9NWSQsVvOmdhEEn7W+VHNUK+Q+fduA3ptNrGB0Ll0LRz3WW0jOwesLj6aiU7sZ40p8BfUE/FI/jzSTwRe2\xf8\x05\xfb\xe4\x06\x88\x06\x01\x90\x06\x01\x9a\x06\x014\xa2\x06\x014\xb2\x06"GQ@O\x00\x0e^\x00D\x06UA\x0ePM\r\x13hZ\x07T\x06\x0cm\\V\x0ejYV;\x0bU5'
    data = payload
    data = data.replace('afcfbf13334be42036e4f742c80b956344bed760ac91b3aff9b607a610ab4390'.encode(),access_token.encode())
    data = data.replace('1d8ec0240ede109973f3321b9354b44d'.encode(),open_id.encode())
    d = encrypt_api(data.hex())

    Final_Payload = bytes.fromhex(d)
    if region.lower == "me":
        URL = "https://loginbp.common.ggbluefox.com/MajorLogin"
    else:
        URL = "https://loginbp.ggblueshark.com/MajorLogin"
    RESPONSE = requests.post(URL, headers=headers, data=Final_Payload,verify=False) 
    
    if RESPONSE.status_code == 200:
        if len(RESPONSE.text) < 10:
            return False

        json_result = get_available_room(RESPONSE.content.hex())
        parsed_data = json.loads(json_result)

        BASE64_TOKEN = parsed_data['8']['data']

        second_dot_index = BASE64_TOKEN.find(".", BASE64_TOKEN.find(".") + 1)     
        time.sleep(0.1)
        BASE64_TOKEN = BASE64_TOKEN[:second_dot_index+44]
        dat = GET_PAYLOAD_BY_DATA(BASE64_TOKEN,access_token,1,response , status_code , name , uid , password, region)
        return dat

def GET_PAYLOAD_BY_DATA(JWT_TOKEN, NEW_ACCESS_TOKEN, date,response , status_code , name, uid, password, region):
        try:
            token_payload_base64 = JWT_TOKEN.split('.')[1]
            token_payload_base64 += '=' * ((4 - len(token_payload_base64) % 4) % 4)
            decoded_payload = base64.urlsafe_b64decode(token_payload_base64).decode('utf-8')
            decoded_payload = json.loads(decoded_payload)
            NEW_EXTERNAL_ID = decoded_payload['external_id']
            SIGNATURE_MD5 = decoded_payload['signature_md5']
            now = datetime.now()
            now = str(now)[:len(str(now))-7]
            formatted_time = date
            PAYLOAD =b':\x071.111.2\xaa\x01\x02ar\xb2\x01 55ed759fcf94f85813e57b2ec8492f5c\xba\x01\x014\xea\x01@6fb7fdef8658fd03174ed551e82b71b21db8187fa0612c8eaf1b63aa687f1eae\x9a\x06\x014\xa2\x06\x014'
            PAYLOAD = PAYLOAD.replace(b"2023-12-24 04:21:34", str(now).encode()) 
            PAYLOAD = PAYLOAD.replace(b"15f5ba1de5234a2e73cc65b6f34ce4b299db1af616dd1dd8a6f31b147230e5b6", NEW_ACCESS_TOKEN.encode("UTF-8"))
            PAYLOAD = PAYLOAD.replace(b"4666ecda0003f1809655a7a8698573d0", NEW_EXTERNAL_ID.encode("UTF-8"))
            PAYLOAD = PAYLOAD.replace(b"7428b253defc164018c604a1ebbfebdf", SIGNATURE_MD5.encode("UTF-8"))
            PAYLOAD = PAYLOAD.hex()
            PAYLOAD = encrypt_api(PAYLOAD)
            PAYLOAD = bytes.fromhex(PAYLOAD)
            data = GET_LOGIN_DATA(JWT_TOKEN, PAYLOAD, region)
            return {"data":data ,"response" : response , "status_code" : status_code ,"name" : name, "uid" : uid, "password" : password}
        except Exception as e:
            print(f"{red}{bold}Error in GET_PAYLOAD_BY_DATA: {e}")

def parse_results(parsed_results):
    result_dict = {}
    for result in parsed_results:
        field_data = {}
        field_data['wire_type'] = result.wire_type
        if result.wire_type == "varint":
            field_data['data'] = result.data
        if result.wire_type == "string":
            field_data['data'] = result.data
        if result.wire_type == "bytes":
            field_data['data'] = result.data
        elif result.wire_type == 'length_delimited':
            field_data["data"] = parse_results(result.data.results)
        result_dict[result.field] = field_data
    return result_dict

def get_available_room(input_text):
    try:
        parsed_results = Parser().parse(input_text)
        parsed_results_objects = parsed_results
        parsed_results_dict = parse_results(parsed_results_objects)
        json_data = json.dumps(parsed_results_dict)
        return json_data
    except Exception as e:
        print(f"{red}{bold}error {e}")
        return None

def GET_LOGIN_DATA(JWT_TOKEN, PAYLOAD, region):
    if region.lower() == "me":
        url = 'https://clientbp.ggblueshark.com/GetLoginData'
    else:
        link = get_region_url(region)
        url = f"{link}GetLoginData"

    headers = {
        'Expect': '100-continue',
        'Authorization': f'Bearer {JWT_TOKEN}',
        'X-Unity-Version': '2018.4.11f1',
        'X-GA': 'v1 1',
        'ReleaseVersion': 'OB50',
        'Content-Type': 'application/x-www-form-urlencoded',
        'User-Agent': 'Dalvik/2.1.0 (Linux; U; Android 10; G011A Build/PI)',
        'Host': 'clientbp.common.ggblueshark.com',
        'Connection': 'close',
        'Accept-Encoding': 'gzip, deflate, br',
    }
    
    attempt = 0
    start_time = time.time()
    max_duration = 300

    while True:
        try:
            response = requests.post(url, headers=headers, data=PAYLOAD, verify=False, timeout=10)
            response.raise_for_status()
            x = response.content.hex()
            json_result = get_available_room(x)
            parsed_data = json.loads(json_result)
            return parsed_data

        except requests.RequestException as e:
            elapsed = time.time() - start_time
            if elapsed > max_duration:
                print(f"{red}{bold}⛔ Network error persists for over 5 minutes. Stopping now.")
                break
            print(f"{red}{bold}⚠️ Network error: {e}. Retrying... ({int(elapsed)}s elapsed)")
            time.sleep(3)
    
    return None

def save_account_to_file(uid, password, region):
    """Save account to region-specific text file (one account per line)"""
    filename = f"uid_{region}.txt"
    account_line = f"{uid}|{password}\n"
    
    with file_lock:
        with open(filename, 'a', encoding='utf-8') as f:
            f.write(account_line)

def generate_single_account(region):
    """Generate a single account and save it"""
    try:
        result = create_acc(region)
        if result and result.get('status_code') == 200:
            uid = result["uid"]
            password = result["password"]
            name = result["name"]
            
            save_account_to_file(uid, password, region)
            
            print(f"{lg}{bold}Success: {uid}|{password} | Region: {region}")
            return True
        else:
            print(f'{red}{bold}Failed To Create Acc: {region}')
            return False
    except Exception as e:
        print(f"{red}{bold}Error creating account: {e}")
        return False

def generate_batch(region, batch_size, total_generated=0):
    """Generate a batch of accounts"""
    successful_accounts = 0
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=15) as executor:
        futures = [executor.submit(generate_single_account, region) for _ in range(batch_size)]
        
        for future in concurrent.futures.as_completed(futures):
            if future.result():
                successful_accounts += 1
    
    return successful_accounts

# ============ TELEGRAM BOT FUNCTIONS ============

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start generating accounts"""
    user_id = update.effective_user.id
    
    with job_lock:
        if user_id in active_jobs and active_jobs[user_id]['running']:
            await update.message.reply_text("⚠️ Account generation is already running!\nUse /stop to stop it first.")
            return
    
    if len(context.args) != 2:
        await update.message.reply_text(
            "📝 Usage: /start <REGION> <COUNT>\n\n"
            "Example: /start IND 100\n\n"
            "Available regions: ME, IND, VN, BR, ID, TH, BD, PK, TW, EU, CIS, NA, SAC"
        )
        return
    
    region = context.args[0].upper()
    try:
        count = int(context.args[1])
    except ValueError:
        await update.message.reply_text("❌ Count must be a number!")
        return
    
    if count <= 0:
        await update.message.reply_text("❌ Count must be greater than 0!")
        return
    
    with job_lock:
        active_jobs[user_id] = {
            'running': True,
            'region': region,
            'count': count,
            'generated': 0
        }
    
    await update.message.reply_text(
        f"🚀 Starting account generation!\n\n"
        f"Region: {region}\n"
        f"Target: {count} accounts\n"
        f"Batch size: 51\n\n"
        f"Use /stop to stop generation."
    )
    
    asyncio.create_task(generate_accounts_async(update, user_id, region, count))

async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Stop generating accounts"""
    user_id = update.effective_user.id
    
    with job_lock:
        if user_id not in active_jobs or not active_jobs[user_id]['running']:
            await update.message.reply_text("ℹ️ No account generation is currently running.")
            return
        
        active_jobs[user_id]['running'] = False
        generated = active_jobs[user_id]['generated']
    
    await update.message.reply_text(f"🛑 Stopping account generation...\nGenerated so far: {generated} accounts")

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Check generation status"""
    user_id = update.effective_user.id
    
    with job_lock:
        if user_id not in active_jobs or not active_jobs[user_id]['running']:
            await update.message.reply_text("ℹ️ No account generation is currently running.")
            return
        
        job = active_jobs[user_id]
    
    await update.message.reply_text(
        f"📊 Generation Status\n\n"
        f"Region: {job['region']}\n"
        f"Progress: {job['generated']}/{job['count']}\n"
        f"Remaining: {job['count'] - job['generated']}"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show help message"""
    help_text = (
        "🤖 Free Fire Account Generator Bot\n\n"
        "Commands:\n"
        "/start <REGION> <COUNT> - Start generating accounts\n"
        "  Example: /start IND 100\n\n"
        "/stop - Stop current generation\n"
        "/status - Check generation progress\n"
        "/help - Show this message\n\n"
        "Available Regions:\n"
        "ME, IND, VN, BR, ID, TH, BD, PK, TW, EU, CIS, NA, SAC\n\n"
        "The bot will send you a .txt file with all accounts when complete!"
    )
    await update.message.reply_text(help_text)

async def generate_accounts_async(update: Update, user_id: int, region: str, count: int):
    """Background task to generate accounts"""
    BATCH_SIZE = 51
    total_generated = 0
    batch_number = 1
    
    while total_generated < count:
        with job_lock:
            if not active_jobs[user_id]['running']:
                break
        
        remaining = count - total_generated
        current_batch = min(BATCH_SIZE, remaining)
        
        await update.message.reply_text(
            f"🔄 Batch {batch_number}\n"
            f"Generating {current_batch} accounts...\n"
            f"Progress: {total_generated}/{count}"
        )
        
        successful = await asyncio.to_thread(generate_batch, region, current_batch)
        total_generated += successful
        
        with job_lock:
            active_jobs[user_id]['generated'] = total_generated
        
        await update.message.reply_text(
            f"✅ Batch {batch_number} complete!\n"
            f"Generated: {successful}/{current_batch}\n"
            f"Total: {total_generated}/{count}"
        )
        
        batch_number += 1
        
        if total_generated < count:
            await asyncio.sleep(3)
    
    with job_lock:
        active_jobs[user_id]['running'] = False
    
    filename = f"uid_{region}.txt"
    if os.path.exists(filename):
        await update.message.reply_text(
            f"🎉 Generation Complete!\n\n"
            f"Total accounts: {total_generated}/{count}\n"
            f"Region: {region}\n\n"
            f"Sending file..."
        )
        
        with open(filename, 'rb') as f:
            await update.message.reply_document(
                document=f,
                filename=filename,
                caption=f"📁 {total_generated} accounts for region {region}\nFormat: UID|PASSWORD"
            )
    else:
        await update.message.reply_text(
            f"✅ Generation complete!\n"
            f"Total: {total_generated}/{count}\n\n"
            f"⚠️ File not found. Accounts may have been saved to a different location."
        )

def run_telegram_bot():
    """Start the Telegram bot"""
    print(f"{lg}{bold}Starting Telegram bot...")
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("stop", stop_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("help", help_command))
    
    print(f"{green}{bold}✅ Bot is running! Send /help for instructions.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

def run_manual_mode():
    """Run the manual CLI mode"""
    print(f"""\n\n\n{Fore.GREEN+bold}
  ██░ ██  ▄▄▄       ▄████▄   ██ ▄█▀ ███▄    █ ▒██   ██▒
 ▓██░ ██▒▒████▄    ▒██▀ ▀█   ██▄█▒  ██ ▀█   █ ▒▒ █ █ ▒░
 ▒██▀▀██░▒██  ▀█▄  ▒▓█    ▄ ▓███▄░ ▓██  ▀█ ██▒░░  █   ░
 ░▓█ ░██ ░██▄▄▄▄██ ▒▓▓▄ ▄██▒▓██ █▄ ▓██▒  ▐▌██▒ ░ █ █ ▒ 
 ░▓█▒░██▓ ▓█   ▓██▒▒ ▓███▀ ░▒██▒ █▄▒██░   ▓██░▒██▒ ▒██▒
  ▒ ░░▒░▒ ▒▒   ▓▒█░░ ░▒ ▒  ░▒ ▒▒ ▓▒░ ▒░   ▒ ▒ ▒▒ ░ ░▓ ░
  ▒ ░▒░ ░  ▒   ▒▒ ░  ░  ▒   ░ ░▒ ▒░░ ░░   ░ ▒░░▒ ░ ░▒ ░
  ░  ░░ ░  ░   ▒   ░        ░ ░░ ░    ░   ░ ░ ░░   ░░  
  ░  ░  ░      ░  ░░ ░      ░  ░            ░  ░   ░   
                     ░                                  

            {Fore.GREEN+bold}⚡ W E L C O M E  T O  T H E  N E T ⚡{Fore.RESET}
                 {Fore.LIGHTGREEN_EX}>>> SYSTEM BY {Fore.RED}@J4TNX{Fore.RESET}
""")

    region = input(f"{bold}{red}[{lg}+{red}]{red} Choose Region (ME , IND , VN , BR ...) : {Fore.RESET}").upper()
    count = int(input(f"{bold}{red}[{lg}+{red}]{red} How many accounts to generate: {Fore.RESET}"))
    
    BATCH_SIZE = 51
    total_generated = 0
    batch_number = 1
    
    print(f"\n{lg}{bold}Starting account generation process...")
    print(f"{lg}{bold}Target: {count} accounts | Batch size: {BATCH_SIZE}")
    print(f"{lg}{bold}Saving to: uid_{region}.txt\n")
    
    while total_generated < count:
        remaining = count - total_generated
        current_batch = min(BATCH_SIZE, remaining)
        
        print(f"\n{green}{bold}{'='*60}")
        print(f"{lg}{bold}[BATCH {batch_number}] Generating {current_batch} accounts for region {region}...")
        print(f"{lg}{bold}Progress: {total_generated}/{count} accounts completed")
        print(f"{green}{bold}{'='*60}\n")
        
        successful = generate_batch(region, current_batch, total_generated)
        total_generated += successful
        
        print(f"\n{lg}{bold}✓ Batch {batch_number} complete! Generated: {successful}/{current_batch}")
        print(f"{lg}{bold}✓ Total progress: {total_generated}/{count} accounts")
        print(f"{lg}{bold}✓ All accounts saved to: uid_{region}.txt")
        
        batch_number += 1
        
        if total_generated < count:
            print(f"\n{purpel}{bold}⏳ Waiting 3 seconds before next batch...")
            time.sleep(3)
            print(f"{lg}{bold}🔄 Continuing to next batch...\n")
        else:
            break
    
    print(f"\n{green}{bold}{'='*60}")
    print(f"{lg}{bold}🎉 ALL DONE! Successfully generated {total_generated}/{count} accounts!")
    print(f"{lg}{bold}📁 All accounts saved to: uid_{region}.txt")
    print(f"{lg}{bold}📝 Format: UID|PASSWORD (one per line)")
    print(f"{green}{bold}{'='*60}\n")

if __name__ == "__main__":
    print(f"\n{green}{bold}Choose mode:")
    print(f"{lg}1. Telegram Bot Mode")
    print(f"{lg}2. Manual CLI Mode{Fore.RESET}")
    
    choice = input(f"\n{bold}{red}Enter your choice (1 or 2): {Fore.RESET}")
    
    if choice == "1":
        run_telegram_bot()
    else:
        run_manual_mode()
