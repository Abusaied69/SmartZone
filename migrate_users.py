import os
import re
import json
import time
import requests
from datetime import date, datetime

try:
    import phonenumbers as pn
    from phonenumbers import geocoder as gc
except ImportError:
    print("Warning: 'phonenumbers' library not found. Country info will be disabled.")
    pn = None

# ========== CONFIGURATION ==========
SMSPRO_API_URL = "http://147.135.212.197/crapi/had/viewstats"
SMSPRO_API_KEY = "QlJTRUFBUzR6VXmGU2txZIBrYlVeYZJpYoKTfkJOhkJ-bpJ4cod5dQ=="

TELEGRAM_CONFIG = {
    "bot_token": "8879475016:AAEINFJAOvicXZ3ZGe5TzybbTxhaojDPlcM",
    "chat_id_1": "-1004305345805",   # Box format channel
    "chat_id_2": "-1003818717998"    # Detail format channel
}

SETTINGS = {
    "poll_interval_seconds": 3,
    "api_retries": 3,
    "api_retry_delay": 2
}

DEFAULT_FLAG_ID = "5294244076533600593"

# ========== PREMIUM FLAG EMOJI IDs ==========
PREMIUM_FLAGS = {
    "AF": "5291937511591925566", "AX": "5294077418917616055", "AL": "5294202819077756005",
    "DZ": "5294048127240655242", "AS": "5291994273879709721", "AD": "5294215205763434181",
    "AO": "5294516785482062829", "AI": "5292186323342350940", "AG": "5294005972136647964",
    "AR": "5292208210495689627", "AM": "5291978717508164018", "AW": "5294007002928798927",
    "AU": "5294444247779399477", "AT": "5291975174160145850", "AZ": "5294323533428579078",
    "BS": "5294031587321600012", "BH": "5294108398516720753", "BD": "5291824687096027834",
    "BB": "5294526187165471742", "BY": "5294134426018536120", "BE": "5291774466043435275",
    "BZ": "5294171848068584842", "BJ": "5293984969746566866", "BT": "5294121983498277263",
    "BO": "5294201479047957700", "BW": "5294026179957772585", "BR": "5291892229751723900",
    "BN": "5292098293692650297", "BG": "5294308947719640437", "BF": "5294153164960848949",
    "BI": "5294051631933967760", "KH": "5294225191562400452", "CM": "5291997306126626950",
    "CA": "5292290347450259214", "CV": "5292203503211535593", "CF": "5294210571493724819",
    "TD": "5291780728105753403", "CL": "5294231037012888049", "CN": "5294068833277990704",
    "CO": "5294010206974397371", "KM": "5294351381996521508", "CG": "5294035229453865597",
    "CK": "5292098684534675100", "CR": "5292063805105263554", "CI": "5293991322003200135",
    "HR": "5291999676948569127", "CU": "5291963947115631526", "CY": "5294062721539526918",
    "CZ": "5294242852467923382", "DK": "5294531860817268837", "DJ": "5294127214768468283",
    "DM": "5294485513825178032", "DO": "5294522197140857947", "EC": "5292083733753517221",
    "EG": "5293992082212409502", "SV": "5294337307388695687", "GQ": "5292170045416297012",
    "ER": "5291922054004625949", "EE": "5291951143818123103", "ET": "5292245976143124155",
    "GI": "5292055799286224027", "GM": "5294399820637688352", "GL": "5292014752283774878",
    "FI": "5294049961191690629", "FR": "5291817660529533837", "GA": "5294321325815389139",
    "GE": "5294349389131697267", "DE": "5292013274815028523", "GH": "5294347396266873249",
    "GR": "5291948395039054764", "GW": "5294409819321550432", "GT": "5294336633078831209",
    "GN": "5291892096607739008", "GY": "5292062692708736193", "HT": "5292045130587462814",
    "HN": "5291901034434682297", "HK": "5292166459118606932", "HU": "5294229581018975260",
    "IS": "5294354358408859664", "IN": "5291933173674957761", "IR": "5294220170745630736",
    "IQ": "5294325010897327367", "IE": "5294471971793293647", "IM": "5294318478252070646",
    "IL": "5294069056616289553", "IT": "5291826830284709120", "JM": "5294505107465982830",
    "JP": "5291799063321139445", "JE": "5291950280529697493", "JO": "5291988613112814801",
    "KZ": "5294227175837290463", "KE": "5292111852904416801", "KI": "5294538934628405146",
    "KP": "5294193812531333564", "KR": "5294408281723262763", "KW": "5292066437920218075",
    "KG": "5292091954320922577", "LA": "5291981530711746037", "LV": "5292236016113966127",
    "LB": "5294193108156699621", "LS": "5292040693886247604", "LR": "5291793810576137439",
    "LY": "5291858711826946840", "LI": "5292048742654957785", "LT": "5294343084119708700",
    "LU": "5294423709245787718", "MK": "5294023611567332075", "MG": "5291991568050312348",
    "MW": "5294241881805312589", "MY": "5291858351049696702", "MV": "5292004203844097218",
    "ML": "5292086972158858331", "MT": "5294532213004588353", "MH": "5294180730060954484",
    "MR": "5294429743674840973", "MU": "5294127824653797277", "MX": "5294535073452809778",
    "FM": "5291838156113470124", "MD": "5294158486425325375", "MC": "5294378161117614233",
    "MN": "5294316532631883496", "MA": "5292108962391414885", "MZ": "5294086708931874940",
    "MM": "5294254478944393569", "NA": "5292021761670404922", "NR": "5294463274484521342",
    "NP": "5294458756178924088", "NL": "5291917797692042265", "NZ": "5294189019347833274",
    "NI": "5294240825243358100", "NE": "5291809418487290691", "NG": "5294456308047563965",
    "NU": "5294471336138134209", "NO": "5291761718580502030", "OM": "5291813666209946812",
    "PK": "5291825606219029010", "PS": "5294289826525238172", "PA": "5291959935616178405",
    "PG": "5291917995260533077", "PY": "5294525611639852679", "PH": "5291798075478661634",
    "PE": "5292099427564018941", "PL": "5292190970496963836", "PT": "5294436555492973610",
    "PR": "5292121516580820347", "QA": "5292166360334357676", "RO": "5294107724206856227",
    "RU": "5294335323113807278", "RW": "5294191265615729158", "SM": "5292147350809106831",
    "ST": "5292183188016222701", "SA": "5294163983983463099", "SN": "5292087023698466689",
    "RS": "5294458584380230360", "SC": "5291891186074672309", "SL": "5294494314213167952",
    "SG": "5294451304410663668", "SK": "5294538440707166931", "SI": "5294279359689938006",
    "SB": "5294283890880433237", "SO": "5294058817414255960", "ZA": "5294325281480266304",
    "ES": "5294513087515216901", "LK": "5292102670264328257", "SD": "5294177148058228060",
    "SR": "5294396668131692138", "SZ": "5294312482477724867", "SE": "5291737091238026321",
    "CH": "5291791748991835084", "SY": "5294013428199869487", "TW": "5294095745543069603",
    "TJ": "5294120269806328883", "TZ": "5292146096678658977", "TH": "5293994384314882755",
    "TG": "5294097669688415562", "TO": "5294283689016973348", "TT": "5294362935458548705",
    "TN": "5294484680601521871", "TR": "5293993400767367408", "TM": "5294098958178603764",
    "TC": "5294320866253884749", "US": "5294244076533600593", "UG": "5294192317882716626",
    "AE": "5294314831824835370", "GB": "5293993521026453119", "UA": "5294263837678131580",
    "VU": "5294448585696368047", "UZ": "5294217645304864345", "UY": "5291928449210932974",
    "VE": "5294476442854247878", "VN": "5294235963340379688", "VI": "5294228039125718124",
    "YE": "5294058972033076492", "ZM": "5294100109229838880", "ZW": "5294422158762592930"
}

