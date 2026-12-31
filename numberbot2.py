# -*- coding: utf-8 -*-
import os
import re
import sqlite3
import json
import threading
import time
import random
import html
from datetime import datetime, timedelta

import telebot
from telebot.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)
from telebot.apihelper import ApiTelegramException

import phonenumbers

# ================================================================
# Monkey-patch buttons to support Telegram's new 'style' field
# ================================================================
_orig_inline_init = InlineKeyboardButton.__init__
def _new_inline_init(self, *args, **kwargs):
    self._style = kwargs.pop('style', None)
    api_kwargs = kwargs.pop('api_kwargs', {})
    
    text = None
    if 'text' in kwargs:
        text = kwargs['text']
    elif len(args) > 0:
        text = args[0]
        
    if text and isinstance(text, str):
        for emo, eid in PREMIUM_EMOJIS.items():
            if text.startswith(emo):
                api_kwargs["icon_custom_emoji_id"] = eid
                new_text = text[len(emo):].strip()
                if 'text' in kwargs:
                    kwargs['text'] = new_text
                elif len(args) > 0:
                    args_list = list(args)
                    args_list[0] = new_text
                    args = tuple(args_list)
                break
                
    self._api_kwargs = api_kwargs
    _orig_inline_init(self, *args, **kwargs)
InlineKeyboardButton.__init__ = _new_inline_init

_orig_inline_to_dict = InlineKeyboardButton.to_dict
def _new_inline_to_dict(self):
    d = _orig_inline_to_dict(self)
    if hasattr(self, '_style') and self._style:
        d['style'] = self._style
    if hasattr(self, '_api_kwargs') and self._api_kwargs:
        d.update(self._api_kwargs)
    return d
InlineKeyboardButton.to_dict = _new_inline_to_dict

_orig_kb_init = KeyboardButton.__init__
def _new_kb_init(self, *args, **kwargs):
    self._style = kwargs.pop('style', None)
    self._api_kwargs = kwargs.pop('api_kwargs', {})
    _orig_kb_init(self, *args, **kwargs)
KeyboardButton.__init__ = _new_kb_init

_orig_kb_to_dict = KeyboardButton.to_dict
def _new_kb_to_dict(self):
    d = _orig_kb_to_dict(self)
    if hasattr(self, '_style') and self._style:
        d['style'] = self._style
    if hasattr(self, '_api_kwargs') and self._api_kwargs:
        d.update(self._api_kwargs)
    return d
KeyboardButton.to_dict = _new_kb_to_dict

# Premium Emoji IDs Mapping
PREMIUM_EMOJIS = {
    "⏳": "6113844439292054570", "☎️": "5467539229468793355", "♻️": "5911100572508885928",
    "⚙️": "5350396951407895212", "⚠": "5447644880824181073", "⚡": "4958479549265347295",
    "✅": "5336985409220001678", "❌": "5273914604752216432", "➕": "5298954496016138169",
    "⬅": "6206505206197261313", "⬅️": "6206505206197261313", "🆔": "5841276284155467413",
    "🆕": "6159046951447827245", "🇦": "5226734466315067436", "🌍": "6084845507304229827",
    "🏆": "6194737030165959506", "👤": "6307589808424228455", "👥": "6296504553667823627",
    "👮": "5377754411319698237", "💬": "6206495649895028694", "💰": "5332600543963522398",
    "💳": "4967518033061872209", "💵": "5393087483221123948", "💸": "5393087483221123948",
    "📁": "5433653135799228968", "📂": "5431721976769027887", "📅": "5413879192267805083",
    "📈": "5373001317042101552", "📉": "4956552088201986883", "📊": "6068960978781869518",
    "📝": "5334882760735598374", "📞": "6093587384954262033", "📢": "5388632425314140043",
    "📣": "5388632425314140043", "🔄": "6113844439292054570", "🔑": "5330115548900501467",
    "🔒": "5296369303661067030", "🔔": "5253742260054409879", "🔗": "4958689671950369798",
    "🗑": "5445267414562389170", "😕": "5210952531676504517", "🚀": "5408935401442267103",
    "🚫": "4956337889593000947", "🟢": "5327982530702359565", "🔵": "5330237710655306682",
    "🛠": "5350396951407895212", "🔙": "6206505206197261313", "👋": "5199885118214255386", "👇": "5042147419156907206","🤑": "5281029063459234079","🏦": "6235328740310653101","🔐": "5296369303661067030","💪": "5323261730283863478","🤮": "6129805886383723340","1️⃣": "6298670698948724690","2️⃣": "6203761490894264678","5️⃣": "6069076646546118271","3️⃣": "6156923364997862692","4️⃣": "6266818688905648040","🥵": "6159019669815562830","🥸": "5897520448559650257","🥇": "6269400956387987689","🥈": "5447203607294265305","🥉": "5453902265922376865","🏅": "5334644364280866007","🎖": "5332547853304734597","👿": "6237676661492424675","👺": "6266967801580231067","🖕": "5251437048027442994","🧜": "5253526785840146919","🌜": "6206319341487527808","➡️": "6158862632926319619","🤺": "5251671733630431622","🤖": "4956420859771225351","💎": "4956719506027185156","🙃": "4958900559139570572","😆": "6298670698948724690","🎉": "6206378324273403309","🌿": "5406745015365943482","🍀": "5253495814830974755","🫙": "6069120605536393253","😨": "5987696860351962116","🚨": "6190336264940559752","🧔": "5317013291602553603","🐎": "6069151001019946802","🫦": "5990286768581121572","💆": "6204104220694550861","🙊": "5987919876528807363","🐈": "6267107057304868214","🔍": "6318752565865482087","👥": "5249053508681883137","🐷": "6267152480878990865","🫑": "6267119710278522544","🦓": "6269303009658802514","🍏": "6203738495639360972","🎀": "6237651574588445185","🌭": "6086803441160558654","🔢": "6165865413893689502","🔺": "5251482540321045508","🔻": "6206108815075579644","Ⓜ️": "6206220960966646470","🏧": "4956596167451346576","🚾": "6206027872121918710","🚻": "6267152480878990865",
"🚹": "6267118537752450044",
"🎡": "6267039884016358504",
"🦗": "6267291337171670780",
"🥮": "6246890586113053878",
"🛞": "6264785189394717307",
"🍦": "6206090539989734881",
"🚒": "6114021507908767611",
"🐪": "6269377265348383859"
}

def P(emoji_or_id: str) -> str:
    if not emoji_or_id:
        return ""
    emoji_or_id = str(emoji_or_id)
    if emoji_or_id.isdigit() and len(emoji_or_id) > 10:
        return f'<tg-emoji emoji-id="{emoji_or_id}">⭐</tg-emoji>'
    eid = PREMIUM_EMOJIS.get(emoji_or_id)
    if eid:
        return f'<tg-emoji emoji-id="{eid}">{emoji_or_id}</tg-emoji>'
    return emoji_or_id

def parse_flag(flag_str: str) -> tuple[str, str | None]:
    if not flag_str or not isinstance(flag_str, str):
        return "", None
    m = re.search(r'emoji-id="(\d+)"[^>]*>(.*?)</tg-emoji>', flag_str)
    if m:
        return m.group(2).strip(), m.group(1)
    return flag_str.strip(), None

def KBtn(text, style=None):
    api_kwargs = {}
    cleaned_text = text
    for emo, eid in PREMIUM_EMOJIS.items():
        if emo in cleaned_text:
            api_kwargs["icon_custom_emoji_id"] = eid
            cleaned_text = cleaned_text.replace(emo, "")
    return KeyboardButton(cleaned_text.strip(), style=style, api_kwargs=api_kwargs)

# ================================================================
# CONFIG
# ================================================================
BOT_TOKEN = "8889964403:AAFUnnTCONWcBbHY2jOrouRtlsufZYCt9HY"

HARDCODED_OWNER_USERNAME = "sobuj_hossainex"
HARDCODED_OTP_GROUP_LINK = "https://t.me/+S64B-T6cOZY2MmFl"

DEFAULT_CONFIGS = {
    "channel_1_id": "0",
    "channel_2_id": "0",
    "ref_amount": "0.005",
    "min_withdraw": "0.5",
    "leaderboard_limit": "10",
    "leaderboard_reset_days": "7",
    "leaderboard_reset_at": datetime.now().isoformat(),
    "withdraw_enabled": "1",
    "without_country_code_enabled": "0",
    "support_username": HARDCODED_OWNER_USERNAME,
    
}

OWNER_USERNAME = None
CHANNEL_1_ID = 0
CHANNEL_2_ID = 0
REF_AMOUNT = 0.005
MIN_WITHDRAW = 0.5
OTP_GROUP_LINK = HARDCODED_OTP_GROUP_LINK
PAYMENT_PROOF_GROUP_ID = "-1003780995114"
PAYMENT_PROOF_BUTTON_LINK = ""

def refresh_configs():
    global OWNER_USERNAME, CHANNEL_1_ID, CHANNEL_2_ID, REF_AMOUNT, MIN_WITHDRAW, OTP_GROUP_LINK
    global PAYMENT_PROOF_GROUP_ID, PAYMENT_PROOF_BUTTON_LINK
    OWNER_USERNAME = get_config("support_username") or HARDCODED_OWNER_USERNAME
    OTP_GROUP_LINK = HARDCODED_OTP_GROUP_LINK
    PAYMENT_PROOF_GROUP_ID = get_config("payment_proof_group_id") or "-1003780995114"
    PAYMENT_PROOF_BUTTON_LINK = get_config("payment_proof_button_link") or "https://t.me/Facebooknumber1bot?start=8042824468"
    try:
        CHANNEL_1_ID = int(get_config("channel_1_id") or 0)
    except Exception:
        CHANNEL_1_ID = 0
    try:
        CHANNEL_2_ID = int(get_config("channel_2_id") or 0)
    except Exception:
        CHANNEL_2_ID = 0
    try:
        REF_AMOUNT = float(get_config("ref_amount") or 0.005)
    except Exception:
        REF_AMOUNT = 0.005
    try:
        MIN_WITHDRAW = float(get_config("min_withdraw") or 0.5)
    except Exception:
        MIN_WITHDRAW = 0.5

def get_config(key: str) -> str:
    with db_lock:
        cur.execute("SELECT val FROM configs WHERE key = ?", (key,))
        row = cur.fetchone()
        if row:
            return row[0]
        return DEFAULT_CONFIGS.get(key, "")

def set_config(key: str, val: str):
    with db_lock:
        cur.execute("INSERT OR REPLACE INTO configs (key, val) VALUES (?, ?)", (key, str(val)))
        conn.commit()
    refresh_configs()

FIXED_OTP_GROUP_ID = -1003818717998

FIXED_OWNER_ID = 8042824468
last_change_num_time = {}
SECOND_OWNER_ID = 6600482236
EXTRA_OWNER_IDS = [SECOND_OWNER_ID]
EXTRA_OTP_GROUP_IDS = []

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "number_bot.db")

def normalize_bot_token(t: str) -> str:
    if not t:
        return ""
    t = t.strip()
    if "api.telegram.org" in t and "/bot" in t:
        try:
            t = t.split("/bot", 1)[1]
            t = t.split("/", 1)[0].strip()
        except Exception:
            pass
    if t.lower().startswith("bot") and ":" in t[3:]:
        t = t[3:].strip()
    if ":" not in t:
        raise RuntimeError("BOT_TOKEN invalid format.")
    return t

def mask_token(t: str) -> str:
    t = t or ""
    if len(t) <= 12:
        return t
    return t[:6] + "..." + t[-6:]

BOT_TOKEN = normalize_bot_token(BOT_TOKEN)
if not BOT_TOKEN:
    raise RuntimeError("Set BOT_TOKEN in CONFIG section.")

OWNER_IDS = {int(FIXED_OWNER_ID)} | set(int(x) for x in EXTRA_OWNER_IDS if x)
OTP_INPUT_GROUP_IDS = {int(FIXED_OTP_GROUP_ID)} | set(int(x) for x in EXTRA_OTP_GROUP_IDS if x)

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML", num_threads=100)
BOT_USERNAME = None

conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)
conn.execute("PRAGMA journal_mode=WAL")
conn.execute("PRAGMA synchronous=NORMAL")
conn.execute("PRAGMA cache_size=-64000")
cur = conn.cursor()
db_lock = threading.RLock()

alloc_conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)
alloc_conn.execute("PRAGMA journal_mode=WAL")
alloc_conn.execute("PRAGMA synchronous=NORMAL")
alloc_conn.execute("PRAGMA cache_size=-64000")
alloc_lock = threading.Lock()

USER_DB_PATH = os.path.join(BASE_DIR, "user.db")
user_conn = sqlite3.connect(USER_DB_PATH, check_same_thread=False, timeout=30)
user_conn.execute("PRAGMA journal_mode=WAL")
user_conn.execute("PRAGMA synchronous=NORMAL")
user_conn.execute("PRAGMA cache_size=-64000")
user_cur = user_conn.cursor()
user_db_lock = threading.RLock()

