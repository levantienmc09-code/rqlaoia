import requests
import random
import string
import re
import time
import json
import os
import uuid
import brotli
from datetime import datetime
import threading
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import urllib3
import base64
import io
import struct
from Crypto.Cipher import AES, PKCS1_v1_5
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from colorama import Fore, Style, init
import shutil

init(autoreset=True)

# ==================== CẤU HÌNH ====================
PASSWORD = "@Abcxyz123"
PROXY_FILE = "proxy.txt"
MAX_RETRIES = 3
TIMEOUT = 60
DEBUG = True

WHITE = Fore.LIGHTWHITE_EX + Style.BRIGHT
GREEN = Fore.LIGHTGREEN_EX + Style.BRIGHT
RED = Fore.LIGHTRED_EX + Style.BRIGHT
YELLOW = Fore.LIGHTYELLOW_EX + Style.BRIGHT
CYAN = Fore.LIGHTCYAN_EX + Style.BRIGHT
MAGENTA = Fore.LIGHTMAGENTA_EX + Style.BRIGHT
RESET = Style.RESET_ALL

try:
    terminal_width = shutil.get_terminal_size().columns
    if terminal_width < 40:
        terminal_width = 40
    if terminal_width > 100:
        terminal_width = 100
except:
    terminal_width = 60

BOX_WIDTH = terminal_width - 4

ANDROID_VERSIONS = ["10", "11", "12", "13", "14", "15"]
ANDROID_DEVICES = [
    "Pixel 6", "Pixel 6 Pro", "Pixel 7", "Pixel 7 Pro", "Pixel 8", "Pixel 8 Pro",
    "SM-S921B", "SM-S926B", "SM-S928B", "SM-G991B", "SM-G996B", "SM-G998B",
    "Redmi Note 11", "Redmi Note 11 Pro", "Redmi Note 12", "Redmi Note 12 Pro",
    "POCO X3 Pro", "POCO X4 Pro", "POCO X5 Pro", "POCO F3", "POCO F4", "POCO F5",
    "OnePlus 9", "OnePlus 9 Pro", "OnePlus 10", "OnePlus 11", "OnePlus 12",
    "Mi 11", "Mi 11 Lite", "Mi 12", "Mi 12 Pro", "Mi 13", "Mi 13 Pro"
]

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

results_queue = []
results_lock = threading.Lock()


def print_live_box(uid, email, password):
    w = BOX_WIDTH
    print(f"{GREEN}┌{'─' * w}┐")
    print(f"{GREEN}│{WHITE}{' LIVE ✓ '.center(w)}{GREEN}│")
    print(f"{GREEN}├{'─' * w}┤")
    print(f"{GREEN}│ {WHITE}UID{GREEN}   {WHITE}{uid}{' ' * (w - 7 - len(str(uid)))}{GREEN}│")
    print(f"{GREEN}│ {WHITE}EMAIL{GREEN}  {WHITE}{email}{' ' * (w - 8 - len(email))}{GREEN}│")
    print(f"{GREEN}│ {WHITE}PASS{GREEN}   {WHITE}{password}{' ' * (w - 8 - len(password))}{GREEN}│")
    print(f"{GREEN}└{'─' * w}┘{RESET}")

def print_die_box(uid, email, password):
    w = BOX_WIDTH
    print(f"{RED}┌{'─' * w}┐")
    print(f"{RED}│{WHITE}{' DIE ✗ '.center(w)}{RED}│")
    print(f"{RED}├{'─' * w}┤")
    print(f"{RED}│ {WHITE}UID{RED}   {WHITE}{uid}{' ' * (w - 7 - len(str(uid)))}{RED}│")
    print(f"{RED}│ {WHITE}EMAIL{RED}  {WHITE}{email}{' ' * (w - 8 - len(email))}{RED}│")
    print(f"{RED}│ {WHITE}PASS{RED}   {WHITE}{password}{' ' * (w - 8 - len(password))}{RED}│")
    print(f"{RED}└{'─' * w}┘{RESET}")