# ========== SERVICE LOGO EMOJI IDs ==========
PREMIUM_LOGOS = {
    "facebook": "5323261730283863478", "fb": "5323261730283863478",
    "instagram": "5319160079465857105", "ig": "5319160079465857105",
    "messenger": "5323687726615119535",
    "telegram": "5330237710655306682", "tg": "5330237710655306682",
    "whatsapp": "5334998226636390258", "wa": "5334998226636390258",
    "snapchat": "5330248916224983855", "discord": "5325612636467903082",
    "line": "5323608076446613036", "stream": "5373144051690258848",
    "google": "5337276985959784779", "youtube": "5334681713316479679",
    "tiktok": "5327982530702359565", "netflix": "5318911503938634641",
    "chatgpt": "5359726582447487916", "twitter": "5330337435500951363",
    "bigo": "5334954057192719331", "microsoft": "5370857634440170316",
    "apple": "6086745394677551464"
}
COMMON_LOGO_ID = "5372878077250519677"

# ========== PERSISTENT HISTORY ==========
def get_history_filepath():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    history_dir = os.path.join(script_dir, "history")
    os.makedirs(history_dir, exist_ok=True)
    today_str = date.today().strftime("%Y-%m-%d")
    return os.path.join(history_dir, f"sent_{today_str}.txt")

def load_sent_keys():
    fpath = get_history_filepath()
    if not os.path.exists(fpath):
        return set()
    with open(fpath, "r", encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}

def save_sent_key(key):
    fpath = get_history_filepath()
    with open(fpath, "a", encoding="utf-8") as f:
        f.write(key + "\n")

# ========== API FETCHING (smspro.tel) ==========
def fetch_sms_from_smspro(start=0, length=50):
    """smspro.tel API থেকে SMS লগ আনে।"""
    params = {
        "key": SMSPRO_API_KEY,
        "start": start,
        "length": length
    }
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})

    for attempt in range(SETTINGS["api_retries"]):
        try:
            resp = session.get(SMSPRO_API_URL, params=params, timeout=15)
            if not resp.text:
                time.sleep(SETTINGS["api_retry_delay"] * (attempt + 1))
                continue
            data = resp.json()
            if data.get("result") != "success":
                print(f"API error: {data}")
                return []
            items = data.get("data", [])
            result = []
            for item in items:
                result.append({
                    "id": str(item.get("id", "")),
                    "date": str(item.get("received_at", "")),
                    "number": str(item.get("did_number", "")),
                    "cli": str(item.get("sender", "")),
                    "sms": str(item.get("message", ""))
                })
            return result
        except Exception as e:
            print(f"API attempt {attempt+1} failed: {e}")
            time.sleep(SETTINGS["api_retry_delay"] * (attempt + 1))
    return []