with user_db_lock:
    user_cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            telegram_id INTEGER PRIMARY KEY,
            user_id INTEGER,
            balance REAL,
            referred_by INTEGER,
            joined_at TEXT,
            referral_count INTEGER,
            referral_earned REAL
        )
        """
    )
    user_conn.commit()

_thread_local = threading.local()
def _get_thread_cur():
    if not hasattr(_thread_local, 'cur'):
        _thread_local.cur = conn.cursor()
    return _thread_local.cur

_admin_cache: dict[int, tuple[float, bool]] = {}
_owner_cache: dict[int, tuple[float, bool]] = {}
_ADMIN_CACHE_TTL = 60.0
membership_cache: dict[int, tuple[float, bool]] = {}
_otp_detection_cache: dict[int, str | None] = {}
_otp_cache_lock = threading.RLock()

LEADERBOARD_BACKUP_PATH = os.path.join(BASE_DIR, "leaderboard_backup.json")

_LEADERBOARD_CACHE = {"data": None, "timestamp": 0, "key": None}

def init_db():
    with db_lock:
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA synchronous=NORMAL")
        cur.execute("PRAGMA temp_store=MEMORY")
        cur.execute("PRAGMA cache_size=-10000")

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE,
                balance REAL DEFAULT 0,
                referred_by INTEGER,
                joined_at TEXT,
                is_verified INTEGER DEFAULT 0,
                last_num_msg_id INTEGER DEFAULT 0,
                is_banned INTEGER DEFAULT 0,
                hide_country_code INTEGER DEFAULT 0
            )
        """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS blocked_users (
                telegram_id INTEGER PRIMARY KEY
            )
        """
        )

        try:
            cur.execute("ALTER TABLE users ADD COLUMN is_banned INTEGER DEFAULT 0")
            conn.commit()
        except Exception:
            pass
        try:
            cur.execute("ALTER TABLE users ADD COLUMN is_verified INTEGER DEFAULT 0")
            conn.commit()
        except Exception:
            pass
        try:
            cur.execute("ALTER TABLE users ADD COLUMN last_num_msg_id INTEGER DEFAULT 0")
            conn.commit()
        except Exception:
            pass
        try:
            cur.execute("ALTER TABLE users ADD COLUMN hide_country_code INTEGER DEFAULT 0")
            conn.commit()
        except Exception:
            pass

        cur.execute("CREATE TABLE IF NOT EXISTS admins (telegram_id INTEGER PRIMARY KEY, role TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS categories (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE, emoji TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS batches (id INTEGER PRIMARY KEY AUTOINCREMENT, category_id INTEGER, country TEXT, flag TEXT, type_desc TEXT, short_name TEXT, per_user INTEGER, rate REAL DEFAULT 0, created_at TEXT, is_deleted INTEGER DEFAULT 0, is_enabled INTEGER DEFAULT 1, FOREIGN KEY (category_id) REFERENCES categories (id))")
        cur.execute("CREATE TABLE IF NOT EXISTS numbers (id INTEGER PRIMARY KEY AUTOINCREMENT, batch_id INTEGER, value TEXT, is_used INTEGER DEFAULT 0, used_by INTEGER, used_at TEXT, is_current INTEGER DEFAULT 0, FOREIGN KEY (batch_id) REFERENCES batches (id))")
        cur.execute("CREATE TABLE IF NOT EXISTS withdraw_requests (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, amount REAL, details TEXT, created_at TEXT, status TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS otps (id INTEGER PRIMARY KEY AUTOINCREMENT, number TEXT, user_tg_id INTEGER, content TEXT, otp_code TEXT, created_at TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS configs (key TEXT PRIMARY KEY, val TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS required_channels (id INTEGER PRIMARY KEY AUTOINCREMENT, channel_id INTEGER, button_text TEXT, invite_link TEXT)")

        cur.execute("PRAGMA table_info(otps)")
        cols = [row[1] for row in cur.fetchall()]
        if "otp_code" not in cols:
            cur.execute("ALTER TABLE otps ADD COLUMN otp_code TEXT")
            conn.commit()
        cur.execute("PRAGMA table_info(batches)")
        cols = [row[1] for row in cur.fetchall()]
        if "category_id" not in cols:
            cur.execute("ALTER TABLE batches ADD COLUMN category_id INTEGER")
            conn.commit()
        if "rate" not in cols:
            cur.execute("ALTER TABLE batches ADD COLUMN rate REAL DEFAULT 0")
            conn.commit()
        cur.execute("PRAGMA table_info(withdraw_requests)")
        cols = [row[1] for row in cur.fetchall()]
        if "amount" not in cols:
            cur.execute("ALTER TABLE withdraw_requests ADD COLUMN amount REAL")
            conn.commit()
        cur.execute("PRAGMA table_info(numbers)")
        cols = [row[1] for row in cur.fetchall()]
        if "is_current" not in cols:
            cur.execute("ALTER TABLE numbers ADD COLUMN is_current INTEGER DEFAULT 0")
            conn.commit()
        cur.execute("PRAGMA table_info(batches)")
        cols = [row[1] for row in cur.fetchall()]
        if "is_enabled" not in cols:
            cur.execute("ALTER TABLE batches ADD COLUMN is_enabled INTEGER DEFAULT 1")
            conn.commit()

        cur.execute("CREATE INDEX IF NOT EXISTS idx_users_telegram_id ON users(telegram_id)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_numbers_batch_used ON numbers(batch_id, is_used)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_numbers_used_by_current ON numbers(used_by, is_current)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_batches_is_deleted ON batches(is_deleted)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_otps_user ON otps(user_tg_id)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_otps_created_at ON otps(created_at)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_numbers_used_by ON numbers(used_by)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_numbers_batch_current ON numbers(batch_id, is_current)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_numbers_batch_used ON numbers(batch_id, is_used)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_otps_created_user ON otps(created_at, user_tg_id)")

        conn.commit()
        for oid in OWNER_IDS:
            cur.execute("INSERT OR IGNORE INTO admins (telegram_id, role) VALUES (?, 'owner')", (oid,))
        conn.commit()
        refresh_configs()

init_db()

user_states: dict[int, dict] = {}
_HOT_CACHE: dict = {}
_HOT_CACHE_TTL = 30.0

def _hcache_get(key: str):
    entry = _HOT_CACHE.get(key)
    if entry and (time.time() - entry[0]) < _HOT_CACHE_TTL:
        return entry[1]
    return None

def _hcache_set(key: str, val):
    _HOT_CACHE[key] = (time.time(), val)

def _hcache_invalidate(prefix: str = None):
    if prefix is None:
        _HOT_CACHE.clear()
    else:
        keys = [k for k in _HOT_CACHE if k.startswith(prefix)]
        for k in keys:
            del _HOT_CACHE[k]

def get_categories_cached():
    v = _hcache_get("cats")
    if v is not None:
        return v
    with db_lock:
        cur.execute("""
            SELECT c.id, c.name, c.emoji
            FROM categories c
            JOIN batches b ON b.category_id = c.id
            JOIN numbers n ON n.batch_id = b.id AND n.is_used = 0
            WHERE b.is_deleted = 0 AND (b.is_enabled = 1 OR b.is_enabled IS NULL)
            GROUP BY c.id, c.name, c.emoji
            ORDER BY c.name ASC
        """)
        rows = cur.fetchall()
    _hcache_set("cats", rows)
    return rows

def get_batch_countries_cached(cat_id: int):
    key = f"cat_countries_{cat_id}"
    v = _hcache_get(key)
    if v is not None:
        return v
    with db_lock:
        cur.execute("""
            SELECT b.id, b.country, b.flag, COUNT(n.id) as avail
            FROM batches b
            JOIN numbers n ON n.batch_id = b.id AND n.is_used = 0
            WHERE b.category_id = ? AND b.is_deleted = 0 AND (b.is_enabled = 1 OR b.is_enabled IS NULL)
            GROUP BY b.id, b.country, b.flag
            ORDER BY b.country ASC
        """, (cat_id,))
        rows = cur.fetchall()
    _hcache_set(key, rows)
    return rows

def set_state(user_id: int, state_name: str, data=None):
    user_states[user_id] = {"state": state_name, "data": data or {}}

def get_state(user_id: int):
    return user_states.get(user_id, {"state": None, "data": {}})

def clear_state(user_id: int):
    user_states.pop(user_id, None)

def cleanup_caches():
    global membership_cache, user_states, _otp_detection_cache
    if len(membership_cache) > 1000:
        membership_cache.clear()
    if len(user_states) > 500:
        user_states.clear()
    if len(_admin_cache) > 500:
        _admin_cache.clear()
    if len(_owner_cache) > 500:
        _owner_cache.clear()
    if len(last_change_num_time) > 1000:
        last_change_num_time.clear()
    if len(_otp_detection_cache) > 200:
        with _otp_cache_lock:
            _otp_detection_cache.clear()
    last_snap = getattr(snapshot_user_to_file, "_last_snap", {})
    if len(last_snap) > 1000:
        last_snap.clear()
    import gc
    gc.collect()

def snapshot_user_to_file(tg_id: int):
    now_ts = time.time()
    if random.random() < 0.01:
        cleanup_caches()
    last_snap = getattr(snapshot_user_to_file, "_last_snap", {})
    if len(last_snap) > 1000:
        last_snap.clear()
    if tg_id in last_snap and (now_ts - last_snap[tg_id]) < 300:
        return
    with db_lock:
        cur.execute("SELECT id, telegram_id, balance, referred_by, joined_at FROM users WHERE telegram_id = ?", (tg_id,))
        row = cur.fetchone()
        if not row:
            return
        user_id, telegram_id, balance, referred_by, joined_at = row
        cur.execute("SELECT COUNT(*) FROM users WHERE referred_by = ?", (telegram_id,))
        rc = cur.fetchone()
        ref_count = int(rc[0]) if rc and rc[0] is not None else 0
        ref_earned = float(ref_count) * float(REF_AMOUNT)
    try:
        with user_db_lock:
            user_cur.execute(
                "INSERT OR REPLACE INTO users (telegram_id, user_id, balance, referred_by, joined_at, referral_count, referral_earned) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (telegram_id, user_id, float(balance or 0.0), referred_by, joined_at, ref_count, ref_earned)
            )
            user_conn.commit()
        last_snap[tg_id] = now_ts
        snapshot_user_to_file._last_snap = last_snap
    except Exception:
        pass

def is_admin(user_id: int) -> bool:
    now_ts = time.time()
    cached = _admin_cache.get(user_id)
    if cached and (now_ts - cached[0]) < _ADMIN_CACHE_TTL:
        return cached[1]
    with db_lock:
        cur.execute("SELECT 1 FROM admins WHERE telegram_id = ?", (user_id,))
        result = cur.fetchone() is not None
    _admin_cache[user_id] = (now_ts, result)
    return result

def is_owner(user_id: int) -> bool:
    now_ts = time.time()
    cached = _owner_cache.get(user_id)
    if cached and (now_ts - cached[0]) < _ADMIN_CACHE_TTL:
        return cached[1]
    with db_lock:
        cur.execute("SELECT 1 FROM admins WHERE telegram_id = ? AND role = 'owner'", (user_id,))
        result = cur.fetchone() is not None
    _owner_cache[user_id] = (now_ts, result)
    return result

def _invalidate_admin_cache(user_id: int = None):
    if user_id is not None:
        _admin_cache.pop(user_id, None)
        _owner_cache.pop(user_id, None)
    else:
        _admin_cache.clear()
        _owner_cache.clear()

def get_or_create_user(tg_id: int, ref_id: int | None):
    with db_lock:
        cur.execute("SELECT id, is_banned FROM users WHERE telegram_id = ?", (tg_id,))
        row = cur.fetchone()
        if row:
            return row[0]
        now = datetime.utcnow().isoformat()
        cur.execute("INSERT INTO users (telegram_id, referred_by, joined_at, is_banned, hide_country_code) VALUES (?,?,?,0,0)", (tg_id, ref_id if ref_id and ref_id != tg_id else None, now))
        conn.commit()
        user_id = cur.lastrowid
        snapshot_user_to_file(tg_id)
        if ref_id and ref_id != tg_id:
            cur.execute("UPDATE users SET balance = balance + ? WHERE telegram_id = ?", (REF_AMOUNT, ref_id))
            conn.commit()
            snapshot_user_to_file(ref_id)
        return user_id

def is_user_banned(tg_id: int) -> bool:
    with db_lock:
        cur.execute("SELECT is_banned FROM users WHERE telegram_id = ?", (tg_id,))
        row = cur.fetchone()
        return row[0] == 1 if row else False

def get_user_activity_stats(tg_id: int) -> dict:
    stats = {"today_otp": 0, "lifetime_otp": 0, "balance": 0.0, "ref_count": 0}
    with db_lock:
        cur.execute("SELECT COUNT(*) FROM otps WHERE user_tg_id = ? AND DATE(created_at) = DATE('now')", (tg_id,))
        row = cur.fetchone()
        stats["today_otp"] = row[0] if row else 0
        cur.execute("SELECT COUNT(*) FROM otps WHERE user_tg_id = ?", (tg_id,))
        row = cur.fetchone()
        stats["lifetime_otp"] = row[0] if row else 0
        cur.execute("SELECT balance FROM users WHERE telegram_id = ?", (tg_id,))
        row = cur.fetchone()
        stats["balance"] = float(row[0]) if row and row[0] is not None else 0.0
        cur.execute("SELECT COUNT(*) FROM users WHERE referred_by = ?", (tg_id,))
        row = cur.fetchone()
        stats["ref_count"] = row[0] if row else 0
    return stats

def get_user_balance(tg_id: int) -> float:
    with db_lock:
        cur.execute("SELECT balance FROM users WHERE telegram_id = ?", (tg_id,))
        row = cur.fetchone()
        return float(row[0]) if row else 0.0

def get_ref_stats(user_tg_id: int) -> tuple[int, float]:
    with db_lock:
        cur.execute("SELECT COUNT(*) FROM users WHERE referred_by = ?", (user_tg_id,))
        row = cur.fetchone()
    ref_count = int(row[0]) if row and row[0] is not None else 0
    ref_earned = float(ref_count) * float(REF_AMOUNT)
    return ref_count, ref_earned

def normalize_number(raw: str) -> str | None:
    text = raw.strip()
    if not text:
        return None
    for ch in [" ", "-", "(", ")", "\t"]:
        text = text.replace(ch, "")
    if not text:
        return None
    if not text.startswith("+"):
        text = "+" + text
    if not re.fullmatch(r"\+\d{7,15}", text):
        return None
    return text

def extract_otp_from_text(text: str) -> str | None:
    if not text:
        return None
    text_hash = hash(text)
    with _otp_cache_lock:
        if text_hash in _otp_detection_cache:
            return _otp_detection_cache[text_hash]
    result = None
    digits = re.findall(r'(?<!\d)\d{4,8}(?!\d)', text)
    if digits:
        for d in digits:
            idx = text.find(d)
            if idx != -1:
                start = max(0, idx - 30)
                end = min(len(text), idx + len(d) + 30)
                context = text[start:end].lower()
                if re.search(r'(otp|code|password|passcode|verification|pin)', context):
                    result = d
                    break
        if not result:
            for d in digits:
                if len(d) in (5, 6):
                    result = d
                    break
            if not result:
                result = digits[0]
    if not result:
        m = re.search(r"(OTP|code|password|passcode|verification)[^\d]{0,15}([\d\-\s]{3,16})", text, flags=re.IGNORECASE)
        if m:
            raw = m.group(2)
            result = re.sub(r"\D", "", raw)
            if not (3 <= len(result) <= 8):
                result = None
    with _otp_cache_lock:
        _otp_detection_cache[text_hash] = result
        if len(_otp_detection_cache) > 200:
            _otp_detection_cache.clear()
    return result

def region_to_flag(region_code: str) -> str:
    if not region_code or len(region_code) != 2:
        return ""
    region_code = region_code.upper()
    return "".join(chr(ord("🇦") + ord(c) - ord("A")) for c in region_code)

COUNTRY_NAMES = {
    "AF": "Afghanistan", "AL": "Albania", "DZ": "Algeria", "AS": "American Samoa", "AD": "Andorra",
    "AO": "Angola", "AI": "Anguilla", "AQ": "Antarctica", "AG": "Antigua and Barbuda", "AR": "Argentina",
    "AM": "Armenia", "AW": "Aruba", "AU": "Australia", "AT": "Austria", "AZ": "Azerbaijan",
    "BS": "Bahamas", "BH": "Bahrain", "BD": "Bangladesh", "BB": "Barbados", "BY": "Belarus",
    "BE": "Belgium", "BZ": "Belize", "BJ": "Benin", "BM": "Bermuda", "BT": "Bhutan",
    "BO": "Bolivia", "BA": "Bosnia / Herzegovina", "BW": "Botswana", "BV": "Bouvet Island", "BR": "Brazil",
    "IO": "British Indian Ocean Territory", "BN": "Brunei Darussalam", "BG": "Bulgaria", "BF": "Burkina Faso", "BI": "Burundi",
    "KH": "Cambodia", "CM": "Cameroon", "CA": "Canada", "CV": "Cape Verde", "KY": "Cayman Island",
    "CF": "Central African Republic", "TD": "Chad", "CL": "Chile", "CN": "China", "CX": "Christmas Island",
    "CC": "Cocos (Keeling) Islands", "CO": "Colombia", "KM": "Comoros", "CG": "Congo", "CD": "Congo (Democratic Republic)",
    "CK": "Cook Islands", "CR": "Costa Rica", "CI": "Cote D'Ivoire", "HR": "Croatia", "CU": "Cuba",
    "CY": "Cyprus", "CZ": "Czech Republic", "DK": "Denmark", "DJ": "Djibouti", "DM": "Dominica",
    "DO": "Dominican Republic", "EC": "Ecuador", "EG": "Egypt", "SV": "El Salvador", "GQ": "Equatorial Guinea",
    "ER": "Eritrea", "EE": "Estonia", "ET": "Ethiopia", "FK": "Falkland Islands", "FO": "Faroe Islands",
    "FJ": "Fiji", "FI": "Finland", "FR": "France", "GF": "French Guiana", "PF": "French Polynesia",
    "TF": "French Southern Territories", "GA": "Gabon", "GM": "Gambia", "GE": "Georgia", "DE": "Germany",
    "GH": "Ghana", "GI": "Gibraltar", "GR": "Greece", "GL": "Greenland", "GD": "Grenada",
    "GP": "Guadeloupe", "GU": "Guam", "GT": "Guatemala", "GN": "Guinea", "GW": "Guinea-Bissau",
    "GY": "Guyana", "HT": "Haiti", "HM": "Heard/McDonald Islands", "VA": "Holy See (Vatican City)", "HN": "Honduras",
    "HK": "Hong Kong", "HU": "Hungary", "IS": "Iceland", "IN": "India", "ID": "Indonesia",
    "IR": "Iran", "IQ": "Iraq", "IE": "Ireland", "IL": "Israel", "IT": "Italy",
    "JM": "Jamaica", "JP": "Japan", "JO": "Jordan", "KZ": "Kazakhstan", "KE": "Kenya",
    "KI": "Kiribati", "KP": "Korea (North)", "KR": "Korea (South)", "KW": "Kuwait", "KG": "Kyrgyzstan",
    "LA": "Laos", "LV": "Latvia", "LB": "Lebanon", "LS": "Lesotho", "LR": "Liberia",
    "LY": "Libya", "LI": "Liechtenstein", "LT": "Lithuania", "LU": "Luxembourg", "MO": "Macau",
    "MK": "Macedonia", "MG": "Madagascar", "MW": "Malawi", "MY": "Malaysia", "MV": "Maldives",
    "ML": "Mali", "MT": "Malta", "MH": "Marshall Islands", "MQ": "Martinique", "MR": "Mauritania",
    "MU": "Mauritius", "YT": "Mayotte", "MX": "Mexico", "FM": "Micronesia", "MD": "Moldova",
    "MC": "Monaco", "MN": "Mongolia", "MS": "Montserrat", "MA": "Morocco", "MZ": "Mozambique",
    "MM": "Myanmar", "NA": "Namibia", "NR": "Nauru", "NP": "Nepal", "NL": "Netherlands",
    "AN": "Netherlands Antilles", "NC": "New Caledonia", "NZ": "New Zealand", "NI": "Nicaragua", "NE": "Niger",
    "NG": "Nigeria", "NU": "Niue", "NF": "Norfolk Island", "MP": "Northern Mariana Islands", "NO": "Norway",
    "OM": "Oman", "PK": "Pakistan", "PW": "Palau", "PS": "Palestinian Territory", "PA": "Panama",
    "PG": "Papua New Guinea", "PY": "Paraguay", "PE": "Peru", "PH": "Philippines", "PN": "Pitcairn",
    "PL": "Poland", "PT": "Portugal", "PR": "Puerto Rico", "QA": "Qatar", "RE": "Reunion",
    "RO": "Romania", "RU": "Russian Federation", "RW": "Rwanda", "SH": "Saint Helena", "KN": "Saint Kitts and Nevis",
    "LC": "Saint Lucia", "PM": "Saint Pierre and Miquelon", "VC": "Saint Vincent and Grenadines", "WS": "Samoa",
    "SM": "San Marino", "ST": "Sao Tome and Principe", "SA": "Saudi Arabia", "SN": "Senegal", "CS": "Serbia and Montenegro",
    "SC": "Seychelles", "SL": "Sierra Leone", "SG": "Singapore", "SK": "Slovakia", "SI": "Slovenia",
    "SB": "Solomon Islands", "SO": "Somalia", "ZA": "South Africa", "GS": "South Georgia/Sandwich Islands", "ES": "Spain",
    "LK": "Sri Lanka", "SD": "Sudan", "SR": "Suriname", "SJ": "Svalbard and Jan Mayen", "SZ": "Swaziland",
    "SE": "Sweden", "CH": "Switzerland", "SY": "Syrian Arab Republic", "TW": "Taiwan", "TJ": "Tajikistan",
    "TZ": "Tanzania", "TH": "Thailand", "TL": "Timor-Leste", "TG": "Togo", "TK": "Tokelau",
    "TO": "Tonga", "TT": "Trinidad and Tobago", "TN": "Tunisia", "TR": "Turkey", "TM": "Turkmenistan",
    "TC": "Turks and Caicos Islands", "TV": "Tuvalu", "UG": "Uganda", "UA": "Ukraine", "AE": "United Arab Emirates",
    "GB": "United Kingdom", "US": "United States", "UM": "United States Minor Outlying Islands", "UY": "Uruguay",
    "UZ": "Uzbekistan", "VU": "Vanuatu", "VE": "Venezuela", "VN": "Vietnam", "VG": "Virgin Islands, British",
    "VI": "Virgin Islands, U.S.", "WF": "Wallis and Futuna", "EH": "Western Sahara", "YE": "Yemen",
    "ZM": "Zambia", "ZW": "Zimbabwe",
}

REGION_TO_PREMIUM = {
"AF": ("🇦🇫", "5291937511591925566"), "AX": ("🇦🇽", "5294077418917616055"), "AL": ("🇦🇱", "5294202819077756005"),
"DZ": ("🇩🇿", "5294048127240655242"), "AS": ("🇦🇸", "5291994273879709721"), "AD": ("🇦🇩", "5294215205763434181"),
"AO": ("🇦🇴", "5294516785482062829"), "AI": ("🇦🇮", "5292186323342350940"), "AG": ("🇦🇬", "5294005972136647964"),
"AR": ("🇦🇷", "5292208210495689627"), "AM": ("🇦🇲", "5291978717508164018"), "AW": ("🇦🇼", "5294007002928798927"),
"AU": ("🇦🇺", "5294444247779399477"), "AT": ("🇦🇹", "5291975174160145850"), "AZ": ("🇦🇿", "5294323533428579078"),
"BS": ("🇧🇸", "5294031587321600012"), "BH": ("🇧🇭", "5294108398516720753"), "BD": ("🇧🇩", "5291824687096027834"),
"BB": ("🇧🇧", "5294526187165471742"), "BY": ("🇧🇾", "5294134426018536120"), "BE": ("🇧🇪", "5291774466043435275"),
"BZ": ("🇧🇿", "5294171848068584842"), "BJ": ("🇧🇯", "5293984969746566866"), "BT": ("🇧🇹", "5294121983498277263"),
"BO": ("🇧🇴", "5294201479047957700"), "BW": ("🇧🇼", "5294026179957772585"), "BR": ("🇧🇷", "5291892229751723900"),
"BN": ("🇧🇳", "5292098293692650297"), "BG": ("🇧🇬", "5294308947719640437"), "BF": ("🇧🇫", "5294153164960848949"),
"BI": ("🇧🇮", "5294051631933967760"), "KH": ("🇰🇭", "5294225191562400452"), "CM": ("🇨🇲", "5291997306126626950"),
"CA": ("🇨🇦", "5292290347450259214"), "CV": ("🇨🇻", "5292203503211535593"), "CF": ("🇨🇫", "5294210571493724819"),
"TD": ("🇹🇩", "5291780728105753403"), "CL": ("🇨🇱", "5294231037012888049"), "CN": ("🇨🇳", "5294068833277990704"),
"CO": ("🇨🇴", "5294010206974397371"), "KM": ("🇰🇲", "5294351381996521508"), "CG": ("🇨🇬", "5294035229453865597"),
"CK": ("🇨🇰", "5292098684534675100"), "CR": ("🇨🇷", "5292063805105263554"), "CI": ("🇨🇮", "5293991322003200135"),
"HR": ("🇭🇷", "5291999676948569127"), "CU": ("🇨🇺", "5291963947115631526"), "CY": ("🇨🇾", "5294062721539526918"),
"CZ": ("🇨🇿", "5294242852467923382"), "DK": ("🇩🇰", "5294531860817268837"), "DJ": ("🇩🇯", "5294127214768468283"),
"DM": ("🇩🇲", "5294485513825178032"), "DO": ("🇩🇴", "5294522197140857947"), "EC": ("🇪🇨", "5292083733753517221"),
"EG": ("🇪🇬", "5293992082212409502"), "SV": ("🇸🇻", "5294337307388695687"), "GQ": ("🇬🇶", "5292170045416297012"),
"ER": ("🇪🇷", "5291922054004625949"), "EE": ("🇪🇪", "5291951143818123103"), "ET": ("🇪🇹", "5292245976143124155"),
"GI": ("🇬🇮", "5292055799286224027"), "GM": ("🇬🇲", "5294399820637688352"), "GL": ("🇬🇱", "5292014752283774878"),
"FI": ("🇫🇮", "5294049961191690629"), "FR": ("🇫🇷", "5291817660529533837"), "GA": ("🇬🇦", "5294321325815389139"),
"GE": ("🇬🇪", "5294349389131697267"), "DE": ("🇩🇪", "5292013274815028523"), "GH": ("🇬🇭", "5294347396266873249"),
"GR": ("🇬🇷", "5291948395039054764"), "GW": ("🇬🇼", "5294409819321550432"), "GT": ("🇬🇹", "5294336633078831209"),
"GN": ("🇬🇳", "5291892096607739008"), "GY": ("🇬🇾", "5292062692708736193"), "HT": ("🇭🇹", "5292045130587462814"),
"HN": ("🇭🇳", "5291901034434682297"), "HK": ("🇭🇰", "5292166459118606932"), "HU": ("🇭🇺", "5294229581018975260"),
"IS": ("🇮🇸", "5294354358408859664"), "IN": ("🇮🇳", "5291933173674957761"), "IR": ("🇮🇷", "5294220170745630736"),
"IQ": ("🇮🇶", "5294325010897327367"), "IE": ("🇮🇪", "5294471971793293647"), "IM": ("🇮🇲", "5294318478252070646"),
"IL": ("🇮🇱", "5294069056616289553"), "IT": ("🇮🇹", "5291826830284709120"), "JM": ("🇯🇲", "5294505107465982830"),
"JP": ("🇯🇵", "5291799063321139445"), "JE": ("🇯🇪", "5291950280529697493"), "JO": ("🇯🇴", "5291988613112814801"),
"KZ": ("🇰🇿", "5294227175837290463"), "KE": ("🇰🇪", "5292111852904416801"), "KI": ("🇰🇮", "5294538934628405146"),
"KP": ("🇰🇵", "5294193812531333564"), "KR": ("🇰🇷", "5294408281723262763"), "KW": ("🇰🇼", "5292066437920218075"),
"KG": ("🇰🇬", "5292091954320922577"), "LA": ("🇱🇦", "5291981530711746037"), "LV": ("🇱🇻", "5292236016113966127"),
"LB": ("🇱🇧", "5294193108156699621"), "LS": ("🇱🇸", "5292040693886247604"), "LR": ("🇱🇷", "5291793810576137439"),
"LY": ("🇱🇾", "5291858711826946840"), "LI": ("🇱🇮", "5292048742654957785"), "LT": ("🇱🇹", "5294343084119708700"),
"LU": ("🇱🇺", "5294423709245787718"), "MK": ("🇲🇰", "5294023611567332075"), "MG": ("🇲🇬", "5291991568050312348"),
"MW": ("🇲🇼", "5294241881805312589"), "MY": ("🇲🇾", "5291858351049696702"), "MV": ("🇲🇻", "5292004203844097218"),
"ML": ("🇲🇱", "5292086972158858331"), "MT": ("🇲🇹", "5294532213004588353"), "MH": ("🇲🇭", "5294180730060954484"),
"MR": ("🇲🇷", "5294429743674840973"), "MU": ("🇲🇺", "5294127824653797277"), "MX": ("🇲🇽", "5294535073452809778"),
"FM": ("🇫🇲", "5291838156113470124"), "MD": ("🇲🇩", "5294158486425325375"), "MC": ("🇲🇨", "5294378161117614233"),
"MN": ("🇲🇳", "5294316532631883496"), "MA": ("🇲🇦", "5292108962391414885"), "MZ": ("🇲🇿", "5294086708931874940"),
"MM": ("🇲🇲", "5294254478944393569"), "NA": ("🇳🇦", "5292021761670404922"), "NR": ("🇳🇷", "5294463274484521342"),
"NP": ("🇳🇵", "5294458756178924088"), "NL": ("🇳🇱", "5291917797692042265"), "NZ": ("🇳🇿", "5294189019347833274"),
"NI": ("🇳🇮", "5294240825243358100"), "NE": ("🇳🇪", "5291809418487290691"), "NG": ("🇳🇬", "5294456308047563965"),
"NU": ("🇳🇺", "5294471336138134209"), "NO": ("🇳🇴", "5291761718580502030"), "OM": ("🇴🇲", "5291813666209946812"),
"PK": ("🇵🇰", "5291825606219029010"), "PS": ("🇵🇸", "5294289826525238172"), "PA": ("🇵🇦", "5291959935616178405"),
"PG": ("🇵🇬", "5291917995260533077"), "PY": ("🇵🇾", "5294525611639852679"), "PH": ("🇵🇭", "5291798075478661634"),
"PE": ("🇵🇪", "5292099427564018941"), "PL": ("🇵🇱", "5292190970496963836"), "PT": ("🇵🇹", "5294436555492973610"),
"PR": ("🇵🇷", "5292121516580820347"), "QA": ("🇶🇦", "5292166360334357676"), "RO": ("🇷🇴", "5294107724206856227"),
"RU": ("🇷🇺", "5294335323113807278"), "RW": ("🇷🇼", "5294191265615729158"), "SM": ("🇸🇲", "5292147350809106831"),
"ST": ("🇸🇹", "5292183188016222701"), "SA": ("🇸🇦", "5294163983983463099"), "SN": ("🇸🇳", "5292087023698466689"),
"RS": ("🇷🇸", "5294458584380230360"), "SC": ("🇸🇨", "5291891186074672309"), "SL": ("🇸🇱", "5294494314213167952"),
"SG": ("🇸🇬", "5294451304410663668"), "SK": ("🇸🇰", "5294538440707166931"), "SI": ("🇸🇮", "5294279359689938006"),
"SB": ("🇸🇧", "5294283890880433237"), "SO": ("🇸🇴", "5294058817414255960"), "ZA": ("🇿🇦", "5294325281480266304"),
"ES": ("🇪🇸", "5294513087515216901"), "LK": ("🇱🇰", "5292102670264328257"), "SD": ("🇸🇩", "5294177148058228060"),
"SR": ("🇸🇷", "5294396668131692138"), "SZ": ("🇸🇿", "5294312482477724867"), "SE": ("🇸🇪", "5291737091238026321"),
"CH": ("🇨🇭", "5291791748991835084"), "SY": ("🇸🇾", "5294013428199869487"), "TW": ("🇹🇼", "5294095745543069603"),
"TJ": ("🇹🇯", "5294120269806328883"), "TZ": ("🇹🇿", "5292146096678658977"), "TH": ("🇹🇭", "5293994384314882755"),
"TG": ("🇹🇬", "5294097669688415562"), "TO": ("🇹🇴", "5294283689016973348"), "TT": ("🇹🇹", "5294362935458548705"),
"TN": ("🇹🇳", "5294484680601521871"), "TR": ("🇹🇷", "5293993400767367408"), "TM": ("🇹🇲", "5294098958178603764"),
"TC": ("🇹🇨", "5294320866253884749"), "US": ("🇺🇸", "5294244076533600593"), "UG": ("🇺🇬", "5294192317882716626"),
"AE": ("🇦🇪", "5294314831824835370"), "GB": ("🇬🇧", "5293993521026453119"), "UA": ("🇺🇦", "5294263837678131580"),
"VU": ("🇻🇺", "5294448585696368047"), "UZ": ("🇺🇿", "5294217645304864345"), "UY": ("🇺🇾", "5291928449210932974"),
"VE": ("🇻🇪", "5294476442854247878"), "VN": ("🇻🇳", "5294235963340379688"), "VI": ("🇻🇮", "5294228039125718124"),
"YE": ("🇾🇪", "5294058972033076492"), "ZM": ("🇿🇲", "5294100109229838880"), "ZW": ("🇿🇼", "5294422158762592930")
}

def detect_country_from_number(num: str):
    try:
        parsed = phonenumbers.parse(num, None)
        region = phonenumbers.region_code_for_number(parsed)
        country_name = COUNTRY_NAMES.get(region)
        if not country_name and region:
            country_name = region
        if not country_name:
            country_name = f"Country +{parsed.country_code}"
        if region and region in REGION_TO_PREMIUM:
            emo, eid = REGION_TO_PREMIUM[region]
            flag = f'<tg-emoji emoji-id="{eid}">{emo}</tg-emoji>'
        else:
            std_flag = region_to_flag(region) if region else ""
            flag = std_flag if std_flag else "🌍"
        return {
            "country_name": country_name,
            "flag": flag,
            "region": region,
            "country_code": parsed.country_code,
        }
    except Exception:
        return None

def is_member_all_channels(user_id: int) -> bool:
    if is_user_banned(user_id):
        return False
    with db_lock:
        cur.execute("SELECT is_verified FROM users WHERE telegram_id = ?", (user_id,))
        row = cur.fetchone()
        if row and row[0] == 1:
            return True
        cur.execute("SELECT channel_id FROM required_channels")
        rows = cur.fetchall()
    if not rows:
        return True
    now_ts = time.time()
    cached = membership_cache.get(user_id)
    if cached:
        ts, ok = cached
        if ok and (now_ts - ts) < 600:
            return True
    for (ch,) in rows:
        try:
            member = bot.get_chat_member(ch, user_id)
            if member.status in ("left", "kicked"):
                membership_cache[user_id] = (now_ts, False)
                return False
        except Exception:
            membership_cache[user_id] = (now_ts, False)
            return False
    membership_cache[user_id] = (now_ts, True)
    return True

def format_amount(val: float) -> str:
    try:
        s = f"{float(val):.8f}"
    except Exception:
        return str(val)
    s = s.rstrip("0").rstrip(".")
    return s or "0"

def build_welcome_text(user_first_name: str) -> str:
    return (
        f"{P('👋')} <b>  𝙒𝙀𝙇𝘾𝙊𝙈𝙀 𝘽𝙍𝙊𝙏𝙃𝙀𝙍 {user_first_name} {P('🫦')} </b>\n\n"
       f"{P('💆')}  𝙐𝙇𝙏𝙍𝘼 𝙎𝙀𝘾𝙐𝙍𝙄𝙏𝙔 𝘼𝙉𝘿 𝙁𝘼𝙎𝙏 {P('😆')}\n"
        f"{P('🙊')}  𝙋𝙍𝙀𝙈𝙄𝙐𝙈 𝙊𝙏𝙋 𝘼𝙉𝘿 𝙎𝙏𝙊𝘾𝙆 {P('😨')} \n"
        f"{P('🐈')}  𝙐𝙇𝙏𝙍𝘼 𝙁𝘼𝙎𝙏 𝘿𝙀𝙇𝙄𝙑𝙀𝙍𝙔 {P('🫙')}\n\n"
        f"{P('🍀')} <i> 𝘾𝙃𝙊𝙊𝙎𝙀 𝘼𝙉 𝙊𝙋𝙏𝙄𝙊𝙉 {P('🌿')}</i>"
    )
SELECT_COUNTRY_TEXT = f"{P('🌍')} <b>Select Country:</b>"

# ----- NEW: 2-COLUMN MAIN MENU -----
def build_main_menu_keyboard(user_id: int) -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    if is_user_banned(user_id):
        kb.row(KBtn("💬 𝗦𝗨𝗣𝗣𝗢𝗥𝗧", style="primary"))
    else:
        kb.row(
            KBtn("📞 𝗚𝗘𝗧 𝗡𝗨𝗠𝗕𝗘𝗥", style="success"),
            KeyboardButton("𝗟𝗜𝗩𝗘 𝗧𝗥𝗔𝗙𝗙𝗜𝗖", style="danger", api_kwargs={"icon_custom_emoji_id": "5260291556899831755"})
        )
        kb.row(
            KBtn("👥 𝗥𝗘𝗙𝗘𝗥 & 𝗘𝗔𝗥𝗡", style="primary"),
            KBtn("💰 𝗕𝗔𝗟𝗔𝗡𝗖𝗘", style="primary")
        )
        kb.row(
            KBtn("🚒 𝐀𝐯𝐚𝐢𝐥𝐚𝐛𝐥𝐞 𝐂𝐨𝐮𝐧𝐭𝐫𝐲", style="primary"),
            KBtn("🌜 𝐋𝐞𝐚𝐝𝐞𝐫𝐛𝐨𝐚𝐫𝐝", style="primary")
        )
        kb.row(
            KBtn("💬 𝗦𝗨𝗣𝗣𝗢𝗥𝗧", style="primary"),
            
        )
        if is_admin(user_id):
            kb.row(KBtn("🛠 𝗔𝗗𝗠𝗜𝗡 𝗣𝗔𝗡𝗘𝗟", style="danger"))
    return kb

def build_join_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    with db_lock:
        cur.execute("SELECT button_text, invite_link FROM required_channels")
        rows = cur.fetchall()
    for text, link in rows:
        kb.row(InlineKeyboardButton(text, url=link, api_kwargs={"style": "primary", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("📢")}))
    kb.row(InlineKeyboardButton("Verify", callback_data="verify_join", api_kwargs={"style": "success", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("✅")}))
    return kb

def build_balance_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("𝗕𝗞𝗔𝗦𝗛", callback_data="wdm:bkash", api_kwargs={"style": "primary", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("🏦")}),
        InlineKeyboardButton("𝗡𝗔𝗚𝗔𝗗", callback_data="wdm:nagad", api_kwargs={"style": "primary", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("👿")}),
    )
    kb.row(
        InlineKeyboardButton("𝗕𝗜𝗡𝗔𝗡𝗖𝗘", callback_data="wdm:binance", api_kwargs={"style": "primary", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("🤑")}),
        InlineKeyboardButton("𝗥𝗢𝗖𝗞𝗘𝗧", callback_data="wdm:rocket", api_kwargs={"style": "primary", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("🌭")}),
    )
    kb.row(InlineKeyboardButton("Back to Menu", callback_data="back_menu", api_kwargs={"style": "danger", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("🔙")}))
    return kb

def build_confirm_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("Confirm", callback_data="wd_confirm", api_kwargs={"style": "success", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("✅")}),
        InlineKeyboardButton("Cancel", callback_data="wd_cancel", api_kwargs={"style": "danger", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("❌")}),
    )
    return kb

def build_status_text() -> str:
    with db_lock:
        cur.execute(
            """
            SELECT b.short_name, b.country, b.flag, c.emoji,
                   COUNT(n.id) as available
            FROM batches b
            LEFT JOIN categories c ON b.category_id = c.id
            JOIN numbers n ON n.batch_id = b.id AND n.is_used = 0
            WHERE b.is_deleted = 0
            GROUP BY b.id, b.short_name, b.country, b.flag, c.emoji
            ORDER BY b.short_name ASC, b.country ASC
            """
        )
        rows = cur.fetchall()
    if not rows:
        return f"{P('📊')} <b>𝗔𝗩𝗔𝗜𝗟𝗔𝗕𝗟𝗘 𝗡𝗨𝗠𝗕𝗘𝗥𝗦</b>\n\nNo numbers available at the moment."
    lines = []
    for short_name, country, flag, cat_emoji, avail in rows:
        emo_char, emo_id = parse_flag(flag or "")
        if emo_id and emo_id != "6188045471118790922":
            final_flag = f'<tg-emoji emoji-id="{emo_id}">{emo_char}</tg-emoji>'
        else:
            final_flag = emo_char.strip()
        lines.append(f"{P(cat_emoji)} {short_name} | {final_flag} {country} | <code>{avail}</code>")
    return f"{P('📊')} <b>𝗔𝗩𝗔𝗜𝗟𝗔𝗕𝗟𝗘 𝗡𝗨𝗠𝗕𝗘𝗥𝗦</b>\n\n" + "\n".join(lines)

def build_live_traffic_text() -> str:
    last_30_minutes = (datetime.utcnow() - timedelta(minutes=30)).isoformat()

    with db_lock:
        cur.execute(
            "SELECT COUNT(id) FROM otps WHERE created_at >= ?",
            (last_30_minutes,)
        )
        total_row = cur.fetchone()
        total_otps = total_row[0] if total_row and total_row[0] else 0

        if total_otps == 0:
            return (
                f"{P('📊')} <b>ACTIVE TRAFFIC REPORT</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n\n"
                f"{P('🟢')} online\n"
                f"{P('⏳')} Tracking OTP : Last 30 Minutes\n\n"
                f"No OTPs received recently."
            )

        cur.execute(
            """
            SELECT c.name,
                   c.emoji,
                   b.country,
                   b.flag,
                   COUNT(DISTINCT o.id) as otp_count
            FROM otps o
            JOIN numbers n
                ON o.number = n.value
               AND o.user_tg_id = n.used_by
            JOIN batches b
                ON n.batch_id = b.id
            LEFT JOIN categories c
                ON b.category_id = c.id
            WHERE o.created_at >= ?
            GROUP BY c.name, c.emoji, b.country, b.flag
            ORDER BY otp_count DESC
            LIMIT 20
            """,
            (last_30_minutes,)
        )

        rows = cur.fetchall()

    text = (
        f"{P('📊')} <b>ACTIVE TRAFFIC REPORT</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        
        f"{P('🐪')} 𝐋𝐈𝐕𝐄 𝐓𝐑𝐀𝐅𝐅𝐈𝐂 𝐋𝐀𝐒𝐓 𝟑𝟎 𝐌𝐢𝐧𝐮𝐭𝐞𝐬\n\n"
    )

    current_category = None

    for cat_name, cat_emoji, country, flag, count in rows:

        if current_category != cat_name:
            if current_category is not None:
                text += "└─────────────────\n\n"

            text += f"┌── [ {P(cat_emoji)} <b>{cat_name} Traffic</b> ]\n"
            current_category = cat_name

        emo_char, emo_id = parse_flag(flag or "")
        if emo_id and emo_id != "6188045471118790922":
            final_flag = f'<tg-emoji emoji-id="{emo_id}">{emo_char}</tg-emoji>'
        else:
            final_flag = emo_char.strip()

        percent = (count / total_otps) * 100

        text += (
            f"├ {final_flag} <b>{country}</b> ➜ "
            f"<b>{percent:.1f}%</b> {P('✅')}\n"
        )

    text += "└──────────────────"

    return text

def build_refer_text(user_tg_id: int) -> str:
    global BOT_USERNAME
    balance = get_user_balance(user_tg_id)
    ref_count, ref_earned = get_ref_stats(user_tg_id)
    ref_link = f"https://t.me/{BOT_USERNAME}?start={user_tg_id}"
    return (
        f"{P('👥')} <b>Refer & Earn</b>\n\n"
        f"{P('🔗')} <b>Your referral link:</b>\n<code>{ref_link}</code>\n\n"
        f"{P('📈')} <b>Total referrals:</b> <code>{ref_count}</code>\n"
        f"{P('💵')} <b>Referral earnings:</b> <code>{format_amount(ref_earned)}$</code>\n"
        f"{P('➕')} <b>Per referral:</b> <code>{format_amount(REF_AMOUNT)}$</code>\n\n"
        f"{P('💳')} <b>Your current balance:</b> <code>{format_amount(balance)}$</code>"
    )

def build_leaderboard_text(viewer_id: int) -> str:
    try:
        limit = int(get_config("leaderboard_limit") or 5)
    except Exception:
        limit = 5
    try:
        reset_days = int(get_config("leaderboard_reset_days") or 7)
    except Exception:
        reset_days = 7
    reset_at = get_config("leaderboard_reset_at")
    if not reset_at:
        reset_at = datetime.now().isoformat()
        set_config("leaderboard_reset_at", reset_at)
    try:
        reset_ts = datetime.fromisoformat(reset_at)
        if (datetime.now() - reset_ts).days >= reset_days:
            reset_at = datetime.now().isoformat()
            set_config("leaderboard_reset_at", reset_at)
    except Exception:
        reset_at = datetime.now().isoformat()
        set_config("leaderboard_reset_at", reset_at)

    cache_key = f"leaderboard_{reset_at}_{limit}"
    now_ts = time.time()
    if _LEADERBOARD_CACHE.get("key") == cache_key and (now_ts - _LEADERBOARD_CACHE["timestamp"]) < 30:
        rows = _LEADERBOARD_CACHE["data"]
    else:
        with db_lock:
            cur.execute(
                """
                SELECT user_tg_id, COUNT(*) as total_otp
                FROM otps
                WHERE created_at >= ?
                GROUP BY user_tg_id
                ORDER BY total_otp DESC
                LIMIT ?
                """,
                (reset_at, limit)
            )
            rows = cur.fetchall()
        _LEADERBOARD_CACHE["key"] = cache_key
        _LEADERBOARD_CACHE["data"] = rows
        _LEADERBOARD_CACHE["timestamp"] = now_ts

    if not rows:
        return f"{P('🏆')} {P('✅')} <b>TOP {limit} USERS LEADERBOARD</b> {P('✅')}\n{P('✅')}━━━━━ 𝗧𝗢𝗣 𝗨𝗦𝗘𝗥𝗦  ━━━━━\n\n{P('❌')}𝗡𝗼 𝗢𝗧𝗣 𝗥𝗲𝗰𝗲𝗶𝘃𝗲𝗱 𝗬𝗲𝘁"

    admin_view = is_admin(viewer_id)
    medal_icons = [f"{P('🥇')}", f"{P('🥈')}", f"{P('🥉')}", f"{P('🏅')}", f"{P('🎖')}"]
    lines = []
    for i, (tg_id, total) in enumerate(rows):
        try:
            chat = bot.get_chat(tg_id)
            first_name = html.escape(chat.first_name or "User")
            username = chat.username
        except Exception:
            first_name = "User"
            username = None
        if admin_view:
            display_name = f"@{username}" if username else f"<code>{tg_id}</code>"
        else:
            display_name = first_name
        icon = medal_icons[i] if i < len(medal_icons) else "🏅"
        usd_earn = total * 0.005
        bdt_earn = usd_earn * 126
        lines.append(f"{icon} <b>{display_name} {P('🍦')}</b>\n{P('🧜')} <code>{total}</code> OTPs | <code>{format_amount(bdt_earn)} TK</code> {P('🚨')}")
    return f"{P('🏆')} {P('✅')} <b>TOP {limit} USERS LEADERBOARD</b> {P('✅')}\n{P('🤖')} ━━━━ 𝗧𝗢𝗣 𝗨𝗦𝗘𝗥𝗦  ━━━━ {P('🤖')}\n\n" + "\n\n".join(lines) + f"\n\n{P('🤖')} 𝗟𝗲𝗮𝗱𝗲𝗿𝗯𝗼𝗮𝗿𝗱 𝗥𝗲𝗳𝗿𝗲𝘀𝗵 𝗘𝘃𝗲𝗿𝘆 <code>{reset_days} 𝐝𝐚𝐲𝐬</code>"

def build_leaderboard_keyboard():
    kb = InlineKeyboardMarkup()
    kb.row(InlineKeyboardButton("🔄 𝐑𝐞𝐟𝐫𝐞𝐬𝐡", callback_data="refresh_leaderboard"))
    return kb

def build_balance_text(user_tg_id: int) -> str:
    balance = get_user_balance(user_tg_id)
    pending = 0.0
    with db_lock:
        cur.execute("SELECT id FROM users WHERE telegram_id = ?", (user_tg_id,))
        row = cur.fetchone()
        if row:
            user_id_db = row[0]
            cur.execute("SELECT COALESCE(SUM(amount), 0) FROM withdraw_requests WHERE user_id = ? AND status = 'pending'", (user_id_db,))
            pending = cur.fetchone()[0]
    return (
        f"{P('1️⃣')} <b>𝐘𝐨𝐮𝐫 𝐁𝐚𝐥𝐚𝐧𝐜𝐞 𝐝𝐞𝐭𝐚𝐢𝐥𝐬</b> {P('2️⃣')}\n\n"
        f"{P('5️⃣')} 𝐀𝐯𝐚𝐢𝐥𝐚𝐛𝐥𝐞 𝐛𝐚𝐥𝐚𝐧𝐜𝐞   {P('🫑')} <code>{format_amount(balance)}$</code>\n"
        f"{P('⏳')} 𝗣𝗲𝗻𝗱𝗶𝗻𝗴 𝘄𝗶𝘁𝗵𝗱𝗿𝗮𝘄 {P('🫑')} <code>{format_amount(pending)}$</code>\n"
        f"{P('3️⃣')} 𝗠𝗶𝗻𝗶𝗺𝘂𝗺 𝘄𝗶𝘁𝗵𝗱𝗿𝗮𝘄 {P('🫑')} <code>{format_amount(MIN_WITHDRAW)}$</code>\n\n"
        f"{P('4️⃣')} 𝐂𝐡𝐨𝐨𝐬𝐞 𝐚 𝐰𝐢𝐭𝐡𝐝𝐫𝐚𝐰𝐚𝐥 𝐦𝐞𝐭𝐡𝐨𝐝  {P('4️⃣')}"
    )

def _broadcast_send_safe(uid: int, send_fn) -> str:
    max_retries = 5
    for _ in range(max_retries):
        try:
            send_fn(uid)
            return "ok"
        except ApiTelegramException as e:
            if e.error_code == 429:
                retry_after = 5
                try:
                    retry_after = int(e.result_json.get("parameters", {}).get("retry_after", 5))
                except Exception:
                    pass
                time.sleep(retry_after + 1)
                continue
            elif e.error_code in (403, 400):
                return "blocked"
            else:
                return "skip"
        except Exception:
            return "skip"
    return "skip"

def broadcast_new_stock(batch_id: int, admin_chat_id: int = None, admin_msg_id: int = None):
    try:
        b_conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)
        b_conn.execute("PRAGMA journal_mode=WAL")
        b_conn.execute("PRAGMA synchronous=NORMAL")
        b_conn.execute("PRAGMA cache_size=-64000")
        b_cur = b_conn.cursor()
    except Exception:
        return
    try:
        b_cur.execute("SELECT b.country, b.flag, b.short_name, b.rate, c.emoji FROM batches b LEFT JOIN categories c ON b.category_id = c.id WHERE b.id = ?", (batch_id,))
        row = b_cur.fetchone()
        if not row:
            return
        country, flag, short_name, rate, cat_emoji = row
        if admin_chat_id and admin_msg_id:
            try:
                bot.edit_message_text("📣 <b>Preparing Broadcast...</b>\n\n🔍 Fetching users...", admin_chat_id, admin_msg_id)
            except Exception:
                pass
        emo_char, emo_id = parse_flag(flag)
        if emo_id and emo_id != "6188045471118790922":
            title_flag = f'<tg-emoji emoji-id="{emo_id}">{emo_char}</tg-emoji>'
        else:
            title_flag = emo_char.strip()
        text = f"{P('🆕')} <b>𝙉𝙀𝙒 𝙎𝙏𝙊𝘾𝙆 𝘼𝘿𝘿𝙀𝘿</b> {P('6204104220694550861')}\n\n{title_flag} | {P(cat_emoji)} <code>{html.escape(str(short_name))}</code> {P('🛞')} {P('🥮')} \n{P('5409048419211682843')} 𝐑𝐞𝐰𝐚𝐫𝐝 𝐩𝐞𝐫 𝐎𝐓𝐏 <code>{format_amount(rate)}$</code>"
        kb = InlineKeyboardMarkup()
        kb.row(InlineKeyboardButton("GET NUMBER", callback_data=f"getnums_{batch_id}", api_kwargs={"style": "", "icon_custom_emoji_id": "6093587384954262033"}))
        b_cur.execute("SELECT telegram_id FROM users WHERE telegram_id NOT IN (SELECT telegram_id FROM blocked_users) AND is_banned = 0")
        rows = b_cur.fetchall()
        print(f"[BROADCAST] Users fetched successfully, to send: {len(rows)}")
    except Exception as e:
        print(f"[BROADCAST ERROR] Failed to fetch data: {e}")
        b_conn.close()
        return
    if admin_chat_id and admin_msg_id:
        try:
            bot.edit_message_text(f"📣 <b>Broadcasting...</b>\n\n👤 Found {len(rows)} users\n⏳ Starting...", admin_chat_id, admin_msg_id)
        except Exception:
            pass
    sent = 0
    failed = 0
    newly_blocked = []
    import functools
    from concurrent.futures import ThreadPoolExecutor
    send_fn = functools.partial(bot.send_message, text=text, reply_markup=kb)
    def _worker(uid):
        return uid, _broadcast_send_safe(uid, send_fn)
    with ThreadPoolExecutor(max_workers=15) as executor:
        for uid, result in executor.map(_worker, [r[0] for r in rows]):
            if result == "ok":
                sent += 1
            elif result == "blocked":
                failed += 1
                newly_blocked.append((uid,))
            else:
                failed += 1
            if sent > 0 and sent % 50 == 0:
                if admin_chat_id and admin_msg_id:
                    try:
                        total = len(rows)
                        filled = int(10 * sent // total)
                        bar = "▰" * filled + "▱" * (10 - filled)
                        pct = int(100 * sent // total)
                        progress_text = f"📣 <b>Broadcasting...</b>\n\n<code>{bar}</code> {pct}%\n✅ Sent: {sent} / {total}\n❌ Failed: {failed}"
                        bot.edit_message_text(progress_text, admin_chat_id, admin_msg_id)
                    except Exception:
                        pass
    if admin_chat_id and admin_msg_id:
        try:
            bot.edit_message_text(f"✅ <b>Broadcast Completed!</b>\n\n👤 Total Users: {len(rows)}\n🚀 Successfully Sent: {sent}\n🚫 Failed/Blocked: {failed}", admin_chat_id, admin_msg_id)
        except Exception:
            pass
    if newly_blocked:
        try:
            b_cur.executemany("INSERT OR IGNORE INTO blocked_users (telegram_id) VALUES (?)", newly_blocked)
            b_conn.commit()
        except Exception:
            pass
    b_conn.close()
    cleanup_caches()

# ================================================================
# LEADERBOARD BACKUP
# ================================================================
def backup_leaderboard():
    try:
        limit = int(get_config("leaderboard_limit") or 10)
    except:
        limit = 10
    with db_lock:
        cur.execute(
            """
            SELECT user_tg_id, COUNT(*) as total_otp
            FROM otps
            GROUP BY user_tg_id
            ORDER BY total_otp DESC
            LIMIT ?
            """,
            (limit,)
        )
        rows = cur.fetchall()
    data = []
    for tg_id, count in rows:
        try:
            chat = bot.get_chat(tg_id)
            name = chat.first_name or "User"
            username = chat.username
        except:
            name = "Unknown"
            username = None
        data.append({
            "user_id": tg_id,
            "name": name,
            "username": username,
            "total_otp": count,
            "backup_time": datetime.now().isoformat()
        })
    with open(LEADERBOARD_BACKUP_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"[BACKUP] Leaderboard backed up to {LEADERBOARD_BACKUP_PATH}")

def leaderboard_backup_scheduler():
    while True:
        now = datetime.now()
        next_midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        sleep_seconds = (next_midnight - now).total_seconds()
        time.sleep(sleep_seconds)
        backup_leaderboard()

# ================================================================
# START COMMAND
# ================================================================
@bot.message_handler(commands=["start"])
def cmd_start(message):
    global BOT_USERNAME
    if BOT_USERNAME is None:
        BOT_USERNAME = bot.get_me().username

    args = message.text.split()
    ref_id = None
    if len(args) > 1:
        try:
            ref_id = int(args[1])
        except Exception:
            ref_id = None

    user_tg_id = message.from_user.id
    get_or_create_user(user_tg_id, ref_id)
    clear_state(user_tg_id)

    if is_user_banned(user_tg_id):
        bot.send_message(
            message.chat.id,
            f"{P('❌')}<b> 𝐘𝐨𝐮 𝐚𝐫𝐞 𝐛𝐚𝐧𝐧𝐞𝐝 𝐟𝐫𝐨𝐦 𝐮𝐬𝐢𝐧𝐠 𝐭𝐡𝐢𝐬 𝐛𝐨𝐭 {P('🎡')}</b>",
            parse_mode="HTML"
        )
        return

    with db_lock:
        cur.execute("UPDATE numbers SET is_current = 0 WHERE used_by = ? AND is_used = 1 AND value NOT IN (SELECT number FROM otps WHERE user_tg_id = ?)", (user_tg_id, user_tg_id))
        conn.commit()

    if not is_member_all_channels(message.from_user.id):
        bot.send_message(message.chat.id, "Please join all required channels first, then tap <b>Verify</b>.", reply_markup=build_join_keyboard())
        return

    bot.send_message(
        message.chat.id,
        build_welcome_text(message.from_user.first_name),
        reply_markup=build_main_menu_keyboard(message.from_user.id),
        parse_mode="HTML"
    )

# ================================================================
# CALLBACK ROUTER
# ================================================================
@bot.callback_query_handler(func=lambda call: True)
def callback_router(call):
    data = call.data
    user_id = call.from_user.id

    if data == "reset_leaderboard":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        kb = InlineKeyboardMarkup()
        kb.row(
            InlineKeyboardButton("✅ Yes, Reset", callback_data="reset_leaderboard_confirm", api_kwargs={"style": "danger"}),
            InlineKeyboardButton("❌ Cancel", callback_data="reset_leaderboard_cancel", api_kwargs={"style": "primary"})
        )
        bot.edit_message_text(
            "⚠️ <b>Are you sure you want to reset the leaderboard?</b>\n\nThis will clear all current rankings and start fresh.",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=kb
        )
        return

    if data == "reset_leaderboard_confirm":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        set_config("leaderboard_reset_at", datetime.utcnow().isoformat())
        _LEADERBOARD_CACHE.clear()
        bot.answer_callback_query(call.id, "✅ Leaderboard has been reset!", show_alert=True)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        send_admin_panel(call.message.chat.id, user_id)
        return

    if data == "reset_leaderboard_cancel":
        bot.answer_callback_query(call.id, "Cancelled.")
        bot.delete_message(call.message.chat.id, call.message.message_id)
        send_admin_panel(call.message.chat.id, user_id)
        return

    if data.startswith("ban_user_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return

        target_id = int(data.split("_")[2])

        if target_id in OWNER_IDS:
            bot.answer_callback_query(
                call.id,
                "❌ The Owner cannot be banned.",
                show_alert=True
            )
            return

        with db_lock:
            cur.execute(
                "UPDATE users SET is_banned = 1 WHERE telegram_id = ?",
                (target_id,)
            )
            conn.commit()

        bot.answer_callback_query(call.id, f"User {target_id} banned.")
        admin_user_mgmt_show(
            call.message.chat.id,
            call.message.message_id,
            target_id
        )
        return

    if data.startswith("unban_user_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        target_id = int(data.split("_")[2])
        with db_lock:
            cur.execute("UPDATE users SET is_banned = 0 WHERE telegram_id = ?", (target_id,))
            conn.commit()
        bot.answer_callback_query(call.id, f"User {target_id} unbanned.")
        admin_user_mgmt_show(call.message.chat.id, call.message.message_id, target_id)
        return

    if data.startswith("add_bal_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        target_id = int(data.split("_")[2])
        set_state(user_id, "admin_add_balance", {"target": target_id})
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, f"{P('🚾')} 𝐄𝐧𝐭𝐞𝐫 𝐚𝐦𝐨𝐮𝐧𝐭 𝐭𝐨 𝐀𝐃𝐃 𝐭𝐨 𝐮𝐬𝐞𝐫 {P('🆔')} {target_id}:\n 𝐄𝐱𝐚𝐦𝐩𝐥𝐞 {P('➡️')} 0.5")
        return

    if data.startswith("deduct_bal_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        target_id = int(data.split("_")[2])
        set_state(user_id, "admin_deduct_balance", {"target": target_id})
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, f"Enter amount to DEDUCT from user {target_id}:\nExample: `0.5`")
        return

    if data == "admin_user_mgmt":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        set_state(user_id, "admin_search_user", {})
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, f"{P('🔍')} <b>User Management</b>\n\nSend the Telegram User ID to search.\nExample: <code>123456789</code>", parse_mode="HTML")
        return

    if data == "refresh_leaderboard":
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        _LEADERBOARD_CACHE.clear()
        bot.answer_callback_query(call.id, "Refreshed!")
        bot.edit_message_text(
            build_leaderboard_text(user_id),
            call.message.chat.id,
            call.message.message_id,
            parse_mode="HTML",
            reply_markup=build_leaderboard_keyboard()
        )
        return

    if data == "toggle_withdraw":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        current = get_config("withdraw_enabled")
        if current == "1":
            set_config("withdraw_enabled", "0")
            bot.answer_callback_query(call.id, f"{P('🖕')}  Withdraw OFF")
        else:
            set_config("withdraw_enabled", "1")
            bot.answer_callback_query(call.id, f"{P('👺')} Withdraw ON")
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        send_admin_panel(call.message.chat.id, user_id)
        return

    if data == "toggle_without_cc":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        current = get_config("without_country_code_enabled")
        if current == "1":
            set_config("without_country_code_enabled", "0")
            bot.answer_callback_query(call.id, f"{P('🖕')} Without Country Code OFF")
        else:
            set_config("without_country_code_enabled", "1")
            bot.answer_callback_query(call.id, f"{P('👺')} Without Country Code ON")
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        send_admin_panel(call.message.chat.id, user_id)
        return

    if data == "toggle_user_cc":
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        if get_config("without_country_code_enabled") != "1":
            bot.answer_callback_query(call.id, "Feature disabled by admin.", show_alert=True)
            return

        with db_lock:
            cur.execute("UPDATE users SET hide_country_code = 1 - hide_country_code WHERE telegram_id = ?", (user_id,))
            conn.commit()

        with db_lock:
            cur.execute("""
                SELECT n.value, b.id as batch_id, b.country, b.flag, b.short_name, b.per_user, c.emoji
                FROM numbers n
                JOIN batches b ON n.batch_id = b.id
                LEFT JOIN categories c ON b.category_id = c.id
                WHERE n.used_by = ? AND n.is_current = 1
            """, (user_id,))
            rows = cur.fetchall()

        if not rows:
            bot.answer_callback_query(call.id, "Toggled! (No numbers active)")
            return

        first = rows[0]
        batch_id = first[1]
        country = first[2]
        flag = first[3] or ''
        short_name = first[4]
        per_user = first[5]
        cat_emoji = first[6] or ''

        hide = get_user_hide_country_code(user_id)

        text_msg = f"{P('🌍')} 𝐂𝐨𝐮𝐧𝐭𝐫𝐲 <b>{country} </b> {flag} {P(cat_emoji)}\n{P('⏳')} <b> 𝐖𝐚𝐢𝐭𝐢𝐧𝐠 𝐟𝐨𝐫 𝐎𝐓𝐏 {P('3️⃣')}</b>\n"

        kb = InlineKeyboardMarkup()
        btn_icon_id = PREMIUM_EMOJIS.get("📞")
        if cat_emoji:
            if cat_emoji.isdigit() and len(cat_emoji) > 10:
                btn_icon_id = cat_emoji
            else:
                emo_char, emo_id = parse_flag(cat_emoji)
                if emo_id:
                    btn_icon_id = emo_id

        for row in rows:
            val = row[0]
            display_val = val if not hide else get_national_number(val)
            kb.add(InlineKeyboardButton(
                text=display_val,
                copy_text=CopyText(display_val),
                api_kwargs={"style": "", "icon_custom_emoji_id": btn_icon_id}
            ))

        kb.row(InlineKeyboardButton("𝘾𝙃𝘼𝙉𝙂𝙀 𝙉𝙐𝙈𝘽𝙀𝙍 ", callback_data=f"chgnum_{batch_id}", api_kwargs={"style": "success", "icon_custom_emoji_id": "5897514680418571853"}))
        kb.row(InlineKeyboardButton("𝘾𝙃𝘼𝙉𝙂𝙀 𝘾𝙊𝙐𝙉𝙏𝙔 ", callback_data="changecountry", api_kwargs={"style": "primary", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("🌍")}))

        if get_config("without_country_code_enabled") == "1":
            # FIXED LABEL: toggle based on hide
            toggle_label = "🔺 𝗦𝗵𝗼𝘄 𝗖𝗼𝘂𝗻𝘁𝗿𝘆 𝗖𝗼𝗱𝗲" if hide else "🔻 𝗗𝗲𝗹𝗲𝘁𝗲 𝗖𝗼𝘂𝗻𝘁𝗿𝘆 𝗖𝗼𝗱𝗲"
            button_style = "primary" if hide else "danger"
            kb.row(
                InlineKeyboardButton(
                    toggle_label,
                    callback_data="toggle_user_cc",
                    api_kwargs={"style": button_style},
                )
            )

        with db_lock:
            cur.execute("SELECT last_num_msg_id FROM users WHERE telegram_id = ?", (user_id,))
            row = cur.fetchone()
            msg_id = row[0] if row else None
        if OTP_GROUP_LINK:
            kb.row(InlineKeyboardButton("𝙊𝙏𝙋 𝙂𝙍𝙊𝙐𝙋", url=OTP_GROUP_LINK, api_kwargs={"style": "", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("🔔")}))
        if msg_id:
            try:
                bot.edit_message_text(text_msg, call.message.chat.id, msg_id, reply_markup=kb)
                bot.answer_callback_query(call.id, "𝐂𝐂 𝐂𝐡𝐚𝐧𝐠𝐞 𝐬𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥")
            except Exception as e:
                bot.send_message(call.message.chat.id, text_msg, reply_markup=kb)
                bot.answer_callback_query(call.id, "Toggled! (new message sent)")
        else:
            bot.send_message(call.message.chat.id, text_msg, reply_markup=kb)
            bot.answer_callback_query(call.id, "Toggled!")
        return

    if not any(x in data for x in ["verify", "wdc_", "wdr_", "delcat_", "delbatch_", "confirmdel_", "chgnum_", "ban_user", "unban_user", "add_bal", "deduct_bal"]):
        try:
            bot.answer_callback_query(call.id, cache_time=5)
        except Exception:
            pass

    if data == "verify_join":
        user_id = call.from_user.id
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        if is_member_all_channels(user_id):
            with db_lock:
                cur.execute("UPDATE users SET is_verified = 1 WHERE telegram_id = ?", (user_id,))
                conn.commit()
            bot.answer_callback_query(call.id, "✅ Verified!")
            try:
                bot.delete_message(call.message.chat.id, call.message.message_id)
            except Exception:
                pass
            bot.send_message(call.message.chat.id, build_welcome_text(call.from_user.first_name), reply_markup=build_main_menu_keyboard(user_id), parse_mode="HTML")
        else:
            bot.answer_callback_query(call.id, "❌ Please join all channels first.", show_alert=True)
        return

    if data.startswith("refresh2fa:"):
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        secret = data.split(":", 1)[1]
        try:
            code = pyotp.TOTP(secret).now()
            kb = InlineKeyboardMarkup()
            kb.row(InlineKeyboardButton("🔄 Refresh Code", callback_data=f"refresh2fa:{secret}"), InlineKeyboardButton("🗑 Delete now", callback_data="del2fa"))
            bot.edit_message_text(f"{P('🔐')} <b>𝗧𝘄𝗼-𝗙𝗮𝗰𝘁𝗼𝗿 𝗖𝗼𝗱𝗲 — 𝟮𝗙𝗔</b>\n\n{P('🔑')} <b>𝗖𝗼𝗱𝗲 :</b> <code>{code}</code>", call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=kb)
            bot.answer_callback_query(call.id, "✅ Code refreshed")
        except Exception:
            bot.answer_callback_query(call.id, "❌ Invalid key", show_alert=True)
        return

    if data == "del2fa":
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(call.message.chat.id, build_welcome_text(call.from_user.first_name), reply_markup=build_main_menu_keyboard(user_id), parse_mode="HTML")
        bot.answer_callback_query(call.id, "🗑 Deleted")
        return

    if data == "back_menu":
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(call.message.chat.id, build_welcome_text(call.from_user.first_name), reply_markup=build_main_menu_keyboard(user_id), parse_mode="HTML")
        return

    if data.startswith("wdm:"):
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        withdraw_enabled = get_config("withdraw_enabled")
        if withdraw_enabled != "1":
            bot.answer_callback_query(call.id)
            bot.send_message(call.message.chat.id, f"{P('❌')} <b>𝐖𝐢𝐭𝐡𝐝𝐫𝐚𝐰 এখন 𝐎𝐅𝐅 রয়েছে {P('🤮')} </b>\n\n{P('⏳')} আমাদের 𝐒𝐮𝐩𝐩𝐨𝐫𝐭 𝐂𝐡𝐚𝐧𝐧𝐞𝐥 {P('🦓')} 𝐅𝐨𝐥𝐥𝐨𝐰 করুন এবং যখন 𝐖𝐢𝐭𝐡𝐝𝐫𝐚𝐰 {P('🎀')} হবে তখন 𝐖𝐢𝐭𝐡𝐝𝐫𝐚𝐰 করে নিবেন {P('🍏')}", parse_mode="HTML", reply_markup=build_main_menu_keyboard(user_id))
            return
        method_key = data.split(":", 1)[1].strip().lower()
        method_map = {"bkash": "Bkash", "nagad": "Nagad", "binance": "Binance", "rocket": "Rocket"}
        if method_key not in method_map:
            return
        bal = get_user_balance(user_id)
        with db_lock:
            cur.execute("SELECT 1 FROM withdraw_requests wr JOIN users u ON wr.user_id = u.id WHERE u.telegram_id = ? AND wr.status = 'pending' LIMIT 1", (user_id,))
            has_pending = cur.fetchone() is not None
        if has_pending:
            bot.answer_callback_query(call.id, "⏳ You already have a pending withdraw.", show_alert=True)
            bot.send_message(call.message.chat.id, f"{P('⏳')} <b> 𝗬𝗼𝘂𝗿 𝗽𝗿𝗲𝘃𝗶𝗼𝘂𝘀 𝘄𝗶𝘁𝗵𝗱𝗿𝗮𝘄 𝗿𝗲𝗾𝘂𝗲𝘀𝘁 𝗶𝘀 𝘀𝘁𝗶𝗹𝗹 𝗽𝗲𝗻𝗱𝗶𝗻𝗴.</b>\n\n{P('🤮')} 𝗣𝗹𝗲𝗮𝘀𝗲 𝘄𝗮𝗶𝘁 𝗳𝗼𝗿 𝗔𝗱𝗺𝗶𝗻 𝗮𝗽𝗽𝗿𝗼𝘃𝗮𝗹/𝗿𝗲𝗷𝗲𝗰𝘁 𝗯𝗲𝗳𝗼𝗿𝗲 𝗿𝗲𝗾𝘂𝗲𝘀𝘁𝗶𝗻𝗴 𝗮𝗴𝗮𝗶𝗻.", parse_mode="HTML", reply_markup=build_main_menu_keyboard(user_id))
            return
        if bal < MIN_WITHDRAW:
            bot.answer_callback_query(call.id, "Withdraw not available.", show_alert=True)
            bot.send_message(call.message.chat.id, f"{P('❌')} 𝗬𝗼𝘂𝗿 𝘄𝗶𝘁𝗵𝗱𝗿𝗮𝘄 𝗯𝗮𝗹𝗮𝗻𝗰𝗲 𝗶𝘀 𝗹𝗼𝘄\n\n{P('1️⃣')}𝗠𝗶𝗻𝗶𝗺𝘂𝗺: <code>{format_amount(MIN_WITHDRAW)}$</code>\n{P('✅')} 𝗬𝗼𝘂𝗿 𝗕𝗮𝗹𝗮𝗻𝗰𝗲: <code>{format_amount(bal)}$</code>", parse_mode="HTML", reply_markup=build_main_menu_keyboard(user_id))
            return
        set_state(user_id, "wd_account", {"method": method_map[method_key]})
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, f"{P('✅')} 𝗦𝗲𝗻𝗱 𝗬𝗼𝘂𝗿 <b>{method_map[method_key]}</b> {P('🥵')} 𝗻𝘂𝗺𝗯𝗲𝗿 / 𝗜𝗗:", parse_mode="HTML")
        return

    if data == "wd_confirm":
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        st = get_state(user_id)
        if st["state"] != "wd_confirm":
            bot.answer_callback_query(call.id, "Nothing to confirm.", show_alert=True)
            return
        method = st["data"].get("method", "")
        account = st["data"].get("account", "")
        amount = float(st["data"].get("amount") or 0)

        with db_lock:
            cur.execute("SELECT id, balance FROM users WHERE telegram_id = ?", (user_id,))
            row = cur.fetchone()
            if not row:
                bot.answer_callback_query(call.id, "User not found.", show_alert=True)
                clear_state(user_id)
                return
            db_user_id, current_balance = row
            if current_balance < amount:
                bot.answer_callback_query(call.id, "Insufficient balance.", show_alert=True)
                clear_state(user_id)
                return
            cur.execute("UPDATE users SET balance = balance - ? WHERE telegram_id = ?", (amount, user_id))
            details = f"Method: {method}\nAccount: {account}"
            now = datetime.utcnow().isoformat()
            cur.execute(
                """
                INSERT INTO withdraw_requests
                (user_id, amount, details, created_at, status)
                VALUES (?,?,?,?,?)
                """,
                (db_user_id, amount, details, now, "pending"),
            )
            conn.commit()

        snapshot_user_to_file(user_id)

        for oid in OWNER_IDS:
            try:
                method_icons = {
                    "bkash": f"{P('🏦')} BKASH",
                    "nagad": f"{P('👿')} NAGAD",
                    "rocket": f"{P('🌭')} ROCKET",
                    "binance": f"{P('🤑')} BINANCE",
                }
                method_text = method_icons.get(str(method).strip().lower(), method)
                bot.send_message(
                    oid,
                    "💸 <b>New Withdraw Request</b>\n\n"
                    f"👤 User ID: <code>{user_id}</code>\n"
                    f"Username: @{call.from_user.username or 'N/A'}\n\n"
                    f"💳 Method: <b>{method_text}</b>\n"
                    f"🆔 Account/ID: <code>{account}</code>\n"
                    f"💵 Amount: <code>{format_amount(float(amount) * 125)} TK</code>",
                    parse_mode="HTML"
                )
            except Exception as e:
                print(e)
            except Exception:
                pass
        bot.answer_callback_query(call.id, "Submitted!")
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(call.message.chat.id, f"{P('✅')} <b>𝐘𝐨𝐮𝐫 𝐰𝐢𝐭𝐡𝐝𝐫𝐚𝐰 𝐫𝐞𝐪𝐮𝐞𝐬𝐭 𝐡𝐚𝐬 𝐛𝐞𝐞𝐧 𝐬𝐮𝐛𝐦𝐢𝐭𝐭𝐞𝐝 𝐬𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥{P('✅')} </b>\n{P('🤮')} 𝐀𝐝𝐦𝐢𝐧 𝐰𝐢𝐥𝐥 𝐫𝐞𝐯𝐢𝐞𝐰 𝐢𝐭 𝐬𝐨𝐨𝐧..", parse_mode="HTML", reply_markup=build_main_menu_keyboard(user_id))
        clear_state(user_id)
        return

    if data == "wd_cancel":
        clear_state(user_id)
        bot.answer_callback_query(call.id, "Cancelled.")
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(call.message.chat.id, f"{P('❌')} 𝗪𝗶𝘁𝗵𝗱𝗿𝗮𝘄 𝗰𝗮𝗻𝗰𝗲𝗹𝗹𝗲𝗱.", parse_mode="HTML", reply_markup=build_main_menu_keyboard(user_id))
        return

    if data.startswith("batch_"):
        batch_id = int(data.split("_", 1)[1])
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        last_change_num_time[user_id] = time.time()
        handle_get_numbers_for_batch(call, batch_id)
        return

    if data.startswith("chgnum_"):
        user_id = call.from_user.id
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        now = time.time()
        if user_id in last_change_num_time:
            time_passed = now - last_change_num_time[user_id]
            if time_passed < 7:
                wait_time = max(1, int(7 - time_passed))
                bot.answer_callback_query(call.id, f"⏳ 𝐏𝐥𝐞𝐚𝐬𝐞 𝐰𝐚𝐢𝐭 {wait_time}s 𝐬 𝐁𝐞𝐟𝐨𝐫𝐞 𝐂𝐡𝐚𝐧𝐠𝐢𝐧𝐠 𝐍𝐮𝐦𝐛𝐞𝐫𝐬 𝐀𝐠𝐚𝐢𝐧•", show_alert=True)
                return
        last_change_num_time[user_id] = now
        batch_id = int(data.split("_", 1)[1])
        handle_get_numbers_for_batch(call, batch_id)
        return

    if data == "changecountry":
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        bot.answer_callback_query(call.id)
        show_get_numbers_menu(call.message.chat.id, user_id, message_to_edit=call.message)
        return

    if data == "withdraw_requests":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        else:
            bot.answer_callback_query(call.id)
            handle_withdraw_requests(call)
        return

    if data.startswith("wdc_") or data.startswith("wdr_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        if data.startswith("wdc_"):
            req_id = int(data.split("_", 1)[1])
            handle_withdraw_confirm(call, req_id)
        else:
            req_id = int(data.split("_", 1)[1])
            handle_withdraw_reject(call, req_id)
        return

    if data == "addnums":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        handle_add_numbers_start(call)
        return

    if data == "manage_categories":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        handle_manage_categories(call)
        return

    if data == "add_category":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        handle_add_category_start(call)
        return

    if data.startswith("delcat_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        cat_id = int(data.split("_", 1)[1])
        delete_category(call, cat_id)
        return

    if data == "managenums":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        handle_manage_numbers(call)
        return

    if data.startswith("delbatch_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        batch_id = int(data.split("_", 1)[1])
        ask_confirm_delete_batch(call, batch_id)
        return

    if data.startswith("togglebatch_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        batch_id = int(data.split("_", 1)[1])
        toggle_batch_status(call, batch_id)
        return

    if data.startswith("confirmdel_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        batch_id = int(data.split("_", 1)[1])
        confirm_delete_batch(call, batch_id)
        return

    if data.startswith("cancel_del_"):
        bot.answer_callback_query(call.id, "Cancelled.")
        try:
            bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
        except Exception:
            pass
        return

    if data == "broadcast":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        handle_broadcast_start(call)
        return

    if data == "add_admin":
        if not is_owner(user_id):
            bot.answer_callback_query(call.id, "Owner only.", show_alert=True)
            return
        handle_add_admin_start(call)
        return

    if data == "remove_admin":
        if not is_owner(user_id):
            bot.answer_callback_query(call.id, "Owner only.", show_alert=True)
            return
        handle_remove_admin_start(call)
        return

    if data.startswith("selrm_"):
        if not is_owner(user_id):
            bot.answer_callback_query(call.id, "Owner only.", show_alert=True)
            return
        admin_id = int(data.split("_", 1)[1])
        ask_confirm_remove_admin(call, admin_id)
        return

    if data.startswith("confirmrm_"):
        if not is_owner(user_id):
            bot.answer_callback_query(call.id, "Owner only.", show_alert=True)
            return
        admin_id = int(data.split("_", 1)[1])
        confirm_remove_admin(call, admin_id)
        return

    if data.startswith("cancelrm_"):
        cancel_remove_admin(call)
        return

    if data == "admin_list":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        handle_admin_list(call)
        return

    if data == "brd_skip":
        bot.answer_callback_query(call.id, "Skipped.")
        bot.edit_message_text("✅ New category added without broadcast.", call.message.chat.id, call.message.message_id)
        return

    if data.startswith("getnums_"):
        batch_id = int(data.split("_", 1)[1])
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        handle_get_numbers_for_batch(call, batch_id)
        return

    if data.startswith("brd_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        batch_id = int(data.split("_", 1)[1])
        bot.answer_callback_query(call.id, "Starting broadcast...")
        threading.Thread(target=broadcast_new_stock, args=(batch_id, call.message.chat.id, call.message.message_id), daemon=True).start()
        return

    if data == "admin_settings":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        handle_admin_settings(call)
        return

    if data.startswith("edit_set_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        key = data.split("_", 2)[2]
        handle_edit_setting(call, key)
        return

    if data == "manage_channels":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        handle_manage_channels(call)
        return

    if data == "add_channel":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        handle_add_channel(call)
        return

    if data.startswith("del_ch_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        db_id = int(data.split("_", 2)[2])
        handle_del_channel(call, db_id)
        return

    if data == "admin_panel_back":
        bot.answer_callback_query(call.id)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        send_admin_panel(call.message.chat.id, user_id)
        return

    if data.startswith("selcat_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
            return
        handle_add_numbers_select_category(call)
        return

    if data.startswith("cat_"):
        if is_user_banned(user_id):
            bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
            return
        handle_select_category(call)
        return

    bot.answer_callback_query(call.id, "Unknown action.")

# ================================================================
# USER MANAGEMENT (Admin)
# ================================================================
def admin_user_mgmt_show(chat_id: int, msg_id: int, target_id: int):
    if is_user_banned(target_id):
        ban_status = "🚫 Banned"
        ban_btn = InlineKeyboardButton("✅ Unban User", callback_data=f"unban_user_{target_id}", api_kwargs={"style": "success"})
    else:
        ban_status = "✅ Active"
        ban_btn = InlineKeyboardButton("🚫 Ban User", callback_data=f"ban_user_{target_id}", api_kwargs={"style": "danger"})

    stats = get_user_activity_stats(target_id)
    try:
        chat = bot.get_chat(target_id)
        name = html.escape(chat.first_name or "User")
        username = chat.username
    except Exception:
        name = "Unknown"
        username = None

    text = (
        f"{P('👤')} <b>User Activity</b>\n\n"
        f"{P('🆔')} ID: <code>{target_id}</code>\n"
        f"Name: {name}\n"
        f"Username: @{username or 'N/A'}\n"
        f"Status: {ban_status}\n\n"
        f"{P('📊')} <b>Statistics</b>\n"
        f"• Today OTP: <code>{stats['today_otp']}</code>\n"
        f"• Lifetime OTP: <code>{stats['lifetime_otp']}</code>\n"
        f"• Balance: <code>{format_amount(stats['balance'])}$</code>\n"
        f"• Referrals: <code>{stats['ref_count']}</code>\n"
    )

    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("➕ Add Balance", callback_data=f"add_bal_{target_id}", api_kwargs={"style": "success"}),
        InlineKeyboardButton("➖ Deduct Balance", callback_data=f"deduct_bal_{target_id}", api_kwargs={"style": "danger"}),
    )
    kb.row(ban_btn)
    kb.row(InlineKeyboardButton("⬅️ Back to Admin Panel", callback_data="admin_panel_back", api_kwargs={"style": "primary"}))

    if msg_id:
        try:
            bot.edit_message_text(text, chat_id, msg_id, parse_mode="HTML", reply_markup=kb)
        except Exception:
            bot.send_message(chat_id, text, parse_mode="HTML", reply_markup=kb)
    else:
        bot.send_message(chat_id, text, parse_mode="HTML", reply_markup=kb)

# ================================================================
# GET NUMBERS MENU
# ================================================================
def show_get_numbers_menu(chat_id: int, user_tg_id: int, message_to_edit=None):
    if is_user_banned(user_tg_id):
        bot.send_message(chat_id, "🚫 You are banned.")
        return
    if not is_member_all_channels(user_tg_id):
        text = "❌ Please join all channels first, then tap <b>Verify</b>."
        if message_to_edit:
            bot.edit_message_text(text, chat_id, message_to_edit.message_id, reply_markup=build_join_keyboard())
        else:
            bot.send_message(chat_id, text, reply_markup=build_join_keyboard())
        return

    rows = get_categories_cached()
    if not rows:
        with db_lock:
            cur.execute("SELECT b.id, b.country, b.flag, b.short_name FROM batches b JOIN numbers n ON n.batch_id = b.id AND n.is_used = 0 WHERE b.is_deleted = 0 AND (b.is_enabled = 1 OR b.is_enabled IS NULL) GROUP BY b.id, b.country, b.flag, b.short_name ORDER BY b.country ASC, b.short_name ASC")
            legacy_rows = cur.fetchall()
        if not legacy_rows:
            text = f"{P('😕')} <b>No services available right now.</b>"
            if message_to_edit:
                bot.edit_message_text(text, chat_id, message_to_edit.message_id)
            else:
                bot.send_message(chat_id, text)
            return
        kb = InlineKeyboardMarkup()
        for b_id, country, flag, short in legacy_rows:
            emoji_char, emoji_id = parse_flag(flag)
            api_kwargs = {"style": "primary"}
            if emoji_id:
                api_kwargs["icon_custom_emoji_id"] = emoji_id
                label = f"{short} | {country}".strip()
    else:
        kb = InlineKeyboardMarkup()
        row_btns = []

        for cat_id, name, emoji in rows:
            api_kwargs = {"style": "primary"}
            label = name

            if emoji:
                if emoji.isdigit() and len(emoji) > 10:
                    api_kwargs["icon_custom_emoji_id"] = emoji
                else:
                    emoji_char, emoji_id = parse_flag(emoji)
                    if emoji_id:
                        api_kwargs["icon_custom_emoji_id"] = emoji_id
                        label = name
                    else:
                        label = f"{emoji_char} {name}".strip()

            row_btns.append(
                InlineKeyboardButton(
                    label,
                    callback_data=f"cat_{cat_id}",
                    api_kwargs=api_kwargs
                )
            )

            if len(row_btns) == 2:
                kb.row(*row_btns)
                row_btns = []

        if row_btns:
            kb.row(*row_btns)

    text = f"{P('🐎')} <b> 𝐒𝐞𝐥𝐞𝐜𝐭 𝐏𝐥𝐚𝐭𝐟𝐨𝐫𝐦 {P('🌿')} </b>"

    if message_to_edit:
        bot.edit_message_text(
            text,
            chat_id,
            message_to_edit.message_id,
            reply_markup=kb
        )
    else:
        bot.send_message(
            chat_id,
            text,
            reply_markup=kb
        )

def handle_select_category(call):
    cat_id = int(call.data.split("_", 1)[1])
    user_tg_id = call.from_user.id
    chat_id = call.message.chat.id
    with db_lock:
        cur.execute("SELECT name, emoji FROM categories WHERE id = ?", (cat_id,))
        row = cur.fetchone()
        if not row:
            bot.answer_callback_query(call.id, "Category not found.")
            return
        cat_name, cat_emoji = row
        countries = get_batch_countries_cached(cat_id)
    kb = InlineKeyboardMarkup()
    row_btns = []
    for i, (b_id, country, flag, avail) in enumerate(countries):
        emoji_char, emoji_id = parse_flag(flag)
        api_kwargs = {"style": "primary"}
        if emoji_id:
            api_kwargs["icon_custom_emoji_id"] = emoji_id
            label = f"{country}".strip()
        else:
            label = f"{emoji_char} {country}".strip()
        row_btns.append(InlineKeyboardButton(label, callback_data=f"batch_{b_id}", api_kwargs=api_kwargs))
        if len(row_btns) == 2:
            kb.row(*row_btns)
            row_btns = []
    if row_btns:
        kb.row(*row_btns)
    kb.row(InlineKeyboardButton("⬅ 𝐁𝐚𝐜𝐤 𝐓𝐨 𝐒𝐞𝐫𝐯𝐢𝐜𝐞 ", callback_data="changecountry", api_kwargs={"style": "", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("⬅")}))
    text = f"{P(cat_emoji)} <b>𝐒𝐞𝐥𝐞𝐜𝐭 𝐂𝐨𝐮𝐧𝐭𝐫𝐲 𝐟𝐨𝐫 {cat_name} </b>" f"{P('🐷')}"
    bot.edit_message_text(text, chat_id, call.message.message_id, reply_markup=kb)

class CopyText:
    def __init__(self, text):
        self.text = text
    def to_dict(self):
        return {"text": self.text}

# ================================================================
# Helper: Get national number (without country code)
# ================================================================
def get_national_number(num: str) -> str:
    try:
        parsed = phonenumbers.parse(num, None)
        return str(parsed.national_number)
    except Exception:
        return num

def get_user_hide_country_code(tg_id: int) -> bool:
    with db_lock:
        cur.execute("SELECT hide_country_code FROM users WHERE telegram_id = ?", (tg_id,))
        row = cur.fetchone()
        return bool(row[0]) if row and row[0] is not None else False

# ================================================================
# OPTIMIZED NUMBER ASSIGNMENT – FAST PATH (with Processing)
# ================================================================
def handle_get_numbers_for_batch(call, batch_id: int):
    user_tg_id = call.from_user.id
    chat_id = call.message.chat.id

    if is_user_banned(user_tg_id):
        bot.answer_callback_query(call.id, "You are banned.", show_alert=True)
        return

    if not is_member_all_channels(user_tg_id):
        bot.answer_callback_query(call.id, "Please join required channels.", show_alert=True)
        return

    # --- Show processing indicator ---
    try:
        bot.edit_message_text(
    f"{P('⏳')} <b>𝐏𝐫𝐨𝐜𝐞𝐬𝐬𝐢𝐧𝐠.....</b>",
    chat_id,
    call.message.message_id,
    parse_mode="HTML"
)
    except Exception:
        pass
    time.sleep(0.1)  # brief delay for visual effect

    with db_lock:
        cur.execute("""
            SELECT b.country, b.flag, b.short_name, b.per_user, c.emoji
            FROM batches b
            LEFT JOIN categories c ON b.category_id = c.id
            WHERE b.id = ? AND b.is_deleted = 0
        """, (batch_id,))
        batch = cur.fetchone()
    if not batch:
        bot.send_message(chat_id, f"{P('❌')} 𝐓𝐡𝐢𝐬 𝐜𝐚𝐭𝐞𝐠𝐨𝐫𝐲 𝐢𝐬 𝐧𝐨𝐭 𝐚𝐯𝐚𝐢𝐥𝐚𝐛𝐥𝐞")
        return
    country, flag, short_name, per_user, cat_emoji = batch

    new_values = []
    old_ids = []
    try:
        with alloc_lock:
            alloc_conn.execute("BEGIN IMMEDIATE")

            old_rows = alloc_conn.execute(
                "SELECT id FROM numbers WHERE used_by = ? AND is_current = 1",
                (user_tg_id,)
            ).fetchall()
            old_ids = [row[0] for row in old_rows]

            new_rows = alloc_conn.execute(
                "SELECT id, value FROM numbers WHERE batch_id = ? AND is_used = 0 LIMIT ?",
                (batch_id, per_user)
            ).fetchall()
            if not new_rows:
                alloc_conn.execute("ROLLBACK")
                bot.send_message(chat_id, "No numbers left in this category.")
                return

            new_ids = [row[0] for row in new_rows]
            new_values = [row[1] for row in new_rows]

            now = datetime.utcnow().isoformat(timespec='microseconds')
            placeholders = ','.join('?' for _ in new_ids)
            alloc_conn.execute(
                f"UPDATE numbers SET is_used = 1, used_by = ?, used_at = ?, is_current = 1 WHERE id IN ({placeholders})",
                (user_tg_id, now) + tuple(new_ids)
            )

            if old_ids:
                placeholders_old = ','.join('?' for _ in old_ids)
                alloc_conn.execute(
                    f"UPDATE numbers SET is_current = 0 WHERE id IN ({placeholders_old})",
                    tuple(old_ids)
                )

            alloc_conn.commit()
    except Exception as e:
        alloc_conn.rollback()
        bot.send_message(chat_id, "Error allocating number. Please try again.")
        return

    hide_cc = False
    if get_config("without_country_code_enabled") == "1":
        hide_cc = get_user_hide_country_code(user_tg_id)

    text_msg = f"{P('🌍')} 𝐂𝐨𝐮𝐧𝐭𝐫𝐲 <b>{country} </b> {flag or ''} {P(cat_emoji)}\n{P('⏳')} <b> 𝐖𝐚𝐢𝐭𝐢𝐧𝐠 𝐟𝐨𝐫 𝐎𝐓𝐏 {P('3️⃣')}</b>\n"

    kb = InlineKeyboardMarkup()
    btn_icon_id = PREMIUM_EMOJIS.get("📞")
    if cat_emoji:
        if cat_emoji.isdigit() and len(cat_emoji) > 10:
            btn_icon_id = cat_emoji
        else:
            emo_char, emo_id = parse_flag(cat_emoji)
            if emo_id:
                btn_icon_id = emo_id

    for val in new_values:
        display_val = val if not hide_cc else get_national_number(val)
        kb.add(InlineKeyboardButton(
            text=display_val,
            copy_text=CopyText(display_val),
            api_kwargs={"style": "", "icon_custom_emoji_id": btn_icon_id}
        ))

    kb.row(InlineKeyboardButton("𝘾𝙃𝘼𝙉𝙂𝙀 𝙉𝙐𝙈𝘽𝙀𝙍 ", callback_data=f"chgnum_{batch_id}", api_kwargs={"style": "success", "icon_custom_emoji_id": "5897514680418571853"}))
    kb.row(InlineKeyboardButton("𝘾𝙃𝘼𝙉𝙂𝙀 𝘾𝙊𝙐𝙉𝙏𝙔 ", callback_data="changecountry", api_kwargs={"style": "primary", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("🌍")}))

    if get_config("without_country_code_enabled") == "1":
        # FIXED: toggle label based on current hide state
        toggle_label = "🔢 𝐒𝐡𝐨𝐰 𝐂𝐨𝐮𝐧𝐭𝐫𝐲 𝐂𝐨𝐝𝐞" if hide_cc else "🔢 𝐃𝐞𝐥𝐞𝐭𝐞 𝐂𝐨𝐮𝐧𝐭𝐫𝐲 𝐂𝐨𝐝𝐞"
        button_style = "primary" if hide_cc else "danger"
        kb.row(InlineKeyboardButton(toggle_label, callback_data="toggle_user_cc", api_kwargs={"style": button_style}))
    if OTP_GROUP_LINK:
        kb.row(InlineKeyboardButton("𝙊𝙏𝙋 𝙂𝙍𝙊𝙐𝙋", url=OTP_GROUP_LINK, api_kwargs={"style": "", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("🔔")}))

    with db_lock:
        cur.execute("SELECT last_num_msg_id FROM users WHERE telegram_id = ?", (user_tg_id,))
        row = cur.fetchone()
        old_msg_id = row[0] if row else 0
    if old_msg_id and old_msg_id != call.message.message_id:
        try:
            bot.delete_message(chat_id, old_msg_id)
        except Exception:
            pass

    try:
        sent_msg = bot.edit_message_text(text_msg, chat_id, call.message.message_id, reply_markup=kb)
    except Exception:
        sent_msg = bot.send_message(chat_id, text_msg, reply_markup=kb)

    if sent_msg:
        with db_lock:
            cur.execute("UPDATE users SET last_num_msg_id = ? WHERE telegram_id = ?", (sent_msg.message_id, user_tg_id))
            conn.commit()
    
    def _check_batch_empty():
        bg_conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)
        bg_conn.execute("PRAGMA journal_mode=WAL")
        bg_conn.execute("PRAGMA synchronous=NORMAL")
        bg_conn.execute("PRAGMA cache_size=-64000")
        bg_cur = bg_conn.cursor()
        try:
            bg_cur.execute("SELECT COUNT(*) FROM numbers WHERE batch_id = ? AND is_used = 0", (batch_id,))
            if bg_cur.fetchone()[0] == 0:
                bg_cur.execute("UPDATE batches SET is_deleted = 1 WHERE id = ?", (batch_id,))
                bg_conn.commit()
                _hcache_invalidate()
        except Exception:
            pass
        finally:
            bg_conn.close()

    threading.Thread(target=_check_batch_empty, daemon=True).start()

# ================================================================
# ADMIN PANEL
# ================================================================
def send_admin_panel(chat_id: int, user_id: int):
    if not is_admin(user_id):
        bot.send_message(chat_id, "❌ You are not allowed to access the admin panel.")
        return

    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("➕ Add Numbers", callback_data="addnums", api_kwargs={"style": "success"}),
        InlineKeyboardButton("📂 Manage Numbers", callback_data="managenums", api_kwargs={"style": "primary"}),
    )
    kb.row(
        InlineKeyboardButton("📁 Manage Categories", callback_data="manage_categories", api_kwargs={"style": "primary"}),
        InlineKeyboardButton("💸 Withdraw Requests", callback_data="withdraw_requests", api_kwargs={"style": "primary"}),
    )
    kb.row(
        InlineKeyboardButton("📣 Broadcast", callback_data="broadcast", api_kwargs={"style": "primary"}),
        InlineKeyboardButton("👤 Admin List", callback_data="admin_list", api_kwargs={"style": "primary"}),
    )
    kb.row(
        InlineKeyboardButton("⚙️ Settings", callback_data="admin_settings", api_kwargs={"style": "primary"}),
        InlineKeyboardButton("📢 Req. Channels", callback_data="manage_channels", api_kwargs={"style": "primary"}),
    )
    withdraw_status = get_config("withdraw_enabled")
    wd_text = "👺 Withdraw ON" if withdraw_status == "1" else "🖕 Withdraw OFF"

    kb.row(
        InlineKeyboardButton(
            "👥 𝐔𝐬𝐞𝐫 𝐌𝐠𝐦𝐭",
            callback_data="admin_user_mgmt",
            api_kwargs={"style": "primary"},
        ),
        InlineKeyboardButton(
            wd_text,
            callback_data="toggle_withdraw",
            api_kwargs={"style": "primary"},
        ),
    )

    without_cc_status = get_config("without_country_code_enabled")
    without_cc_text = "👺 Without CC: ON" if without_cc_status == "1" else "🖕 Without CC: OFF"
    kb.row(
        InlineKeyboardButton(
            without_cc_text,
            callback_data="toggle_without_cc",
            api_kwargs={"style": "primary"},
        ),
        InlineKeyboardButton(
                "🏆 Reset Leaderboard",
                callback_data="reset_leaderboard",
                api_kwargs={"style": "primary"},
        )
    )

    if is_owner(user_id):
        kb.row(
            InlineKeyboardButton(
                "👮 Add Admin",
                callback_data="add_admin",
                api_kwargs={"style": "success"},
            ),
            InlineKeyboardButton(
                "🚫 Remove Admin",
                callback_data="remove_admin",
                api_kwargs={"style": "danger"},
            ),
        )
        

    with db_lock:
        cur.execute("SELECT COUNT(*) FROM users")
        total_users = cur.fetchone()[0]

    bot.send_message(chat_id, f"🛠 <b>Admin Panel</b> [Total Users: {total_users}]", reply_markup=kb)

def handle_admin_list(call):
    admin_id = call.from_user.id
    if not is_admin(admin_id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    with db_lock:
        cur.execute("SELECT telegram_id, role FROM admins WHERE role = 'admin' ORDER BY telegram_id ASC")
        rows = cur.fetchall()
    if not rows:
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "There are no admins (only owners).")
        return
    lines = []
    for tg_id, role in rows:
        try:
            chat = bot.get_chat(tg_id)
            uname = f"@{chat.username}" if chat.username else (chat.first_name or "User")
        except Exception:
            uname = "Unknown"
        lines.append(f"<code>{tg_id}</code> | {uname} | <b>{role}</b>")
    text = "👤 <b>Admin List</b>\n\n" + "\n".join(lines)
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, text)

# ================================================================
# SETTINGS MANAGEMENT
# ================================================================
def handle_admin_settings(call):
    admin_id = call.from_user.id
    if not is_admin(admin_id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    configs = {
        "ref_amount": "Referral Amount ($)",
        "min_withdraw": "Min Withdraw ($)",
        "leaderboard_limit": "Leaderboard Top Users",
        "leaderboard_reset_days": "Leaderboard Reset Days",
        "support_username": "Support Username",
        "payment_proof_group_id": "Payment Proof Group ID",
        "payment_proof_button_link": "Payment Proof Button Link",
    }
    kb = InlineKeyboardMarkup()
    lines = ["⚙️ <b>Bot Settings</b>\n"]
    for key, label in configs.items():
        curr_val = get_config(key)
        display_val = curr_val if curr_val else "<i>Not Set</i>"
        lines.append(f"• {label}: {display_val}")
        kb.row(InlineKeyboardButton(f"Edit {label}", callback_data=f"edit_set_{key}", api_kwargs={"style": "primary"}))
    bot.answer_callback_query(call.id)
    bot.edit_message_text("\n".join(lines) + "\n\nTap a button to modify a setting:", call.message.chat.id, call.message.message_id, reply_markup=kb)

def handle_edit_setting(call, key):
    admin_id = call.from_user.id
    if not is_admin(admin_id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    set_state(admin_id, "edit_setting", {"key": key})
    bot.answer_callback_query(call.id)
    bot.edit_message_text(f"📝 <b>Editing Setting:</b> <code>{key}</code>\n\nCurrent value: <code>{get_config(key)}</code>\n\nSend the new value below:", call.message.chat.id, call.message.message_id, reply_markup=InlineKeyboardMarkup().row(InlineKeyboardButton("❌ Cancel", callback_data="admin_settings", api_kwargs={"style": "danger"})))

# ================================================================
# CHANNEL MANAGEMENT
# ================================================================
def handle_manage_channels(call):
    admin_id = call.from_user.id
    if not is_admin(admin_id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    with db_lock:
        cur.execute("SELECT id, channel_id, button_text FROM required_channels")
        rows = cur.fetchall()
    kb = InlineKeyboardMarkup()
    text = "📢 <b>Required Channels</b>\n\n"
    if not rows:
        text += "No required channels configured."
    else:
        for db_id, ch_id, btn_text in rows:
            text += f"• <code>{ch_id}</code> | {btn_text}\n"
            kb.row(InlineKeyboardButton(f"❌ Delete {btn_text}", callback_data=f"del_ch_{db_id}", api_kwargs={"style": "danger"}))
    kb.row(InlineKeyboardButton("➕ Add New Channel", callback_data="add_channel", api_kwargs={"style": "success"}))
    kb.row(InlineKeyboardButton("⬅️ Back to Panel", callback_data="admin_panel_back", api_kwargs={"style": "primary"}))
    bot.answer_callback_query(call.id)
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=kb)

def handle_add_channel(call):
    admin_id = call.from_user.id
    if not is_admin(admin_id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    set_state(admin_id, "add_ch_id", {})
    bot.answer_callback_query(call.id)
    bot.edit_message_text("📢 <b>Adding New Channel</b>\n\nStep 1: Send the <b>Channel ID</b>.\nExample: <code>-1001234567890</code>", call.message.chat.id, call.message.message_id, reply_markup=InlineKeyboardMarkup().row(InlineKeyboardButton("❌ Cancel", callback_data="manage_channels", api_kwargs={"style": "danger"})))

def handle_del_channel(call, db_id):
    admin_id = call.from_user.id
    if not is_admin(admin_id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    with db_lock:
        cur.execute("DELETE FROM required_channels WHERE id = ?", (db_id,))
        conn.commit()
    bot.answer_callback_query(call.id, "Channel deleted!")
    handle_manage_channels(call)

# ================================================================
# CATEGORY MANAGEMENT
# ================================================================
def handle_manage_categories(call):
    admin_id = call.from_user.id
    if not is_admin(admin_id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    with db_lock:
        cur.execute("SELECT id, name, emoji FROM categories ORDER BY name ASC")
        rows = cur.fetchall()
    kb = InlineKeyboardMarkup()
    kb.row(InlineKeyboardButton("➕ Add Category", callback_data="add_category", api_kwargs={"style": "success"}))
    if not rows:
        text = "📁 <b>Category Management</b>\n\nNo categories found."
    else:
        lines = []
        for cid, name, emoji in rows:
            lines.append(f"• {emoji or ''} <b>{name}</b> (ID: {cid})")
            kb.row(InlineKeyboardButton(f"🗑 Delete {name}", callback_data=f"delcat_{cid}", api_kwargs={"style": "danger"}))
        text = "📁 <b>Category Management</b>\n\n" + "\n".join(lines)
    bot.answer_callback_query(call.id)
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=kb)

def handle_add_category_start(call):
    admin_id = call.from_user.id
    if not is_admin(admin_id):
        return
    set_state(admin_id, "add_cat_name", {})
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "➕ <b>Add Category</b>\n\nSend category name (e.g., 🔵 Facebook):")

def delete_category(call, cat_id):
    if not is_admin(call.from_user.id):
        return
    with db_lock:
        cur.execute("DELETE FROM categories WHERE id = ?", (cat_id,))
        conn.commit()
    bot.answer_callback_query(call.id, "Category deleted!")
    handle_manage_categories(call)

# ================================================================
# ADD NUMBERS
# ================================================================
def handle_add_numbers_start(call):
    user_id = call.from_user.id
    if not is_admin(user_id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    set_state(user_id, "addnum_numbers", {})
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "➕ <b>Add Numbers</b>\n\nStep 1: Send all numbers.\n• Plain text (one per line), or\n• Upload a .txt / .csv file (one per line)\n\nExample:\n<code>+8801XXXXXXXXX\n8801YYYYYYYYY\n+8801ZZZZZZZZZ</code>")

def process_add_numbers_input(user_id: int, chat_id: int, text_raw: str):
    lines = text_raw.splitlines()
    cleaned = []
    for line in lines:
        num = normalize_number(line)
        if num:
            cleaned.append(num)
    if not cleaned:
        bot.send_message(chat_id, "No valid numbers detected. Please send again.")
        return
    info = detect_country_from_number(cleaned[0])
    if not info:
        bot.send_message(chat_id, "Could not detect country.\nMake sure numbers are in international format like +880...")
        return
    c_code = info["country_code"]
    for num in cleaned[1:]:
        ni = detect_country_from_number(num)
        if not ni or ni["country_code"] != c_code:
            bot.send_message(chat_id, "All numbers in one batch must belong to the same country.")
            return
    data = {"numbers": cleaned, "country": info["country_name"], "flag": info["flag"]}
    with db_lock:
        cur.execute("SELECT id, name, emoji FROM categories ORDER BY name ASC")
        rows = cur.fetchall()
    if not rows:
        bot.send_message(chat_id, "❌ No categories found. Please create a category in Admin Panel first.")
        clear_state(user_id)
        return
    kb = InlineKeyboardMarkup()
    for cid, name, emoji in rows:
        btn_kwargs = {"style": "success"}
        btn_text = name
        if emoji:
            if emoji.isdigit() and len(emoji) > 10:
                btn_kwargs["icon_custom_emoji_id"] = emoji
            else:
                btn_text = f"{emoji} {name}"
        kb.row(InlineKeyboardButton(btn_text, callback_data=f"selcat_{cid}", api_kwargs=btn_kwargs))
    set_state(user_id, "addnum_category", data)
    bot.send_message(chat_id, f"Detected country: {info['flag'] or ''} <b>{info['country_name']}</b> (+{c_code})\nTotal Numbers: <b>{len(cleaned)}</b>\n\nStep 2: Select a category for these numbers.\n<i>(Optional: If you want to add a tag/marker next to the country name, like 'Bangladesh 2', type and send it now before clicking a category.)</i>", reply_markup=kb)

def handle_add_numbers_select_category(call):
    user_id = call.from_user.id
    st = get_state(user_id)
    if st["state"] != "addnum_category":
        bot.answer_callback_query(call.id, "Session expired.")
        return
    cat_id = int(call.data.split("_", 1)[1])
    data = st["data"]
    with db_lock:
        cur.execute("SELECT name, emoji FROM categories WHERE id = ?", (cat_id,))
        cat = cur.fetchone()
    if not cat:
        bot.answer_callback_query(call.id, "Category not found.")
        return
    data["category_id"] = cat_id
    data["short_name"] = cat[0]
    data["type_desc"] = f"{cat[1] or ''} {cat[0]}".strip()
    set_state(user_id, "addnum_per_user", data)
    bot.edit_message_text(f"Category: <b>{cat[1] or ''} {cat[0]}</b>\n\nStep 3: How many numbers per user? Send an integer. Example: <code>1</code>", call.message.chat.id, call.message.message_id)

def handle_manage_numbers(call):
    user_id = call.from_user.id
    if not is_admin(user_id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    with db_lock:
        cur.execute("SELECT b.id, b.country, b.flag, b.short_name, b.rate, b.created_at, (SELECT COUNT(*) FROM numbers n WHERE n.batch_id = b.id) as total, (SELECT COUNT(*) FROM numbers n WHERE n.batch_id = b.id AND n.is_used = 0) as available, c.name as cat_name, c.emoji as cat_emoji, COALESCE(b.is_enabled, 1) as is_enabled FROM batches b LEFT JOIN categories c ON b.category_id = c.id WHERE b.is_deleted = 0 ORDER BY b.created_at DESC LIMIT 10")
        rows = cur.fetchall()
    if not rows:
        bot.answer_callback_query(call.id)
        bot.edit_message_text("Manage Numbers\n\nNo active batches.", call.message.chat.id, call.message.message_id)
        return
    lines = []
    kb = InlineKeyboardMarkup()
    for b_id, country, flag, short, rate, created, total, avail, cat_name, cat_emoji, is_enabled in rows:
        created_short = (created or "").split("T")[0]
        cat_info = f"{cat_name or short}"
        status_txt = "ON" if is_enabled == 1 else "OFF"
        lines.append(f"ID {b_id} | {flag or ''} {country} | {status_txt} | Total: {total} | Avail: {avail}")
        toggle_label = f"OFF ID {b_id}" if is_enabled == 1 else f"ON ID {b_id}"
        toggle_style = "danger" if is_enabled == 1 else "success"
        kb.row(
            InlineKeyboardButton(toggle_label, callback_data=f"togglebatch_{b_id}", api_kwargs={"style": toggle_style}),
            InlineKeyboardButton(f"Delete ID {b_id}", callback_data=f"delbatch_{b_id}", api_kwargs={"style": "danger"})
        )
    bot.answer_callback_query(call.id)
    msg_text = "Manage Numbers\n\n" + "\n\n".join(lines)
    bot.edit_message_text(msg_text, call.message.chat.id, call.message.message_id, reply_markup=kb)

def toggle_batch_status(call, batch_id: int):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    with db_lock:
        cur.execute("SELECT is_enabled, country FROM batches WHERE id = ? AND is_deleted = 0", (batch_id,))
        row = cur.fetchone()
        if not row:
            bot.answer_callback_query(call.id, "Batch not found.", show_alert=True)
            return
        current, country = row
        if current is None:
            current = 1
        new_status = 0 if current == 1 else 1
        cur.execute("UPDATE batches SET is_enabled = ? WHERE id = ?", (new_status, batch_id))
        conn.commit()
    _hcache_invalidate()
    bot.answer_callback_query(call.id, f"Enabled ID {batch_id}" if new_status==1 else f"Disabled ID {batch_id}")
    handle_manage_numbers(call)

def ask_confirm_delete_batch(call, batch_id: int):
    with db_lock:
        cur.execute("SELECT country, flag, short_name FROM batches WHERE id = ? AND is_deleted = 0", (batch_id,))
        row = cur.fetchone()
    if not row:
        bot.answer_callback_query(call.id, "Batch not found.", show_alert=True)
        return
    country, flag, short = row
    kb = InlineKeyboardMarkup()
    kb.row(InlineKeyboardButton("✅ Confirm", callback_data=f"confirmdel_{batch_id}", api_kwargs={"style": "danger"}), InlineKeyboardButton("❌ Cancel", callback_data=f"cancel_del_{batch_id}", api_kwargs={"style": "primary"}))
    bot.answer_callback_query(call.id)
    bot.edit_message_text(f"⚠ <b>Confirm Delete</b>\n\nID: <code>{batch_id}</code>\n{flag or ''} <b>{country}</b> (<code>{short}</code>)\n\nAll numbers in this batch will be removed.", call.message.chat.id, call.message.message_id, reply_markup=kb)

def confirm_delete_batch(call, batch_id: int):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    with db_lock:
        cur.execute("DELETE FROM numbers WHERE batch_id = ?", (batch_id,))
        cur.execute("UPDATE batches SET is_deleted = 1 WHERE id = ?", (batch_id,))
        conn.commit()
    bot.answer_callback_query(call.id, "Deleted.")
    bot.edit_message_text("✅ Batch and its numbers deleted.", call.message.chat.id, call.message.message_id)

# ================================================================
# BROADCAST
# ================================================================
def handle_broadcast_start(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "Admin only.", show_alert=True)
        return
    set_state(call.from_user.id, "broadcast", {})
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "📣 <b>Broadcast</b>\n\nSend the message (text, photo, video, audio, etc.) you want to broadcast to all users.\n\nTo cancel, send /start.")

# ================================================================
# ADMIN ADD/REMOVE
# ================================================================
def handle_add_admin_start(call):
    if not is_owner(call.from_user.id):
        bot.answer_callback_query(call.id, "Owner only.", show_alert=True)
        return
    set_state(call.from_user.id, "add_admin", {})
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "👮 <b>Add Admin</b>\n\nSend the Telegram numeric ID of the user.\n\nTo cancel, send /start.")

def handle_remove_admin_start(call):
    if not is_owner(call.from_user.id):
        bot.answer_callback_query(call.id, "Owner only.", show_alert=True)
        return
    with db_lock:
        cur.execute("SELECT telegram_id, role FROM admins WHERE role != 'owner'")
        rows = cur.fetchall()
    if not rows:
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "There are no non-owner admins to remove.")
        return
    kb = InlineKeyboardMarkup()
    lines = []
    for admin_id, role in rows:
        try:
            chat = bot.get_chat(admin_id)
            name = chat.username or (chat.first_name or "User")
        except Exception:
            name = "Unknown"
        kb.row(InlineKeyboardButton(f"{name} ({admin_id})", callback_data=f"selrm_{admin_id}", api_kwargs={"style": "primary"}))
        lines.append(f"• <code>{admin_id}</code> - {name}")
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "🚫 <b>Remove Admin</b>\n\nSelect an admin:\n\n" + "\n".join(lines), reply_markup=kb)

def ask_confirm_remove_admin(call, admin_id: int):
    if not is_owner(call.from_user.id):
        bot.answer_callback_query(call.id, "Owner only.", show_alert=True)
        return
    try:
        chat = bot.get_chat(admin_id)
        name = chat.username or (chat.first_name or "User")
    except Exception:
        name = "Unknown"
    kb = InlineKeyboardMarkup()
    kb.row(InlineKeyboardButton("✅ Confirm", callback_data=f"confirmrm_{admin_id}", api_kwargs={"style": "danger"}), InlineKeyboardButton("❌ Cancel", callback_data=f"cancelrm_{admin_id}", api_kwargs={"style": "primary"}))
    bot.answer_callback_query(call.id)
    bot.edit_message_text(f"{P('⚠')} <b>Confirm Remove Admin</b>\n\nID: <code>{admin_id}</code>\nName: {name}", call.message.chat.id, call.message.message_id, reply_markup=kb)

def confirm_remove_admin(call, admin_id: int):
    if not is_owner(call.from_user.id):
        bot.answer_callback_query(call.id, "Owner only.", show_alert=True)
        return
    with db_lock:
        cur.execute("DELETE FROM admins WHERE telegram_id = ? AND role != 'owner'", (admin_id,))
        conn.commit()
    _invalidate_admin_cache(admin_id)
    bot.answer_callback_query(call.id, "Removed.")
    bot.edit_message_text(f"✅ Admin with ID <code>{admin_id}</code> removed (if existed).", call.message.chat.id, call.message.message_id)

def cancel_remove_admin(call):
    bot.answer_callback_query(call.id, "Cancelled.")
    try:
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
    except Exception:
        pass

# ================================================================
# WITHDRAW REQUESTS
# ================================================================
def _parse_withdraw_details(details: str) -> tuple[str, str]:
    method = ""
    account = ""
    if not details:
        return method, account
    for line in details.splitlines():
        line = line.strip()
        if line.lower().startswith("method:"):
            method = line.split(":", 1)[1].strip()
        elif line.lower().startswith("account:"):
            account = line.split(":", 1)[1].strip()
    return method, account

def handle_withdraw_requests(call):
    with db_lock:
        cur.execute("SELECT wr.id, wr.amount, wr.details, wr.created_at, u.telegram_id FROM withdraw_requests wr JOIN users u ON wr.user_id = u.id WHERE wr.status = 'pending' ORDER BY wr.created_at ASC LIMIT 10")
        rows = cur.fetchall()
    if not rows:
        bot.edit_message_text(f"{P('💸')} <b>Withdraw Requests</b>\n\nNo pending requests.", call.message.chat.id, call.message.message_id)
        return
    lines = []
    kb = InlineKeyboardMarkup()

    method_icons = {
        "bkash": "🏦",
        "nagad": "👿",
        "rocket": "🌭",
        "binance": "🤑",
    }

    for rid, amount, details, created, tg_id in rows:
        method, account = _parse_withdraw_details(details or "")
        created_short = (created or "").split("T")[0] if created else ""

        if method:
            icon = method_icons.get(method.lower(), "💳")
            method_display = f"{P(icon)} {method.upper()}"
        else:
            method_display = "N/A"

        lines.append(
            f"ID <code>{rid}</code> | User: <code>{tg_id}</code>\n"
            f"💳 Method: <b>{method_display}</b>\n"
            f"🆔 Account: <code>{account or 'N/A'}</code>\n"
            f"💵 Amount: <code>{format_amount(float(amount) * 125)} TK</code>\n"
            f"📅 {created_short}"
        )
        kb.row(
            InlineKeyboardButton(f"✅ Approve {rid}", callback_data=f"wdc_{rid}", api_kwargs={"style": "success"}),
            InlineKeyboardButton(f"❌ Reject {rid}", callback_data=f"wdr_{rid}", api_kwargs={"style": "danger"})
        )

    bot.edit_message_text(
        f"{P('💸')} <b>Pending Withdraw Requests</b>\n\n" + "\n\n".join(lines),
        call.message.chat.id,
        call.message.message_id,
        reply_markup=kb
    )

def handle_withdraw_confirm(call, req_id: int):
    with db_lock:
        cur.execute("SELECT wr.user_id, wr.amount, wr.status, u.telegram_id FROM withdraw_requests wr JOIN users u ON wr.user_id = u.id WHERE wr.id = ?", (req_id,))
        row = cur.fetchone()
        if not row:
            bot.answer_callback_query(call.id, "Request not found.", show_alert=True)
            return
        db_user_id, amount, status, user_tg_id = row
        amount = float(amount or 0.0)
        if status != "pending":
            bot.answer_callback_query(call.id, "Already processed.", show_alert=True)
            return
        cur.execute("UPDATE withdraw_requests SET status = 'approved' WHERE id = ?", (req_id,))
        conn.commit()
    snapshot_user_to_file(user_tg_id)
    bot.answer_callback_query(call.id, "Approved.")
    try:
        bot.send_message(user_tg_id, f"{P('✅')} <b>𝗬𝗼𝘂𝗿 𝘄𝗶𝘁𝗵𝗱𝗿𝗮𝘄 𝗿𝗲𝗾𝘂𝗲𝘀𝘁 𝗵𝗮𝘀 𝗯𝗲𝗲𝗻 𝗮𝗽𝗽𝗿𝗼𝘃𝗲𝗱 𝗰𝗵𝗲𝗰𝗸 𝘆𝗼𝘂𝗿 𝘄𝗮𝗹𝗹𝗲𝘁{P('✅')}</b>\n\n{P('💵')} 𝗔𝗺𝗼𝘂𝗻𝘁 : <code>{format_amount(amount)}$</code>")
    except Exception:
        pass

    proof_group_id = get_config("payment_proof_group_id")
    if proof_group_id:
        try:
            proof_group_id = int(proof_group_id)
            try:
                user_chat = bot.get_chat(user_tg_id)
                user_name = html.escape(user_chat.first_name or "User")
                user_username = user_chat.username
            except:
                user_name = "User"
                user_username = None

            with db_lock:
                cur.execute("SELECT details FROM withdraw_requests WHERE id = ?", (req_id,))
                details_row = cur.fetchone()
                details = details_row[0] if details_row else ""
            method, account = _parse_withdraw_details(details or "")
            method_icons = {
                "bkash": "🏦",
                "nagad": "👿",
                "rocket": "🌭",
                "binance": "🤑",
            }
            method_icon = method_icons.get(method.lower(), "💳") if method else "💳"
            method_display = f"{P(method_icon)} {method.upper()}" if method else "N/A"

            amount_bdt = amount * 125

            proof_text = (
                f"{P('💵')} <b>Payment Proof</b>\n\n"
                f"{P('📢')} <b>OTP Work TNE Update</b>\n"
                f"60.4K subscribers\n\n"
                f"{P('📌')} <b>Pinned Message</b>\n"
                f"instant window polygon network any...\n\n"
                f"{P('💳')} <b>Method:</b> {method_display}\n"
                f"{P('🆔')} <b>Address:</b> <code>{account or 'N/A'}</code>\n"
                f"{P('📅')} <b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                f"{P('✅')} <b>Payment status</b>\n"
                f"{P('🤖')} <b>Open Bot</b>"
            )

            button_link = get_config("payment_proof_button_link") or "https://t.me/Facebooknumber1bot?start=8042824468"
            proof_kb = InlineKeyboardMarkup()
            proof_kb.row(InlineKeyboardButton("🤖 Open Bot", url=button_link, api_kwargs={"style": "primary", "icon_custom_emoji_id": PREMIUM_EMOJIS.get("🤖")}))

            bot.send_message(proof_group_id, proof_text, parse_mode="HTML", reply_markup=proof_kb)
        except Exception as e:
            print(f"[ERROR] Failed to send payment proof: {e}")

    handle_withdraw_requests(call)

def handle_withdraw_reject(call, req_id: int):
    with db_lock:
        cur.execute("SELECT wr.user_id, wr.amount, wr.status, u.telegram_id FROM withdraw_requests wr JOIN users u ON wr.user_id = u.id WHERE wr.id = ?", (req_id,))
        row = cur.fetchone()
        if not row:
            bot.answer_callback_query(call.id, "Request not found.", show_alert=True)
            return
        db_user_id, amount, status, user_tg_id = row
        if status != "pending":
            bot.answer_callback_query(call.id, "Already processed.", show_alert=True)
            return
        cur.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (amount, db_user_id))
        cur.execute("UPDATE withdraw_requests SET status = 'rejected' WHERE id = ?", (req_id,))
        conn.commit()
    snapshot_user_to_file(user_tg_id)
    bot.answer_callback_query(call.id, "Rejected.")
    try:
        bot.send_message(user_tg_id, f"{P('❌')} <b>𝐘𝐨𝐮𝐫 𝐰𝐢𝐭𝐡𝐝𝐫𝐚𝐰 𝐫𝐞𝐪𝐮𝐞𝐬𝐭 𝐰𝐚𝐬 𝐫𝐞𝐣𝐞𝐜𝐭𝐞𝐝.</b>\n𝐘𝐨𝐮 𝐜𝐚𝐧 𝐫𝐞𝐪𝐮𝐞𝐬𝐭 𝐚𝐠𝐚𝐢𝐧 𝐥𝐚𝐭𝐞𝐫.")
    except Exception:
        pass
    handle_withdraw_requests(call)

# ================================================================
# OTP GROUP HANDLER (FAST DETECTION)
# ================================================================
def _process_otp_number(num: str, text: str, chat_id: int, message_id: int):
    with db_lock:
        cur.execute("SELECT is_banned FROM users WHERE telegram_id = (SELECT used_by FROM numbers WHERE value = ? ORDER BY used_at DESC LIMIT 1)", (num,))
        row = cur.fetchone()
        if row and row[0] == 1:
            return

    otp_code = extract_otp_from_text(text)
    if not otp_code:
        return

    local_cur = conn.cursor()
    with db_lock:
        local_cur.execute("SELECT 1 FROM otps WHERE number = ? AND otp_code = ?", (num, otp_code))
        if local_cur.fetchone():
            return
        local_cur.execute("SELECT used_by, batch_id FROM numbers WHERE value = ? AND is_used = 1 AND is_current = 1 ORDER BY used_at DESC, id DESC LIMIT 1", (num,))
        row = local_cur.fetchone()
        if not row:
            return
        user_tg_id, batch_id = row
        if not user_tg_id:
            return
        local_cur.execute("SELECT is_banned FROM users WHERE telegram_id = ?", (user_tg_id,))
        ban_row = local_cur.fetchone()
        if ban_row and ban_row[0] == 1:
            return

        local_cur.execute("SELECT b.rate, b.flag, c.emoji, b.short_name FROM batches b LEFT JOIN categories c ON b.category_id = c.id WHERE b.id = ?", (batch_id,))
        row2 = local_cur.fetchone()
        rate = float(row2[0]) if row2 and row2[0] is not None else 0.0
        flag = row2[1] if row2 and row2[1] else "☎️"
        cat_emoji = row2[2] if row2 and row2[2] else ""
        service_name = row2[3] if row2 and row2[3] else "Service"

        now = datetime.utcnow().isoformat()
        local_cur.execute("INSERT INTO otps (number, user_tg_id, content, otp_code, created_at) VALUES (?,?,?,?,?)", (num, user_tg_id, text, otp_code, now))
        local_cur.execute("UPDATE users SET balance = balance + ? WHERE telegram_id = ?", (rate, user_tg_id))
        conn.commit()

    snapshot_user_to_file(user_tg_id)

    country_info = detect_country_from_number(num) or {}
    region = country_info.get("region") or ""
    final_flag = country_info.get("flag") or flag

    formatted_text = f"{P('💎')} {region} {final_flag} [{service_name}] {P(cat_emoji)}\n{P('💎')} [<code>{num}</code>] {P('🎉')}\n{P('🚨')}  𝘼𝘿𝘿𝙀𝘿 <code>+${format_amount(rate)}</code>\n{P('🧔')} 𝘽𝘼𝙇𝘼𝙉𝘾𝙀 <code>${format_amount(get_user_balance(user_tg_id))}</code>"

    kb = InlineKeyboardMarkup()
    kb.row(InlineKeyboardButton(text=f"🙃 {otp_code}", copy_text=CopyText(str(otp_code)), api_kwargs={"style": "primary"}))

    try:
        bot.send_message(user_tg_id, formatted_text, reply_markup=kb, parse_mode="HTML")
    except Exception as e:
        print(f"[ERROR] Failed to notify user {user_tg_id}: {e}")

@bot.channel_post_handler(
    func=lambda m: OTP_INPUT_GROUP_IDS and (m.chat.id in OTP_INPUT_GROUP_IDS),
    content_types=["text", "photo", "document", "video"],
)
def handle_any_channel_post(message):
    handle_otp_group_message(message)

@bot.message_handler(
    func=lambda m: OTP_INPUT_GROUP_IDS and (m.chat.id in OTP_INPUT_GROUP_IDS),
    content_types=["text", "photo", "document", "video"],
)
def handle_otp_group_message(message):
    text = message.text or message.caption or ""
    if not text:
        return

    matches = re.findall(r"\+?\d{7,15}", text)
    processed = set()
    chat_id = message.chat.id
    message_id = message.message_id

    for raw in matches:
        num = normalize_number(raw)
        if not num or num in processed:
            continue
        processed.add(num)
        threading.Thread(target=_process_otp_number, args=(num, text, chat_id, message_id), daemon=True).start()

# ================================================================
# DOCUMENT HANDLER
# ================================================================
@bot.message_handler(func=lambda m: m.chat.type == "private", content_types=["document"])
def handle_private_document(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    st = get_state(user_id)
    if st["state"] == "broadcast":
        return all_text_handler(message)
    if st["state"] != "addnum_numbers":
        bot.send_message(chat_id, "To import numbers from a file, open Admin Panel → Add Numbers first.")
        return
    doc = message.document
    fname = (doc.file_name or "").lower()
    if not (fname.endswith(".txt") or fname.endswith(".csv")):
        bot.send_message(chat_id, "Upload a .txt or .csv file.")
        return
    try:
        file_info = bot.get_file(doc.file_id)
        downloaded = bot.download_file(file_info.file_path)
        try:
            content = downloaded.decode("utf-8")
        except UnicodeDecodeError:
            content = downloaded.decode("latin-1", errors="ignore")
    except Exception:
        bot.send_message(chat_id, "Failed to download/read the file. Try again.")
        return
    process_add_numbers_input(user_id, chat_id, content)

# ================================================================
# PRIVATE MESSAGES HANDLER (ALL STATES)
# ================================================================
@bot.message_handler(func=lambda m: m.chat.type == "private", content_types=["text", "photo", "audio", "video", "document", "voice", "animation", "sticker"])
def all_text_handler(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    text_raw = message.text or message.caption or ""
    text = text_raw.strip()

    st = get_state(user_id)
    state = st["state"]
    data = st["data"]

    if state == "admin_search_user":
        try:
            target_id = int(text)
        except Exception:
            bot.send_message(chat_id, "Invalid User ID. Send a numeric ID.")
            return
        clear_state(user_id)
        admin_user_mgmt_show(chat_id, None, target_id)
        return

    if state == "admin_add_balance":
        try:
            amount = float(text)
            if amount <= 0:
                raise ValueError
        except Exception:
            bot.send_message(chat_id, "Send a positive number. Example: `1.5`")
            return
        target_id = data.get("target")
        if not target_id:
            clear_state(user_id)
            return
        with db_lock:
            cur.execute("UPDATE users SET balance = balance + ? WHERE telegram_id = ?", (amount, target_id))
            conn.commit()
        snapshot_user_to_file(target_id)
        try:
            bot.send_message(target_id, f"{P('🤖')} <b>𝐂𝐨𝐧𝐠𝐫𝐚𝐭𝐮𝐥𝐚𝐭𝐢𝐨𝐧𝐬</b>{P('🏧')}\n\n {P('3️⃣')} 𝐑𝐞𝐜𝐞𝐢𝐯𝐞𝐝 <code>{format_amount(amount)}$</code> 𝐆𝐢𝐟𝐭 𝐅𝐫𝐨𝐦 {P('🤖')} 𝐎𝐧𝐰𝐞𝐫 𝐄𝐧𝐣𝐨𝐲 𝐲𝐨𝐮𝐫 𝐠𝐢𝐟𝐭 {P('🚾')} \n\n{P('🆕')} 𝐍𝐞𝐰 𝐛𝐚𝐥𝐚𝐧𝐜𝐞 {P('➡️')} <code>{format_amount(get_user_balance(target_id))}$</code>{P('🚹')} ", parse_mode="HTML")
        except Exception:
            pass
        bot.send_message(chat_id, f"{P('🚾')} 𝐆𝐢𝐟𝐭 𝐬𝐞𝐧𝐝 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥 {P('🏧')}\n\n{P('3️⃣')} 𝐀𝐦𝐨𝐮𝐧𝐭 {P('➡️')} {format_amount(amount)}$ {P('5️⃣')}\n{P('🆔')} 𝐔𝐬𝐞𝐫 𝐈𝐃 {target_id} {P('🚾')}")
        clear_state(user_id)
        admin_user_mgmt_show(chat_id, None, target_id)
        return

    if state == "admin_deduct_balance":
        try:
            amount = float(text)
            if amount <= 0:
                raise ValueError
        except Exception:
            bot.send_message(chat_id, "Send a positive number. Example: `0.5`")
            return
        target_id = data.get("target")
        if not target_id:
            clear_state(user_id)
            return
        with db_lock:
            cur.execute("SELECT balance FROM users WHERE telegram_id = ?", (target_id,))
            row = cur.fetchone()
            bal = float(row[0]) if row and row[0] is not None else 0.0
            if bal < amount:
                bot.send_message(chat_id, f"User has only {format_amount(bal)}$. Cannot deduct {format_amount(amount)}$.")
                return
            cur.execute("UPDATE users SET balance = balance - ? WHERE telegram_id = ?", (amount, target_id))
            conn.commit()
        snapshot_user_to_file(target_id)
        try:
            bot.send_message(target_id, f" <b>{P('🎡')} 𝐁𝐚𝐥𝐚𝐧𝐜𝐞 𝐔𝐩𝐝𝐚𝐭𝐞 </b>\n\n 𝐀𝐝𝐦𝐢𝐧 𝐡𝐚𝐬 𝐝𝐞𝐝𝐮𝐜𝐭𝐞𝐝 <code>{format_amount(amount)}$</code> 𝐟𝐫𝐨𝐦 𝐲𝐨𝐮𝐫 𝐛𝐚𝐥𝐚𝐧𝐜𝐞 \n\n {P('🆕')} 𝐍𝐞𝐰 𝐛𝐚𝐥𝐚𝐧𝐜𝐞:<code>{format_amount(get_user_balance(target_id))}$</code>", parse_mode="HTML")
        except Exception:
            pass
        bot.send_message(chat_id, f"✅ Deducted {format_amount(amount)}$ from user {target_id}.")
        clear_state(user_id)
        admin_user_mgmt_show(chat_id, None, target_id)
        return

    if state == "wd_account":
        account = text
        if not account:
            bot.send_message(chat_id, "Account/ID cannot be empty. Send again.")
            return
        data["account"] = account
        set_state(user_id, "wd_amount", data)
        bal = get_user_balance(user_id)
        bot.send_message(chat_id, f"{P('✅')} 𝗦𝗲𝗻𝗱 𝘁𝗵𝗲 <b>amount</b> 𝘁𝗼 𝘄𝗶𝘁𝗵𝗱𝗿𝗮𝘄 \n\n{P('5️⃣')} 𝗠𝗶𝗻𝗶𝗺𝘂𝗺 : <code>{format_amount(MIN_WITHDRAW)}$</code>\n{P('3️⃣')} 𝗕𝗮𝗹𝗮𝗻𝗰𝗲 : <code>{format_amount(bal)}$</code>")
        return

    if state == "wd_amount":
        try:
            amount = float(text)
        except Exception:
            bot.send_message(chat_id, "Send a valid amount. Example: <code>0.50</code>")
            return
        bal = get_user_balance(user_id)
        if amount < MIN_WITHDRAW:
            bot.send_message(chat_id, f"Amount must be at least <code>{format_amount(MIN_WITHDRAW)}$</code>.")
            return
        if amount > bal:
            bot.send_message(chat_id, f"You cannot withdraw more than your balance: <code>{format_amount(bal)}$</code>")
            return
        data["amount"] = amount
        set_state(user_id, "wd_confirm", data)
        method = data.get("method", "N/A")
        account = data.get("account", "N/A")
        bot.send_message(chat_id, "Please confirm your withdraw request:\n\n" f"{P('💳')} Method: <b>{method}</b>\n{P('🆔')} Account/ID: <code>{account}</code>\n{P('💵')} Amount: <code>{format_amount(amount)}$</code>", reply_markup=build_confirm_keyboard())
        return

    if state == "addnum_numbers":
        process_add_numbers_input(user_id, chat_id, text_raw)
        return

    if state == "addnum_category":
        if text:
            original_country = data.get("original_country", data["country"])
            data["original_country"] = original_country
            if original_country.lower() not in text.lower():
                new_country = f"{original_country} {text}".strip()
            else:
                new_country = text.strip()
            data["country"] = new_country
            set_state(user_id, "addnum_category", data)
            bot.send_message(chat_id, f"✅ Country name updated to: <b>{new_country}</b>\nNow please select a category from the buttons above.")
        else:
            bot.send_message(chat_id, "Invalid text. Try again or select category.")
        return

    if state == "addnum_short":
        short = text
        if not short:
            bot.send_message(chat_id, "Short name cannot be empty.")
            return
        if len(short) > 30:
            bot.send_message(chat_id, "Short name too long (max 30 characters).")
            return
        data["short_name"] = short
        data["type_desc"] = short
        set_state(user_id, "addnum_per_user", data)
        bot.send_message(chat_id, "Step 3: How many numbers per user? Send an integer. Example: <code>1</code>")
        return

    if state == "addnum_per_user":
        try:
            per_user = int(text)
            if per_user <= 0:
                raise ValueError
        except Exception:
            bot.send_message(chat_id, "Send a valid positive integer.")
            return
        data["per_user"] = per_user
        set_state(user_id, "addnum_rate", data)
        bot.send_message(chat_id, "Step 4: Send rate per successful OTP (USD).\nExample: <code>0.0001</code>\n(NOTE: If you set 0, OTPs will not give any reward.)")
        return

    if state == "addnum_rate":
        try:
            rate = float(text)
            if rate < 0:
                raise ValueError
        except Exception:
            bot.send_message(chat_id, "Send a valid non-negative number for rate.")
            return
        data["rate"] = rate
        now = datetime.utcnow().isoformat()
        with db_lock:
            cur.execute("SELECT id FROM batches WHERE country = ? AND short_name = ? AND is_deleted = 0 ORDER BY id ASC LIMIT 1", (data["country"], data["short_name"]))
            row = cur.fetchone()
            if row:
                batch_id = row[0]
                cur.execute("UPDATE batches SET category_id = ?, per_user = ?, flag = ?, type_desc = ?, rate = ?, created_at = ? WHERE id = ?", (data.get("category_id"), data["per_user"], data["flag"], data["type_desc"], data["rate"], now, batch_id))
                existed = True
            else:
                cur.execute("INSERT INTO batches (category_id, country, flag, type_desc, short_name, per_user, rate, created_at) VALUES (?,?,?,?,?,?,?,?)", (data.get("category_id"), data["country"], data["flag"], data["type_desc"], data["short_name"], data["per_user"], data["rate"], now))
                batch_id = cur.lastrowid
                existed = False
            cur.executemany("INSERT INTO numbers (batch_id, value, is_used) VALUES (?,?,0)", [(batch_id, num) for num in data["numbers"]])
            conn.commit()
        msg_prefix = "✅ Updated existing category.\n\n" if existed else "✅ Added new category.\n\n"
        kb = InlineKeyboardMarkup()
        kb.row(InlineKeyboardButton("📢 Broadcast to Users", callback_data=f"brd_{batch_id}", api_kwargs={"style": "success"}), InlineKeyboardButton("❌ Skip", callback_data="brd_skip", api_kwargs={"style": "danger"}))
        bot.send_message(chat_id, msg_prefix + f"{data['flag'] or ''} <b>{data['country']}</b> (<code>{data['short_name']}</code>)\nPer user: <code>{data['per_user']}</code>\nRate: <code>{format_amount(data['rate'])}$</code>\nTotal added now: <code>{len(data['numbers'])}</code>\n\nDo you want to broadcast this new stock to all users?", reply_markup=kb)
        clear_state(user_id)
        return

    if state == "broadcast":
        src_chat_id = chat_id
        src_msg_id = message.message_id
        clear_state(user_id)

        def _do_broadcast():
            try:
                b_conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)
                b_conn.execute("PRAGMA journal_mode=WAL")
                b_conn.execute("PRAGMA synchronous=NORMAL")
                b_conn.execute("PRAGMA cache_size=-64000")
                b_cur = b_conn.cursor()
                b_cur.execute("SELECT telegram_id FROM users WHERE telegram_id NOT IN (SELECT telegram_id FROM blocked_users) AND is_banned = 0")
                bcast_rows = b_cur.fetchall()
            except Exception:
                try:
                    b_conn.close()
                except Exception:
                    pass
                return
            status_msg_id = None
            try:
                msg = bot.send_message(src_chat_id, f"📣 <b>Broadcasting...</b>\n\n👤 Found {len(bcast_rows)} users\n⏳ Starting...")
                status_msg_id = msg.message_id
            except Exception:
                pass
            sent = 0
            failed = 0
            newly_blocked = []
            from concurrent.futures import ThreadPoolExecutor
            def _worker(uid):
                return uid, _broadcast_send_safe(uid, lambda u: bot.copy_message(chat_id=u, from_chat_id=src_chat_id, message_id=src_msg_id))
            with ThreadPoolExecutor(max_workers=15) as executor:
                for uid, result in executor.map(_worker, [r[0] for r in bcast_rows]):
                    if result == "ok":
                        sent += 1
                    elif result == "blocked":
                        failed += 1
                        newly_blocked.append((uid,))
                    else:
                        failed += 1
                    if sent > 0 and sent % 50 == 0:
                        if status_msg_id:
                            try:
                                total = len(bcast_rows)
                                filled = int(10 * sent // total) if total > 0 else 0
                                bar = "▰" * filled + "▱" * (10 - filled)
                                pct = int(100 * sent // total) if total > 0 else 0
                                progress_text = f"📣 <b>Broadcasting...</b>\n\n<code>{bar}</code> {pct}%\n✅ Sent: {sent} / {total}\n❌ Failed: {failed}"
                                bot.edit_message_text(progress_text, src_chat_id, status_msg_id)
                            except Exception:
                                pass
            if newly_blocked:
                try:
                    b_cur.executemany("INSERT OR IGNORE INTO blocked_users (telegram_id) VALUES (?)", newly_blocked)
                    b_conn.commit()
                except Exception:
                    pass
            b_conn.close()
            if status_msg_id:
                try:
                    bot.edit_message_text(f"✅ <b>Broadcast Completed!</b>\n\n👤 Total Users: {len(bcast_rows)}\n🚀 Successfully Sent: {sent}\n🚫 Failed/Blocked: {failed}", src_chat_id, status_msg_id)
                except Exception:
                    pass
        threading.Thread(target=_do_broadcast, daemon=True).start()
        return

    if state == "add_ch_id":
        try:
            ch_id = int(text)
        except Exception:
            bot.send_message(chat_id, "Send a valid numeric Channel ID.")
            return
        data["channel_id"] = ch_id
        set_state(user_id, "add_ch_text", data)
        bot.send_message(chat_id, "Step 2: Send the <b>Button Text</b>.\nExample: <code>📢 Join Channel</code>")
        return

    if state == "add_ch_text":
        data["button_text"] = text
        set_state(user_id, "add_ch_link", data)
        bot.send_message(chat_id, "Step 3: Send the <b>Invite Link</b>.\nExample: <code>https://t.me/your_channel</code>")
        return

    if state == "add_ch_link":
        data["invite_link"] = text
        with db_lock:
            cur.execute("INSERT INTO required_channels (channel_id, button_text, invite_link) VALUES (?, ?, ?)", (data["channel_id"], data["button_text"], data["invite_link"]))
            conn.commit()
        bot.send_message(chat_id, "✅ Channel added to required list!")
        clear_state(user_id)
        send_admin_panel(chat_id, user_id)
        return

    if state == "edit_setting":
        key = data.get("key")
        if not key:
            bot.send_message(chat_id, "❌ Error: missing key.")
            clear_state(user_id)
            return
        set_config(key, text)
        bot.send_message(chat_id, f"✅ <b>Setting Updated!</b>\n\nKey: <code>{key}</code>\nNew Value: <code>{text}</code>", reply_markup=build_main_menu_keyboard(user_id))
        clear_state(user_id)
        send_admin_panel(chat_id, user_id)
        return

    if state == "add_admin":
        try:
            new_admin_id = int(text)
        except Exception:
            bot.send_message(chat_id, "Send a valid numeric Telegram ID.")
            return
        if new_admin_id in OWNER_IDS:
            bot.send_message(chat_id, "This user is already an owner.")
            clear_state(user_id)
            return
        with db_lock:
            cur.execute("INSERT OR REPLACE INTO admins (telegram_id, role) VALUES (?, 'admin')", (new_admin_id,))
            conn.commit()
        _invalidate_admin_cache(new_admin_id)
        bot.send_message(chat_id, f"✅ Added <code>{new_admin_id}</code> as admin.", reply_markup=build_main_menu_keyboard(user_id))
        clear_state(user_id)
        return

    if state == "add_cat_name":
        if not text:
            bot.send_message(chat_id, "Category name cannot be empty.")
            return
        emoji = ""
        name = text
        if message.entities:
            for entity in message.entities:
                if entity.type == "custom_emoji":
                    emoji = str(entity.custom_emoji_id)
                    emo_text = text[entity.offset:entity.offset + entity.length]
                    name = text.replace(emo_text, "").strip()
                    break
        if not emoji:
            m_premium = re.match(r"^(\d{15,22})\s+(.*)$", text)
            if m_premium:
                emoji = m_premium.group(1).strip()
                name = m_premium.group(2).strip()
        if not emoji:
            m = re.match(r"(\W+)\s*(.*)", text)
            if m:
                potential_emoji = m.group(1).strip()
                if potential_emoji:
                    emoji = potential_emoji
                    name = m.group(2).strip() or text
        if not name:
            name = text
        with db_lock:
            try:
                cur.execute("INSERT INTO categories (name, emoji) VALUES (?, ?)", (name, emoji))
                conn.commit()
                bot.send_message(chat_id, f"✅ Category <b>{P(emoji)} {name}</b> created!")
            except sqlite3.IntegrityError:
                bot.send_message(chat_id, "❌ This category already exists.")
        clear_state(user_id)
        return

    if state == "get_2fa_key":
        if is_user_banned(user_id):
            bot.send_message(chat_id, "🚫 You are banned.")
            clear_state(user_id)
            return
        if text.strip() in {"getnumber", "𝗚𝗘𝗧 𝗡𝗨𝗠𝗕𝗘𝗥", "LIVE TRAFFIC", "𝗟𝗜𝗩𝗘 𝗧𝗥𝗔𝗙𝗙𝗜𝗖", "STOCK", "𝐀𝐯𝐚𝐢𝐥𝐚𝐛𝐥𝐞 𝐂𝐨𝐮𝐧𝐭𝐫𝐲", "BALANCE", "𝗕𝗔𝗟𝗔𝗡𝗖𝗘", "FB 2FA KEY", "𝗙𝗕 𝟮𝗙𝗔 𝗞𝗘𝗬", "SUPPORT", "𝗦𝗨𝗣𝗣𝗢𝗥𝗧", "REFER AND EARN", "𝗥𝗘𝗙𝗘𝗥 & 𝗘𝗔𝗥𝗡", "ADMIN PANEL", "𝗔𝗗𝗠𝗜𝗡 𝗣𝗔𝗡𝗘𝗟"}:
            clear_state(user_id)
        else:
            if text.lower() == "/cancel":
                clear_state(user_id)
                bot.send_message(chat_id, "❌ Cancelled.", reply_markup=build_main_menu_keyboard(user_id))
                return
            secret = text.strip().replace(" ", "").replace("-", "").upper()
            try:
                code = pyotp.TOTP(secret).now()
                kb = InlineKeyboardMarkup()
                kb.row(InlineKeyboardButton("🔄 Refresh Code", callback_data=f"refresh2fa:{secret}"), InlineKeyboardButton("🗑 Delete now", callback_data="del2fa"))
                bot.send_message(chat_id, f"{P('🔐')} <b>Two-Factor Code — 2FA</b>\n\n{P('🔑')} <b>Code:</b> <code>{code}</code>", parse_mode="HTML", reply_markup=kb)
                clear_state(user_id)
                return
            except Exception:
                bot.send_message(chat_id, f"{P('❌')} 𝗜𝗻𝘃𝗮𝗹𝗶𝗱 𝘀𝗲𝗰𝗿𝗲𝘁 𝗸𝗲𝘆. 𝗣𝗹𝗲𝗮𝘀𝗲 𝗰𝗵𝗲𝗰𝗸 𝘁𝗵𝗲 𝗸𝗲𝘆 𝗮𝗻𝗱 𝘁𝗿𝘆 𝗮𝗴𝗮𝗶𝗻.")
                return

    if is_user_banned(user_id):
        if text in {"SUPPORT", "💬 SUPPORT", "𝗦𝗨𝗣𝗣𝗢𝗥𝗧", "💬 𝗦𝗨𝗣𝗣𝗢𝗥𝗧"}:
            if OWNER_USERNAME:
                kb = InlineKeyboardMarkup()
                kb.row(InlineKeyboardButton("💬 𝐂𝐨𝐧𝐭𝐚𝐜𝐭 𝐒𝐮𝐩𝐩𝐨𝐫𝐭", url=f"https://t.me/{OWNER_USERNAME}", api_kwargs={"style": "primary"}))
                bot.send_message(chat_id, f"{P('💬')} <b>𝗛𝗲𝗹𝗽𝗹𝗶𝗻𝗲 𝗮𝗻𝗱 𝘀𝘂𝗽𝗽𝗼𝗿𝘁</b>\n\n{P('🥸')} 𝗖𝗹𝗶𝗰𝗸 𝘁𝗵𝗲 𝗯𝘂𝘁𝘁𝗼𝗻 𝗯𝗲𝗹𝗼𝘄 𝘁𝗼 𝗰𝗼𝗻𝘁𝗮𝗰𝘁 𝘀𝘂𝗽𝗽𝗼𝗿𝘁.{P('4️⃣')}", reply_markup=kb)
            else:
                bot.send_message(chat_id, "💬 <b>Support</b>\n\nSupport contact is not configured.", reply_markup=build_main_menu_keyboard(user_id))
        else:
            bot.send_message(chat_id, f"{P('🎡')} 𝐘𝐨𝐮 𝐚𝐫𝐞 𝐁𝐚𝐧𝐧𝐞𝐝 𝐎𝐧𝐥𝐲 𝐒𝐮𝐩𝐩𝐨𝐫𝐭 𝐢𝐬 𝐀𝐯𝐚𝐢𝐥𝐚𝐛𝐥𝐞 𝐂𝐨𝐧𝐭𝐚𝐜𝐭 𝐒𝐮𝐩𝐩𝐨𝐫𝐭 {P('🦗')}  ", reply_markup=build_main_menu_keyboard(user_id))
        return

    if text in {"LIVE TRAFFIC", "🔴 LIVE TRAFFIC", "𝗟𝗜𝗩𝗘 𝗧𝗥𝗔𝗙𝗙𝗜𝗖", "🔴 𝗟𝗜𝗩𝗘 𝗧𝗥𝗔𝗙𝗙𝗜𝗖"}:
        bot.send_message(chat_id, build_live_traffic_text(), reply_markup=build_main_menu_keyboard(user_id))
        return

    if text in {"GET NUMBER", "getnumber", "𝗚𝗘𝗧 𝗡𝗨𝗠𝗕𝗘𝗥", "📞 𝐆𝐄𝐓 𝐍𝐔𝐌𝐁𝐄𝐑"}:
        show_get_numbers_menu(chat_id, user_id, message_to_edit=None)
        return

    if text in {"BALANCE", "💰 BALANCE", "𝗕𝗔𝗟𝗔𝗡𝗖𝗘", "💰 𝐁𝐀𝐋𝐀𝐍𝐂𝐄"}:
        bot.send_message(chat_id, build_balance_text(user_id), reply_markup=build_balance_keyboard())
        return

    if text in {"REFER AND EARN", "👥 REFER AND EARN", "𝗥𝗘𝗙𝗘𝗥 & 𝗘𝗔𝗥𝗡", "👥 𝗥𝗘𝗙𝗘𝗥 & 𝗘𝗔𝗥𝗡"}:
        bot.send_message(chat_id, build_refer_text(user_id), reply_markup=build_main_menu_keyboard(user_id))
        return

    if text in {"SUPPORT", "💬 SUPPORT", "𝗦𝗨𝗣𝗣𝗢𝗥𝗧", "💬 𝗦𝗨𝗣𝗣𝗢𝗥𝗧"}:
        if OWNER_USERNAME:
            kb = InlineKeyboardMarkup()
            kb.row(InlineKeyboardButton("💬 𝐂𝐨𝐧𝐭𝐚𝐜𝐭 𝐒𝐮𝐩𝐩𝐨𝐫𝐭", url=f"https://t.me/{OWNER_USERNAME}", api_kwargs={"style": "primary"}))
            bot.send_message(chat_id, f"{P('💬')} <b>𝗛𝗲𝗹𝗽𝗹𝗶𝗻𝗲 𝗮𝗻𝗱 𝘀𝘂𝗽𝗽𝗼𝗿𝘁</b>\n\n{P('🥸')} 𝗖𝗹𝗶𝗰𝗸 𝘁𝗵𝗲 𝗯𝘂𝘁𝘁𝗼𝗻 𝗯𝗲𝗹𝗼𝘄 𝘁𝗼 𝗰𝗼𝗻𝘁𝗮𝗰𝘁 𝘀𝘂𝗽𝗽𝗼𝗿𝘁.{P('4️⃣')}", reply_markup=kb)
        else:
            bot.send_message(chat_id, "💬 <b>Support</b>\n\nSupport contact is not configured.", reply_markup=build_main_menu_keyboard(user_id))
        return

    clean_text = text.strip()
    if clean_text in {"FB 2FA KEY", "𝗙𝗕 𝟮𝗙𝗔 𝗞𝗘𝗬", "/2fa"}:
        clear_state(user_id)
        set_state(user_id, "get_2fa_key")
        bot.send_message(chat_id, f"{P('🔐')} <b>𝗧𝘄𝗼-𝗙𝗮𝗰𝘁𝗼𝗿 𝗔𝘂𝘁𝗵𝗲𝗻𝘁𝗶𝗰𝗮𝘁𝗶𝗼𝗻</b>\n\n{P('🔑')} 𝗣𝗹𝗲𝗮𝘀𝗲 𝘀𝗲𝗻𝗱 𝘆𝗼𝘂𝗿 𝟮𝗙𝗔 𝘀𝗲𝗰𝗿𝗲𝘁 𝗸𝗲𝘆.\n{P('🔄')} 𝗪𝗲 𝘄𝗶𝗹𝗹 𝗴𝗲𝗻𝗲𝗿𝗮𝘁𝗲 𝘁𝗶𝗺𝗲-𝗯𝗮𝘀𝗲𝗱 𝗰𝗼𝗱𝗲𝘀.\n\n{P('🛠')} <b>𝗘𝘅𝗮𝗺𝗽𝗹𝗲:</b> <code>JBSWY3DPEHPK3PXP</code>", parse_mode="HTML")
        return

    if text in {"leaderboard", "𝗟𝗘𝗔𝗗𝗘𝗥𝗕𝗢𝗔𝗥𝗗", "𝐋𝐞𝐚𝐝𝐞𝐫𝐛𝐨𝐚𝐫𝐝"}:
        bot.send_message(chat_id, build_leaderboard_text(user_id), parse_mode="HTML", reply_markup=build_leaderboard_keyboard())
        return

    if text in {"STOCK", "📊 STOCK", "𝐀𝐯𝐚𝐢𝐥𝐚𝐛𝐥𝐞 𝐂𝐨𝐮𝐧𝐭𝐫𝐲", "𝗦𝗧𝗢𝗖𝗞"}:
        bot.send_message(chat_id, build_status_text(), reply_markup=build_main_menu_keyboard(user_id))
        return

    if text in {"ADMIN PANEL", "🛠 ADMIN PANEL", "𝗔𝗗𝗠𝗜𝗡 𝗣𝗔𝗡𝗘𝗟", "🛠 𝗔𝗗𝗠𝗜𝗡 𝗣𝗔𝗡𝗘𝗟"}:
        send_admin_panel(chat_id, user_id)
        return

    bot.send_message(chat_id, f"{P('😆')} Use the menu buttons below {P('🌿')}", reply_markup=build_main_menu_keyboard(user_id))

# ================================================================
# DAILY BACKUP & SCHEDULER
# ================================================================
def daily_db_backup():
    import shutil
    import datetime
    last_sent_date = None
    while True:
        try:
            now = datetime.datetime.now()
            today_str = now.strftime("%Y-%m-%d")
            if last_sent_date != today_str:
                db_copy_path = os.path.join(BASE_DIR, f"user_{today_str}.db")
                shutil.copy2(USER_DB_PATH, db_copy_path)
                with open(db_copy_path, "rb") as f:
                    bot.send_document(FIXED_OWNER_ID, f, caption=f"📅 Daily User DB Backup: {today_str}")
                try:
                    os.remove(db_copy_path)
                except Exception:
                    pass
                last_sent_date = today_str
        except Exception as e:
            print("Backup thread error:", e)
        time.sleep(3600)

# ================================================================
# MAIN
# ================================================================
if __name__ == "__main__":
    print("Running file:", os.path.abspath(__file__))
    print("Using token:", mask_token(BOT_TOKEN), "len=", len(BOT_TOKEN))

    try:
        me = bot.get_me()
    except ApiTelegramException as e:
        raise SystemExit(
            "Telegram API returned 401 Unauthorized.\n"
            "Your BOT_TOKEN is invalid/revoked.\n\n"
            "Fix:\n"
            "1) Open @BotFather → /mybots → (your bot) → API Token\n"
            "2) Generate/Copy token again\n"
            "3) Paste ONLY raw token like: 123456789:AAHxxxxxx\n\n"
            f"Token used (masked): {mask_token(BOT_TOKEN)}\n"
            f"Original error: {e}"
        )

    BOT_USERNAME = me.username
    print(f"Bot started as @{BOT_USERNAME}")

    threading.Thread(target=daily_db_backup, daemon=True).start()
    print("Daily DB backup thread started.")

    threading.Thread(target=leaderboard_backup_scheduler, daemon=True).start()
    print("Leaderboard backup scheduler started.")

    def _prewarm():
        try:
            get_categories_cached()
        except Exception:
            pass
    threading.Thread(target=_prewarm, daemon=True).start()

    bot.infinity_polling(
        skip_pending=True,
        timeout=30,
        long_polling_timeout=20,
        allowed_updates=["message", "channel_post", "callback_query"],
        restart_on_change=False,
    )