class TempEmailGenerator:
    def __init__(self, proxy=None):
        self.session = requests.Session()
        if proxy:
            self.session.proxies = proxy  # <--- THÊM DÒNG NÀY
        retry_strategy = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
        })
        self.session_id = None
        self.email = None
        self.domain = None
        
    def generate_session_id(self):
        timestamp = int(time.time() * 1000)
        random_num = random.randint(100000, 999999)
        return f"{timestamp}{random_num}"
    
    def create_email(self):
        max_attempts = 30
        
        for attempt in range(max_attempts):
            try:
                self.session_id = self.generate_session_id()
                
                api_url = f"https://10minutemail.net/address.api.php?sessionid={self.session_id}"
                response = self.session.get(api_url, timeout=10)
                data = response.json()
                
                if "mail_get_mail" in data:
                    self.email = data["mail_get_mail"]
                    self.domain = data["mail_get_host"]
                    
                    if DEBUG:
                        print(f"{CYAN}[TEMPMAIL] Đã tạo email: {self.email}{RESET}")
                    
                    return self.email
                    
            except Exception as e:
                if DEBUG:
                    print(f"{RED}[TEMPMAIL] Lỗi tạo email lần {attempt+1}: {e}{RESET}")
                time.sleep(1)
        
        return None
    
    def get_verification_code(self, max_attempts=40, delay=3):
        if not self.session_id:
            if DEBUG:
                print(f"{RED}[TEMPMAIL] Chưa có session!{RESET}")
            return None
        
        if DEBUG:
            print(f"{CYAN}[TEMPMAIL] Đang chờ mail tại: {self.email}{RESET}")
        
        for attempt in range(max_attempts):
            try:
                api_url = f"https://10minutemail.net/address.api.php?sessionid={self.session_id}"
                response = self.session.get(api_url, timeout=10)
                data = response.json()
                
                mail_list = data.get("mail_list", [])
                
                if mail_list and len(mail_list) > 0:
                    latest_mail = mail_list[0]
                    subject = latest_mail.get("subject", "")
                    
                    patterns = [
                        r'\b(\d{5,6})\b',
                        r'mã xác thực[:\s]*(\d{5,6})',
                        r'verification code[:\s]*(\d{5,6})',
                        r'code[:\s]*(\d{5,6})',
                        r'OTP[:\s]*(\d{5,6})'
                    ]
                    
                    for pattern in patterns:
                        match = re.search(pattern, subject, re.IGNORECASE)
                        if match:
                            code = match.group(1)
                            if DEBUG:
                                print(f"{GREEN}[TEMPMAIL] Tìm thấy mã: {code}{RESET}")
                            return code
                
                if DEBUG and attempt % 10 == 0 and attempt > 0:
                    print(f"{YELLOW}[TEMPMAIL] Lần {attempt+1}: Chưa thấy mã...{RESET}")
                    
                time.sleep(delay)
                
            except Exception as e:
                if DEBUG:
                    print(f"{RED}[TEMPMAIL] Lỗi: {e}{RESET}")
                time.sleep(delay)
        
        if DEBUG:
            print(f"{RED}[TEMPMAIL] Hết thời gian chờ, không nhận được mã!{RESET}")
        return None


def build_full_cookie(cookie_str):
    if not cookie_str:
        return ""
    cookies = {}
    for item in cookie_str.split(';'):
        item = item.strip()
        if '=' in item:
            key, value = item.split('=', 1)
            cookies[key] = value
    selected = []
    for key in ['c_user', 'xs', 'datr']:
        if key in cookies and cookies[key]:
            selected.append(f"{key}={cookies[key]}")
    return "; ".join(selected)

