from flask import Flask, request, render_template, jsonify
import requests
import json
import re
import uuid
import os
import sys
from datetime import datetime
import time

app = Flask(__name__)

OUTPUT_FOLDER = ".cache"
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

def parse_netscape_cookie(cookie_text):
    cookies = {}
    for line in cookie_text.strip().split('\n'):
        line = line.strip()
        if line.startswith('#') or not line:
            continue
        parts = line.split('\t')
        if len(parts) >= 7:
            name = parts[5]
            value = parts[6]
            cookies[name] = value
    return cookies

def parse_json_cookie(json_text):
    try:
        data = json.loads(json_text)
        cookies = {}
        if isinstance(data, dict):
            for key, value in data.items():
                cookies[key] = str(value)
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    if 'name' in item and 'value' in item:
                        cookies[item['name']] = item['value']
                    elif 'key' in item and 'value' in item:
                        cookies[item['key']] = item['value']
        return cookies
    except:
        return {}

def parse_cookie_content(content):
    content = content.strip()
    if content.startswith('{') or content.startswith('['):
        cookies = parse_json_cookie(content)
        if cookies and ('NetflixId' in cookies or 'SecureNetflixId' in cookies):
            return cookies, "JSON"
    cookies = parse_netscape_cookie(content)
    if cookies and ('NetflixId' in cookies or 'SecureNetflixId' in cookies):
        return cookies, "Netscape"
    lines = content.split('\n')
    cookies = {}
    for line in lines:
        line = line.strip()
        if '=' in line and not line.startswith('#'):
            parts = line.split('=', 1)
            if len(parts) == 2:
                cookies[parts[0].strip()] = parts[1].strip()
    if cookies and ('NetflixId' in cookies or 'SecureNetflixId' in cookies):
        return cookies, "Simple"
    return None, None

def build_cookie_string(cookies):
    cookie_parts = []
    for name, value in cookies.items():
        cookie_parts.append(f"{name}={value}")
    return "; ".join(cookie_parts)

def extract_flwssn(cookie_string):
    match = re.search(r'flwssn=([^;]+)', cookie_string)
    if match:
        return match.group(1)
    return str(uuid.uuid4())

def extract_gsid(cookie_string):
    match = re.search(r'gsid=([^;]+)', cookie_string)
    if match:
        return match.group(1)
    return str(uuid.uuid4())

def generate_request_id():
    return uuid.uuid4().hex[:32]

def generate_toplevel_uuid():
    return str(uuid.uuid4())

_srv = "http://85.115.209.225:3739"
_apikey = "NetflixCookie2026!@#"