# ========== TELEGRAM HELPERS ==========
def send_telegram(bot_token, chat_id, text, reply_markup=None):
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup)
    try:
        res = requests.post(url, data=payload, timeout=10)
        return res.json()
    except:
        return None

def get_country_info(num):
    if not pn:
        return "Unknown", "🌐", "UN"
    try:
        p = pn.parse("+" + re.sub(r"\D", "", str(num)), None)
        iso = pn.region_code_for_number(p)
        flag = "".join(chr(ord(c) + 127397) for c in iso) if iso else "🌐"
        name = gc.description_for_number(p, "en") or "Unknown"
        return name, flag, (iso or "UN")
    except:
        return "Unknown", "🌐", "UN"

def extract_otp(sms):
    sms_str = str(sms)
    m_space = re.search(r"\b(\d{3,4})\s(\d{3,4})\b", sms_str)
    if m_space:
        return f"{m_space.group(1)}{m_space.group(2)}"
    m = re.findall(r"\b(\d{4,8})\b", sms_str)
    if m:
        return m[-1]
    return "N/A"

# ========== MAIN LOOP ==========
def main():
    print("="*40)
    print("SMSPRO.TEL → TELEGRAM FORWARDER (Dual Channel)")
    print("="*40)

    sent_keys = load_sent_keys()
    print(f"Loaded {len(sent_keys)} previously sent messages.")

    while True:
        try:
            messages = fetch_sms_from_smspro(start=0, length=50)
            if not messages:
                time.sleep(SETTINGS["poll_interval_seconds"])
                continue

            # API নতুন থেকে পুরনো ক্রমে ডেটা দেয়, তাই reversed করি
            for msg in reversed(messages):
                unique_id = f"{msg['id']}|{msg['number']}|{msg['cli']}"
                if unique_id in sent_keys:
                    continue

                num, cli, sms = msg['number'], msg['cli'], msg['sms']
                otp = extract_otp(sms)
                cname, flag, iso = get_country_info(num)

                # ---------- Service Logo ----------
                service_lower = cli.lower()
                logo_id = COMMON_LOGO_ID
                for s_key, s_id in PREMIUM_LOGOS.items():
                    if s_key in service_lower:
                        logo_id = s_id
                        break
                logo_html = f"<tg-emoji emoji-id=\"{logo_id}\">📲</tg-emoji>"

                # ---------- Box format (chat_id_1) ----------
                p_emoji_id = PREMIUM_FLAGS.get(iso, DEFAULT_FLAG_ID)
                text1 = (
                    f"<b><tg-emoji emoji-id=\"{p_emoji_id}\">{flag}</tg-emoji> "
                    f"#{iso.upper()}   {logo_html}   "
                    f"{num[:3]}••••••{num[-3:]}</b>"
                )

                kb1 = {
                    "inline_keyboard": [
                        [
                            {"text": f"{otp}", "copy_text": {"text": otp},
                             "style": "primary",
                             "icon_custom_emoji_id": "5420094143089111506"},
                            {"text": "𝐅𝐮𝐥𝐥 𝐒𝐌𝐒", "copy_text": {"text": sms},
                             "style": "primary",
                             "icon_custom_emoji_id": "5472239203590888751"}
                        ],
                        [
                            {"text": "𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "url": "https://t.me/+S64B-T6cOZY2MmFl",
                             "style": "success",
                             "icon_custom_emoji_id": "6269303009658802514"},
                            {"text": "𝗡𝗨𝗠𝗕𝗘𝗥",
                             "url": "https://t.me/smartzonumberbot?start=8042824468",
                             "style": "danger",
                             "icon_custom_emoji_id": "5323547156630483403"}
                        ]
                    ]
                }

                send_telegram(TELEGRAM_CONFIG['bot_token'],
                              TELEGRAM_CONFIG['chat_id_1'], text1,
                              reply_markup=kb1)

                # ---------- Detail format (chat_id_2) ----------
                text2 = (
                    f"Received Universal\n\n"
                    f"{num}\n\n"
                    f"🌍 Country: {flag} {cname}\n"
                    f"🔑 OTP: `{otp}`\n"
                    f"⚙ Service: {cli}\n\n"
                    f"💬 Full SMS\n"
                    f"{sms}"
                )
                send_telegram(TELEGRAM_CONFIG['bot_token'],
                              TELEGRAM_CONFIG['chat_id_2'], text2)

                sent_keys.add(unique_id)
                save_sent_key(unique_id)
                print(f"Forwarded ID={msg['id']}: +{num} ({cli})")

        except Exception as e:
            print(f"Global error: {e}")

        time.sleep(SETTINGS["poll_interval_seconds"])

if __name__ == "__main__":
    main()