class FacebookPasswordEncryptor:
    @staticmethod
    def get_public_key():
        try:
            url = 'https://b-graph.facebook.com/pwd_key_fetch'
            params = {
                'version': '2',
                'flow': 'CONTROLLER_INITIALIZATION',
                'method': 'GET',
                'fb_api_req_friendly_name': 'pwdKeyFetch',
                'fb_api_caller_class': 'com.facebook.auth.login.AuthOperations',
                'access_token': '438142079694454|fc0a7caa49b192f64f6f5a6d9643bb28'
            }
            response = requests.post(url, params=params).json()
            return response.get('public_key'), str(response.get('key_id', '25'))
        except Exception as e:
            raise Exception(f"Không thể lấy public key: {e}")

    @staticmethod
    def encrypt(password, public_key=None, key_id="25"):
        if public_key is None:
            public_key, key_id = FacebookPasswordEncryptor.get_public_key()
        try:
            rand_key = get_random_bytes(32)
            iv = get_random_bytes(12)
            pubkey = RSA.import_key(public_key)
            cipher_rsa = PKCS1_v1_5.new(pubkey)
            encrypted_rand_key = cipher_rsa.encrypt(rand_key)
            cipher_aes = AES.new(rand_key, AES.MODE_GCM, nonce=iv)
            current_time = int(time.time())
            cipher_aes.update(str(current_time).encode("utf-8"))
            encrypted_passwd, auth_tag = cipher_aes.encrypt_and_digest(password.encode("utf-8"))
            buf = io.BytesIO()
            buf.write(bytes([1, int(key_id)]))
            buf.write(iv)
            buf.write(struct.pack("<h", len(encrypted_rand_key)))
            buf.write(encrypted_rand_key)
            buf.write(auth_tag)
            buf.write(encrypted_passwd)
            encoded = base64.b64encode(buf.getvalue()).decode("utf-8")
            return f"#PWD_FB4A:2:{current_time}:{encoded}"
        except Exception as e:
            raise Exception(f"Lỗi khi mã hóa mật khẩu: {e}")

class FacebookLogin:
    API_URL = "https://b-graph.facebook.com/auth/login"
    ACCESS_TOKEN = "350685531728|62f8ce9f74b12f84c123cc23437a4a32"
    API_KEY = "882a8490361da98702bf97a021ddc14d"
    SIG = "214049b9f17c38bd767de53752b53946"
    
    BASE_HEADERS = {
        "content-type": "application/x-www-form-urlencoded",
        "x-fb-net-hni": "45201",
        "zero-rated": "0",
        "x-fb-sim-hni": "45201",
        "x-fb-connection-quality": "EXCELLENT",
        "x-fb-friendly-name": "authenticate",
        "x-fb-connection-bandwidth": "78032897",
        "x-tigon-is-retry": "False",
        "authorization": "OAuth null",
        "x-fb-connection-type": "WIFI",
        "x-fb-device-group": "3342",
        "priority": "u=3,i",
        "x-fb-http-engine": "Liger",
        "x-fb-client-ip": "True",
        "x-fb-server-cluster": "True"
    }
    
    def __init__(self, uid_phone_mail, password, datr_value=None):
        self.uid_phone_mail = uid_phone_mail
        self.datr_value = datr_value
        if password.startswith("#PWD_FB4A"):
            self.password = password
        else:
            self.password = FacebookPasswordEncryptor.encrypt(password)
        self.session = requests.Session()
        self.device_id = str(uuid.uuid4())
        self.adid = str(uuid.uuid4())
        self.secure_family_device_id = str(uuid.uuid4())
        self.machine_id = datr_value if datr_value else self._generate_machine_id()
        self.jazoest = ''.join(random.choices(string.digits, k=5))
        self.sim_serial = ''.join(random.choices(string.digits, k=20))
    
    @staticmethod
    def _generate_machine_id():
        return ''.join(random.choices(string.ascii_letters + string.digits, k=24))
    
    def login(self):
        try:
            headers = self.BASE_HEADERS.copy()
            headers["user-agent"] = "Dalvik/2.1.0 (Linux; U; Android 14; Pixel 7 Build/UP1A.231005.007) [FBAN/FB4A;FBAV/465.0.0.41.109;FBPN/com.facebook.katana;FBLC/vi_VN;FBBV/480086274;FBCR/MobiFone;FBMF/Google;FBBD/Pixel 7;FBDV/Pixel 7;FBSV/14;FBCA/arm64-v8a;FBDM/{density=2.5,width=1080,height=2400};FB_FW/1;FBRV/0;]"
            
            data = {
                "format": "json",
                "email": self.uid_phone_mail,
                "password": self.password,
                "credentials_type": "password",
                "generate_session_cookies": "1",
                "locale": "vi_VN",
                "client_country_code": "VN",
                "api_key": self.API_KEY,
                "access_token": self.ACCESS_TOKEN,
                "adid": self.adid,
                "device_id": self.device_id,
                "generate_analytics_claim": "1",
                "community_id": "",
                "linked_guest_account_userid": "",
                "cpl": "true",
                "try_num": "1",
                "family_device_id": self.device_id,
                "secure_family_device_id": self.secure_family_device_id,
                "sim_serials": f'["{self.sim_serial}"]',
                "openid_flow": "android_login",
                "openid_provider": "google",
                "openid_tokens": "[]",
                "account_switcher_uids": f'["{self.uid_phone_mail}"]',
                "source": "login",
                "machine_id": self.machine_id,
                "jazoest": self.jazoest,
                "meta_inf_fbmeta": "V2_UNTAGGED",
                "advertiser_id": self.adid,
                "encrypted_msisdn": "",
                "currently_logged_in_userid": "0",
                "fb_api_req_friendly_name": "authenticate",
                "fb_api_caller_class": "Fb4aAuthHandler",
                "sig": self.SIG
            }
            
            if self.datr_value:
                self.session.cookies.set('datr', self.datr_value, domain='.facebook.com')
            
            response = self.session.post(self.API_URL, headers=headers, data=data, timeout=TIMEOUT)
            response_json = response.json()
            
            if 'access_token' in response_json:
                return {'success': True, 'access_token': response_json['access_token']}
            return {'success': False, 'error': response_json.get('error', {}).get('message', 'Unknown error')}
        except Exception as e:
            return {'success': False, 'error': str(e)}