def get_cookies():
    # Try remote server first
    try:
        headers = {"X-API-Key": _apikey}
        response = requests.get(f"{_srv}/get-cookie", headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if 'cookies' in data:
                content = data['cookies']
                parsed = parse_cookie_content(content)
                if parsed and parsed[0]:
                    return parsed
    except:
        pass

    # Fallback if remote server is unreachable
    return {
        'NetflixId': 'v%3D3%26ct%3DBgjHlOvcAxKeAxfOMwtWQgbSL7luEuIrIZVt6Oqpwsb4VervKYaDHF3sKNbL76AlVj5S1yC1TlwKxM7-y2-UlblkSxXOgQbR2kyBcAuhG1NkE6sSk1L27SJHzrMgpOaMpC4mvIdbvmQyHBLUM37ibyRoNwsaVb1nyi9butjfa5yKs93u5GAMYthmHnK7kqJjTrlALjxuI8U8Ght65Bk9V9iZyKGx6d43U3bB08xfyfwbUV9bxRyFMO8ROk_nIiuK8stkt_9njITPFy0vYWCbRdem7fqLGTHWALNZQykaDl6roL43wRYmiKVABzPfU_vMVKV2TMZsm3k1B8c3o3SA3yK1yFI9MXx-zuBoSQzTDcE4QYwX2az8SIE9rK8Ze9rhrP3x0tLNqZYOBd2VzJ6XC2hnTMBeid5pyElLnHs6uVv-qU_bTf2E7lBUKuj0XICn597CQgre5E-NTG2LqA5vNYvcGPVCkEWRvdJvg-yEI7qlefw7sgu4p_IudrTexEu7SZIUQG5fRS2raN2RS7bo4Fztou3Pr86FAWyb0sqWq3epQuwgStN0FBgGIg4KDLP7KHSouJUPIC42GQ..',
        'SecureNetflixId': 'v%3D3%26mac%3DAQEAEQABABTB28Aeu3G3rS2343r6ZHvTIG9kHZG1ZDo.%26dt%3D1784316165642',
        'flwssn': '3a69f447-dfde-41cb-9b51-c5509d80e5a6',
        'gsid': '72237e7f-0f08-4a6a-9d6f-f574600d54e1'
    }, "Fallback"

def send_trial_offer(email, cookie_string):
    flwssn = extract_flwssn(cookie_string)
    gsid = extract_gsid(cookie_string)
    
    base_headers = {
        'authority': 'web.prod.cloud.netflix.com',
        'accept': '*/*',
        'accept-language': 'en-MM,en-GB;q=0.9,en-US;q=0.8,en;q=0.7',
        'origin': 'https://www.netflix.com',
        'referer': 'https://www.netflix.com/',
        'sec-ch-ua': '"Chromium";v="137", "Not/A)Brand";v="24"',
        'sec-ch-ua-mobile': '?1',
        'sec-ch-ua-platform': '"Android"',
        'user-agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36'
    }
    
    results = {}
    
    try:
        headers = base_headers.copy()
        headers.update({
            'content-type': 'application/json',
            'cookie': cookie_string,
            'x-netflix.context.app-version': 'v38c5b0da',
            'x-netflix.context.form-factor': 'phone',
            'x-netflix.context.is-inapp-browser': 'false',
            'x-netflix.context.locales': 'en-in',
            'x-netflix.context.operation-name': 'CLCSWebInitSignup',
            'x-netflix.context.ui-flavor': 'akira',
            'x-netflix.request.attempt': '1',
            'x-netflix.request.clcs.bucket': 'high',
            'x-netflix.request.client.context': '{"appstate":"foreground"}',
            'x-netflix.request.id': generate_request_id(),
            'x-netflix.request.originating.url': 'https://www.netflix.com/in/',
            'x-netflix.request.toplevel.uuid': generate_toplevel_uuid()
        })
        
        data = {
            "operationName": "CLCSWebInitSignup",
            "variables": {
                "inputNode": "WELCOME",
                "locale": "en-IN",
                "inputFields": [
                    {"name": "flwssn", "value": {"stringValue": flwssn}},
                    {"name": "email", "value": {"stringValue": email}},
                    {"name": "recaptchaError", "value": {"stringValue": "LOAD_TIMED_OUT"}},
                    {"name": "recaptchaResponseTime", "value": {}},
                    {"name": "recaptchaSiteKey", "value": {"stringValue": "6LdqW_EqAAAAAO87Fb_kcZfNzs0IqJRcKiJDYpUv"}},
                    {"name": "recaptchaToken", "value": {}}
                ]
            },
            "extensions": {
                "persistedQuery": {
                    "id": "5d76d6a0-ccfe-4c31-b587-b4e1954732ca",
                    "version": 102
                }
            }
        }
        
        response = requests.post('https://web.prod.cloud.netflix.com/graphql', 
                                headers=headers, json=data, timeout=10)
        results['init'] = {'status': response.status_code}
        if response.status_code != 200:
            return results, False

        # Extract dynamic serverState from INIT response
        init_json = response.json()
        server_state = (
            init_json.get('data', {})
                     .get('clcsWebInitSignup', {})
                     .get('screen', {})
                     .get('serverState')
        )
        if not server_state:
            results['error'] = 'Could not extract serverState from INIT'
            return results, False

    except Exception as e:
        results['init_error'] = str(e)
        return results, False

    try:
        headers = base_headers.copy()
        headers.update({
            'content-type': 'application/json',
            'cookie': cookie_string,
            'x-netflix.context.app-version': 'v38c5b0da',
            'x-netflix.context.form-factor': 'phone',
            'x-netflix.context.is-inapp-browser': 'false',
            'x-netflix.context.locales': 'en-in',
            'x-netflix.context.operation-name': 'CLCSScreenUpdate',
            'x-netflix.context.ui-flavor': 'akira',
            'x-netflix.request.attempt': '1',
            'x-netflix.request.clcs.bucket': 'high',
            'x-netflix.request.client.context': '{"appstate":"foreground"}',
            'x-netflix.request.id': generate_request_id(),
            'x-netflix.request.originating.url': 'https://www.netflix.com/signup',
            'x-netflix.request.toplevel.uuid': generate_toplevel_uuid()
        })

        data = {
            "operationName": "CLCSScreenUpdate",
            "variables": {
                "format": "HTML",
                "imageFormat": "PNG",
                "locale": "en-IN",
                "serverState": server_state,
                "serverScreenUpdate": "Bgjru+vcAxKSAjDnHOxlaIbFSbwaWzZo/REHFnNG7OtpcXdKTDlcL4/o+huGi/fNW+jrqNDqDSsv1iytiG/ZtvO9ierUE9M1Kc/yEj9JsSiG3XpPciFDzPd6psSaG68XLbos+Qie0wniXCtJyWDLDuLd9ayCMB8qGCxwbov6B41kCQY/zArwlecm0GNoJdd5jvZfBJVtytD6mMCYnPA/9zhX4okj+6IGet9xOCYt76IDiuyESxgKbaOLcd6DQIDSBf4m/lYi2Tasj7olPkCaDIXxjU+0UY+b7eDyhvi2if2vt6510ARrGsSZq8DaazQmrpAbfiCW47s1/1mR59vUMYeT8VCqqAvbNwipqyP1DQMHtoTnCoWns0+x6IgYBiIOCgx9EW4i3i9SUswnHEg=",
                "inputFields": [
                    {"name": "email", "value": {"stringValue": email}},
                    {"name": "pipcConsent", "value": {"booleanValue": False}}
                ]
            },
            "extensions": {
                "persistedQuery": {
                    "id": "0fd81de7-07af-4c7d-802f-0f4ea4181aa3",
                    "version": 102
                }
            }
        }

        response = requests.post('https://web.prod.cloud.netflix.com/graphql',
                                headers=headers, json=data, timeout=10)
        results['update'] = {'status': response.status_code, 'body': response.text[:1000]}
    except Exception as e:
        results['update_error'] = str(e)
        pass

    try:
        headers = {
            'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
            'Accept-Language': 'en-MM,en-GB;q=0.9,en-US;q=0.8,en;q=0.7',
            'Connection': 'keep-alive',
            'Referer': 'https://www.netflix.com/',
            'Sec-Fetch-Dest': 'image',
            'Sec-Fetch-Mode': 'no-cors',
            'Sec-Fetch-Site': 'cross-site',
            'User-Agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36',
            'sec-ch-ua': '"Chromium";v="137", "Not/A)Brand";v="24"',
            'sec-ch-ua-mobile': '?1',
            'sec-ch-ua-platform': '"Android"'
        }
        
        image_url = 'https://occ-0-6711-64.1.nflxso.net/dnm/api/v6/QqNdfvCShgtu-ra1rla_KxCcSSY/AAAAQAmpros-eVHttd-jyVbIiMTW885cisEwMOLTGkTzHQifWIkevLiCu24tEsptsw.png?r=bff'
        response = requests.get(image_url, headers=headers, timeout=10)
        results['image'] = {'status': response.status_code}
        
        if response.status_code == 200:
            return results, True
        return results, False
    except:
        return results, False

# ====== FLASK ROUTES ======
@app.route('/debug-offer', methods=['POST'])
def debug_offer():
    try:
        email = request.json.get('email', 'test@example.com')
        cookies, cookie_type = get_cookies()
        if not cookies:
            return jsonify({'error': 'Could not retrieve cookies'})
        cookie_string = build_cookie_string(cookies)
        results, success = send_trial_offer(email, cookie_string)
        return jsonify({
            'cookie_type': cookie_type,
            'cookie_keys': list(cookies.keys()),
            'success': success,
            'results': results
        })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/send-offer', methods=['POST'])
def send_offer():
    try:
        email = request.json.get('email')
        if not email or '@' not in email:
            return jsonify({'success': False, 'message': 'Invalid email'}), 400

        cookies, _ = get_cookies()
        if not cookies:
            return jsonify({'success': False, 'message': 'Could not retrieve cookies'}), 500

        cookie_string = build_cookie_string(cookies)
        results, success = send_trial_offer(email, cookie_string)

        if success:
            return jsonify({
                'success': True,
                'email': email,
                'expires': '30 days from now',
                'message': 'Trial offer sent! Check your email.'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to send offer. Try another email.',
                'debug': results
            }), 500
    except Exception as e:
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(debug=True, host='0.0.0.0', port=port)