def generate_android_ua():
    chrome_major = random.randint(114, 130)
    chrome_build1 = random.randint(5000, 6999)
    chrome_build2 = random.randint(100, 999)
    chrome_full = f"{chrome_major}.0.{chrome_build1}.{chrome_build2}"
    android_ver = random.choice(ANDROID_VERSIONS)
    device = random.choice(ANDROID_DEVICES)
    webkit_build = random.choice(["537.36", "537.35"])
    return (f"Mozilla/5.0 (Linux; Android {android_ver}; {device}) "
            f"AppleWebKit/{webkit_build} (KHTML, like Gecko) "
            f"Chrome/{chrome_full} Mobile Safari/{webkit_build}")

def generate_windows_ua():
    windows_versions = [
        "Windows NT 10.0; Win64; x64",
        "Windows NT 10.0; WOW64",
        "Windows NT 11.0; Win64; x64",
    ]
    chrome_major = random.randint(110, 130)
    chrome_build1 = random.randint(5000, 6999)
    chrome_build2 = random.randint(100, 999)
    chrome_full = f"{chrome_major}.0.{chrome_build1}.{chrome_build2}"
    windows_ver = random.choice(windows_versions)
    webkit_build = random.choice(["537.36", "537.35"])
    return (f"Mozilla/5.0 ({windows_ver}) "
            f"AppleWebKit/{webkit_build} (KHTML, like Gecko) "
            f"Chrome/{chrome_full} Safari/{webkit_build}")

proxy_list = []
proxy_lock = threading.Lock()
proxy_index = 0

def load_proxies():
    global proxy_list
    if not os.path.exists(PROXY_FILE):
        return None, 0
    try:
        with open(PROXY_FILE, "r", encoding="utf-8") as f:
            proxies = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        if proxies:
            proxy_list = proxies
            return True, len(proxies)
        else:
            return None, 0
    except:
        return None, 0

def format_proxy(proxy_str):
    if not proxy_str:
        return None
    if proxy_str.count(':') == 3:
        parts = proxy_str.split(':')
        ip, port, user, pwd = parts
        proxy_url = f"http://{user}:{pwd}@{ip}:{port}"
        return {"http": proxy_url, "https": proxy_url}
    elif proxy_str.count(':') == 1:
        proxy_url = f"http://{proxy_str}"
        return {"http": proxy_url, "https": proxy_url}
    elif proxy_str.startswith('http://') or proxy_str.startswith('https://'):
        return {"http": proxy_str, "https": proxy_str}
    return None

def get_next_proxy():
    global proxy_index, proxy_list
    if not proxy_list:
        return None
    with proxy_lock:
        if proxy_index >= len(proxy_list):
            proxy_index = 0
        proxy_str = proxy_list[proxy_index]
        proxy_index += 1
        return format_proxy(proxy_str)

def check_single_uid_live(uid):
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(
                f"https://graph2.facebook.com/v3.3/{uid}/picture?redirect=0",
                timeout=TIMEOUT,
                headers={'User-Agent': generate_windows_ua(), 'Accept': 'application/json'}
            )
            if response.status_code == 200:
                try:
                    result = response.json()
                    if 'data' in result and 'height' in result['data']:
                        return True
                except:
                    pass
            return False
        except:
            if attempt < MAX_RETRIES - 1:
                time.sleep(2)
                continue
            return False
    return False

def save_account(uid, password, cookie_string, token, temp_email, is_live):
    create_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    filename = "LIVE.txt" if is_live else "DIE.txt"
    clean_cookie = build_full_cookie(cookie_string)
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"{uid} | {password} | {clean_cookie} | {token} | {temp_email} | {create_time}\n")

def extract_datr_from_cookie(cookie_string):
    match = re.search(r'datr=([^;]+)', cookie_string)
    return match.group(1) if match else None

def load_names():
    try:
        with open("HOTEN/ho.txt", "r", encoding="utf-8") as f:
            last_names = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        last_names = ["Nguyen", "Tran", "Le", "Pham", "Hoang"]
    try:
        with open("HOTEN/ten.txt", "r", encoding="utf-8") as f:
            first_names = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        first_names = ["Van", "Thi", "Minh", "Anh", "Huong"]
    return first_names, last_names

def parse_cookies(cookie_string):
    cookies = {}
    if not cookie_string:
        return cookies
    for item in cookie_string.split('; '):
        if '=' in item:
            k, v = item.split('=', 1)
            cookies[k] = v
    return cookies

def decompress_response(response):
    if response.headers.get('Content-Encoding') == 'br':
        try:
            return brotli.decompress(response.content).decode('utf-8')
        except:
            return response.text
    return response.text

class FBStealthV11:
    def __init__(self, proxy=None, thread_id=1):
        self.session = requests.Session()
        self.thread_id = thread_id
        self.proxy = proxy
        if proxy:
            self.session.proxies = proxy
        self.current_android_ua = generate_android_ua()
        self.current_windows_ua = generate_windows_ua()
        self._update_mobile_headers()

    def _update_mobile_headers(self):
        self.session.headers.update({
            'authority': 'm.facebook.com',
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'accept-language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
            'cache-control': 'max-age=0',
            'dpr': str(random.choice(['2', '2.5', '3', '3.5'])),
            'sec-ch-ua': f'"Chromium";v="{self.current_android_ua.split("Chrome/")[1].split()[0].split(".")[0]}", "Not A;Brand";v="99"',
            'sec-ch-ua-mobile': '?1',
            'sec-ch-ua-platform': '"Android"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'none',
            'upgrade-insecure-requests': '1',
            'user-agent': self.current_android_ua,
            'viewport-width': str(random.choice(['360', '375', '390', '393', '412', '414'])),
        })

    def refresh_ua(self):
        self.current_android_ua = generate_android_ua()
        self.current_windows_ua = generate_windows_ua()
        self._update_mobile_headers()

    def log(self, msg):
        pass

    def get_token(self, text, name):
        patterns = [
            f'name="{name}" value="(.*?)"',
            f'"{name}":"(.*?)"',
            fr'name\\?="{name}"\\?\s+value\\?="\\?(.*?)\\?"'
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match: 
                return match.group(1)
        return None

    def get_registration_tokens(self):
        for attempt in range(MAX_RETRIES):
            try:
                self.session.get("https://m.facebook.com/", timeout=TIMEOUT)
                res = self.session.get("https://m.facebook.com/reg/", timeout=TIMEOUT)
                html = res.text
                lsd = re.search(r'\["LSD",\[\],\{"token":"([^"]+)"\}', html)
                lsd = lsd.group(1) if lsd else None
                jazoest = self.get_token(res.text, "jazoest")
                m_ts = self.get_token(res.text, "m_ts")
                li = self.get_token(res.text, "li")
                if lsd:
                    return lsd, jazoest, m_ts, li
                else:
                    if attempt < MAX_RETRIES - 1:
                        time.sleep(3)
            except Exception as e:
                if attempt < MAX_RETRIES - 1:
                    time.sleep(3)
        return None, None, None, None

    def get_fb_dtsg_and_lsd_from_cookie(self, cookie_string):
        headers = {
            'authority': 'www.facebook.com',
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'accept-language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
            'cache-control': 'no-cache',
            'pragma': 'no-cache',
            'sec-ch-ua': f'"Chromium";v="{self.current_windows_ua.split("Chrome/")[1].split()[0].split(".")[0]}", "Not A;Brand";v="99"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'none',
            'upgrade-insecure-requests': '1',
            'user-agent': self.current_windows_ua,
        }
        for attempt in range(MAX_RETRIES):
            try:
                self.session.cookies.clear()
                self.session.cookies.update(parse_cookies(cookie_string))
                response = self.session.get('https://www.facebook.com/', headers=headers, timeout=TIMEOUT)
                if response.status_code != 200:
                    if attempt < MAX_RETRIES - 1:
                        time.sleep(3)
                    continue
                html = decompress_response(response)
                fb_dtsg = None
                lsd = None
                jazoest = None
                dtsg_patterns = [r'"fb_dtsg":"([^"]+)"', r'name="fb_dtsg"\s+value="([^"]+)"', r'"token":"([^"]+)"']
                for pattern in dtsg_patterns:
                    match = re.search(pattern, html)
                    if match:
                        fb_dtsg = match.group(1)
                        break
                lsd_patterns = [r'"lsd":"([^"]+)"', r'name="lsd"\s+value="([^"]+)"', r'\["LSD",\[\],\{"token":"([^"]+)"\}']
                for pattern in lsd_patterns:
                    match = re.search(pattern, html)
                    if match:
                        lsd = match.group(1)
                        break
                jazoest_patterns = [r'jazoest=(\d+)', r'"jazoest":(\d+)']
                for pattern in jazoest_patterns:
                    match = re.search(pattern, html)
                    if match:
                        jazoest = match.group(1)
                        break
                if fb_dtsg and lsd:
                    return fb_dtsg, lsd, jazoest
                else:
                    if attempt < MAX_RETRIES - 1:
                        time.sleep(3)
            except Exception as e:
                if attempt < MAX_RETRIES - 1:
                    time.sleep(3)
        return None, None, None

    def submit_confirmation_code(self, user_id, confirmation_code, fb_dtsg, lsd, jazoest):
        if DEBUG:
            print(f"{CYAN}[DEBUG][T{self.thread_id}] Đang gửi mã: {confirmation_code}{RESET}")
        
        for attempt in range(MAX_RETRIES):
            try:
                client_mutation_id = str(uuid.uuid4())
                variables = {
                    "input": {
                        "actor_id": user_id,
                        "client_mutation_id": client_mutation_id,
                        "conf_code": {
                            "sensitive_string_value": confirmation_code
                        },
                        "ig_reg_data": None,
                        "machine_id": None
                    }
                }
                headers = {
                    'authority': 'www.facebook.com',
                    'accept': '*/*',
                    'accept-language': 'vi-VN,vi;q=0.9',
                    'content-type': 'application/x-www-form-urlencoded',
                    'origin': 'https://www.facebook.com',
                    'referer': 'https://www.facebook.com/',
                    'sec-ch-ua': f'"Chromium";v="{self.current_windows_ua.split("Chrome/")[1].split()[0].split(".")[0]}", "Not A;Brand";v="99"',
                    'sec-ch-ua-mobile': '?0',
                    'sec-ch-ua-platform': '"Windows"',
                    'sec-fetch-dest': 'empty',
                    'sec-fetch-mode': 'cors',
                    'sec-fetch-site': 'same-origin',
                    'user-agent': self.current_windows_ua,
                    'x-fb-friendly-name': 'useCAAFBConfirmationFormSubmitMutation',
                    'x-fb-lsd': lsd,
                }
                data = {
                    'av': user_id,
                    '__user': user_id,
                    '__a': '1',
                    'fb_dtsg': fb_dtsg,
                    'jazoest': jazoest if jazoest else '25509',
                    'lsd': lsd,
                    'variables': json.dumps(variables),
                    'doc_id': '24050931851170558',
                }
                response = self.session.post('https://www.facebook.com/api/graphql/', 
                                           headers=headers, data=data, timeout=TIMEOUT)
                response_text = decompress_response(response)
                if response_text.startswith('for (;;);'):
                    response_text = response_text[9:]
                result = json.loads(response_text)
                if 'errors' in result:
                    if DEBUG:
                        error_msg = result.get('errors', [{}])[0].get('message', 'Unknown')
                        print(f"{RED}[DEBUG][T{self.thread_id}] Lỗi: {error_msg}{RESET}")
                    if attempt < MAX_RETRIES - 1:
                        time.sleep(3)
                        continue
                    return False
                elif 'data' in result:
                    if DEBUG:
                        print(f"{GREEN}[DEBUG][T{self.thread_id}] Thành công!{RESET}")
                    return True
                if attempt < MAX_RETRIES - 1:
                    time.sleep(3)
            except Exception as e:
                if DEBUG:
                    print(f"{RED}[DEBUG][T{self.thread_id}] Exception: {e}{RESET}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(3)
        return False

    def get_uid_from_response(self, response_text):
        uid = self.session.cookies.get('c_user')
        if uid:
            return uid
        patterns = [
            r'"c_user":"(\d+)"', r'c_user=(\d+)', r'"uid":"(\d+)"',
            r'user_id":"(\d+)"', r'"id":"(\d+)"', r'profile.php?id=(\d+)', r'you/(\d+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, response_text)
            if match:
                return match.group(1)
        return None

    def get_full_cookie_string(self):
        cookie_parts = []
        for k, v in self.session.cookies.items():
            if v:
                cookie_parts.append(f"{k}={v}")
        return "; ".join(cookie_parts)

    def register_and_verify(self, first_names, last_names):
        self.refresh_ua()
        try:
            lsd, jazoest, m_ts, li = self.get_registration_tokens()
            if not lsd:
                return None
            fn = random.choice(first_names)
            ln = random.choice(last_names)
            temp_gen = TempEmailGenerator(proxy=self.proxy)
            reg_email = temp_gen.create_email()
            if not reg_email:
                return None
                
            payload = {
                'lsd': lsd, 'jazoest': jazoest, 'm_ts': m_ts, 'li': li,
                'firstname': fn, 'lastname': ln,
                'reg_email__': reg_email, 'reg_passwd__': PASSWORD,
                'sex': str(random.randint(1, 2)),
                'birthday_day': str(random.randint(1, 28)),
                'birthday_month': str(random.randint(1, 12)),
                'birthday_year': str(random.randint(1985, 2007)),
                'did_submit': '1'
            }
            time.sleep(random.uniform(3, 7))
            self.session.headers.update({'referer': 'https://m.facebook.com/reg/'})
            reg_res = self.session.post("https://m.facebook.com/reg/submit/", data=payload, timeout=TIMEOUT)
            time.sleep(5)
            uid = self.get_uid_from_response(reg_res.text)
            if not uid:
                if reg_res.history:
                    for resp in reg_res.history:
                        uid = self.get_uid_from_response(resp.text)
                        if uid:
                            break
                if not uid:
                    return None

            if DEBUG:
                print(f"{GREEN}[REG][T{self.thread_id}] Đăng ký OK - UID: {uid}{RESET}")

            cookie_string = self.get_full_cookie_string()
            fb_dtsg, lsd_token, jazoest_val = self.get_fb_dtsg_and_lsd_from_cookie(cookie_string)
            verification_code = temp_gen.get_verification_code(max_attempts=40, delay=3)
            
            verified = False
            if verification_code and fb_dtsg and lsd_token:
                verified = self.submit_confirmation_code(uid, verification_code, fb_dtsg, lsd_token, jazoest_val)
            
            if not verified:
                if DEBUG:
                    print(f"{RED}[REG][T{self.thread_id}] Không xác nhận được mã - Bỏ qua{RESET}")
                return None
            
            if DEBUG:
                print(f"{GREEN}[REG][T{self.thread_id}] Xác nhận mã thành công!{RESET}")
            
            is_live = check_single_uid_live(uid)
            token = ""
            if is_live:
                datr_value = extract_datr_from_cookie(cookie_string)
                if datr_value:
                    login = FacebookLogin(uid_phone_mail=uid, password=PASSWORD, datr_value=datr_value)
                    login_result = login.login()
                    if login_result['success']:
                        token = login_result['access_token']
            save_account(uid, PASSWORD, cookie_string, token, reg_email, is_live)
            return {'uid': uid, 'email': reg_email, 'password': PASSWORD, 'is_live': is_live}
        except Exception as e:
            if DEBUG:
                print(f"{RED}[REG][T{self.thread_id}] Exception: {e}{RESET}")
            return None


def worker_thread(thread_id, first_names, last_names):
    proxy = get_next_proxy()
    fb = FBStealthV11(proxy=proxy, thread_id=thread_id)
    while True:
        try:
            result = fb.register_and_verify(first_names, last_names)
            if result:
                with results_lock:
                    results_queue.append(result)
            time.sleep(random.randint(10, 20))
        except:
            time.sleep(30)


# ==================== MAIN ====================
if __name__ == "__main__":
    os.system('cls' if os.name=='nt' else 'clear')
    print("𝗧𝗢𝗢𝗟 𝗧𝗔̣𝗢 𝗙𝗕 𝗥𝗘𝗤𝗨𝗘𝗦𝗧𝗦\n")
    proxy_status, proxy_count = load_proxies()
    if proxy_status is None:
        print(f"{YELLOW}Không Có File Proxy.txt, Dùng IP Thật{RESET}")
    elif proxy_status is True and proxy_count > 0:
        print(f"{WHITE}Đã Tải {proxy_count} Proxy{RESET}")
    else:
        print(f"{YELLOW}Không Có Proxy, Dùng IP Thật{RESET}")

    first_names, last_names = load_names()
    print(f"{WHITE}Đã Tải {len(last_names)} Họ | Đã Tải {len(first_names)} Tên{RESET}")

    print(f"{WHITE}Nhập Số Luồng Muốn Tạo Tài Khoản:{RESET}")
    try:
        num_threads = int(input(f"{WHITE}➜ {RESET}").strip())
        if num_threads < 1:
            num_threads = 1
        elif num_threads > 1000:
            num_threads = 1000
    except:
        num_threads = 1

    print(f"\n{WHITE}Sẽ Tạo Tài Khoản Với {num_threads} Luồng{RESET}\n")

    for i in range(num_threads):
        t = threading.Thread(target=worker_thread, args=(i+1, first_names, last_names))
        t.daemon = True
        t.start()
        time.sleep(0.2)

    printed_count = 0
    try:
        while True:
            with results_lock:
                if len(results_queue) > printed_count:
                    for i in range(printed_count, len(results_queue)):
                        acc = results_queue[i]
                        if acc['is_live']:
                            print_live_box(acc['uid'], acc['email'], acc['password'])
                        else:
                            print_die_box(acc['uid'], acc['email'], acc['password'])
                        print()
                    printed_count = len(results_queue)
            time.sleep(1)
    except KeyboardInterrupt:
        print(f"\n{WHITE}[*] Đã dừng!{RESET}")