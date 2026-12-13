import json
import os
import sys
import time
import requests
import webbrowser

# Hệ thống bảng màu Neon/Cyberpunk CLI
R = '\033[31m'    # Red
G = '\033[32m'    # Green
Y = '\033[33m'    # Yellow
B = '\033[34m'    # Blue
P = '\033[35m'    # Purple
C = '\033[36m'    # Cyan
W = '\033[37m'    # White
LR = '\033[91m'   # Light Red
LG = '\033[92m'   # Light Green
LY = '\033[93m'   # Light Yellow
LB = '\033[94m'   # Light Blue
LP = '\033[95m'   # Light Purple
LC = '\033[96m'   # Light Cyan
BOLD = '\033[1m'
RESET = '\033[0m'

CONFIG_FILE = "config_ttc_vip.json"
BASE_URL = "https://tuongtaccheo.com"

# Đường dẫn API Theo dõi chéo VIP & Thường
ENDPOINTS = {
    "vip": {
        "label": "VIP",
        "get": "/tiktok/kiemtien/subcheovip/getpost.php",
        "claim": "/tiktok/kiemtien/subcheovip/nhantien.php",
    },
    "normal": {
        "label": "THƯỜNG",
        "get": "/tiktok/kiemtien/subcheo/getpost.php",
        "claim": "/tiktok/kiemtien/subcheo/nhantien.php",
    },
}

session = requests.Session()
session.headers.update({
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
    'x-requested-with': 'XMLHttpRequest',
    'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
})


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def banner():
    clear_screen()
    print(f"""{LC}{BOLD}
  ╔════════════════════════════════════════════════════════════════╗
  ║   ██╗  ██╗████████╗ ██████╗  ██████╗ ██╗                       ║
  ║   ██║ ██╔╝╚══██╔══╝██╔═══██╗██╔═══██╗██║                       ║
  ║   █████╔╝    ██║   ██║   ██║██║   ██║██║                       ║
  ║   ██╔═██╗    ██║   ██║   ██║██║   ██║██║                       ║
  ║   ██║  ██╗   ██║   ╚██████╔╝╚██████╔╝███████╗                  ║
  ║   ╚═╝  ╚═╝   ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝                  ║
  ║                                                                ║
  ║   ★ AUTO TIKTOK TUONGTACCHEO.COM - VIP + AUTO JOB THƯỜNG ★    ║
  ╚════════════════════════════════════════════════════════════════╝{RESET}""")


def countdown(seconds, msg="Đang chờ"):
    for i in range(seconds, 0, -1):
        sys.stdout.write(f"\r{LY}[⏳] {msg}: {LP}{BOLD}{i}s{RESET} {Y}..." + " " * 10)
        sys.stdout.flush()
        time.sleep(1)
    sys.stdout.write("\r" + " " * 50 + "\r")
    sys.stdout.flush()


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, dict) and data.get('access_token'):
                    return data
        except Exception:
            pass
    return None


def save_config(data):
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        print(f"{LG}[✓] Đã lưu cấu hình thành công!{RESET}")
    except Exception as e:
        print(f"{LR}[!] Không thể lưu file cấu hình: {e}{RESET}")


def open_tiktok(uid, link_full=""):
    try:
        if uid:
            cmd = f'am start -a android.intent.action.VIEW -d "snssdk1233://user/profile/{uid}" > /dev/null 2>&1'
            if os.system(cmd) == 0:
                return
    except Exception:
        pass

    target_url = link_full if link_full else f"https://www.tiktok.com/@{uid}"
    try:
        if os.system(f"termux-open-url '{target_url}' > /dev/null 2>&1") == 0:
            return
    except Exception:
        pass

    try:
        webbrowser.open(target_url)
    except Exception:
        pass


def back_once():
    """Thực hiện thao tác Back 1 lần ưu tiên qua Trợ năng (Accessibility)."""
    commands = [
        # 1. Global Action BACK (1) qua dịch vụ Trợ năng Android (ADB / shell có quyền)
        "adb shell cmd accessibility perform-global-action 1 > /dev/null 2>&1",
        "cmd accessibility perform-global-action 1 > /dev/null 2>&1",
        # 2. Dự phòng keyevent BACK hoặc đưa Termux về nền trước
        "adb shell input keyevent 4 > /dev/null 2>&1",
        "input keyevent 4 > /dev/null 2>&1",
        "am start -n com.termux/.HomeActivity > /dev/null 2>&1",
    ]
    for cmd in commands:
        try:
            if os.system(cmd) == 0:
                time.sleep(0.5)
                return True
        except Exception:
            pass
    return False


def get_cookies(access_token):
    url = f"{BASE_URL}/logintoken.php"
    data = {"access_token": access_token}
    try:
        res = session.post(url, data=data, timeout=10)
        if res.status_code == 200 and res.json().get('status') == 'success':
            user_data = res.json()['data']
            return res.cookies.get('PHPSESSID'), user_data['user'], int(user_data['sodu'])
        return False, None, 0
    except Exception:
        return False, None, 0


def get_jobs(phpsessid, nick_chay, mode="vip"):
    path = ENDPOINTS[mode]["get"]
    url = f"{BASE_URL}{path}"
    cookies = {"PHPSESSID": phpsessid}
    params = {"nickchay": nick_chay} if nick_chay else {}

    try:
        res = session.get(url, cookies=cookies, params=params, timeout=10)
        return res.json()
    except Exception:
        return None


def claim_coins(phpsessid, id_list_str, nick_chay, mode="vip"):
    path = ENDPOINTS[mode]["claim"]
    url = f"{BASE_URL}{path}"
    cookies = {"PHPSESSID": phpsessid}
    data = {'id': id_list_str}
    if nick_chay:
        data['nickchay'] = nick_chay

    try:
        res = session.post(url, cookies=cookies, data=data, timeout=10)
        return res.json()
    except Exception:
        return None


def is_out_of_jobs(jobs):
    if jobs is None:
        return True
    if isinstance(jobs, list):
        return len(jobs) == 0
    if isinstance(jobs, dict):
        mess = str(jobs.get('mess') or jobs.get('error') or '').lower()
        out_keywords = ("hết", "không có", "tạm hết", "chưa có", "empty", "no job")
        return any(k in mess for k in out_keywords) or not jobs.get('data')
    return True


def is_claim_success(result):
    if not isinstance(result, dict):
        return False
    mess = str(result.get('mess') or '').lower()
    if any(err in mess for err in ("lỗi", "thất bại", "chưa follow", "hết hạn", "sai")):
        return False
    if result.get('status') in ('success', 1, True):
        return True
    if any(ok in mess for ok in ("thành công", "nhận được", "cộng")):
        return True
    return 'sodu' in result and result['sodu'] is not None


def run_job_batch(phpsessid, nick_chay, jobs, mode, gom_xu, job_delay, max_errors, total_xu, stats):
    label = ENDPOINTS[mode]["label"]
    print(f"{LG}[✓] Phát hiện {BOLD}{len(jobs)}{RESET}{LG} nhiệm vụ {label}!{RESET}")
    id_list = []

    for index, job in enumerate(jobs, 1):
        post_id = job.get('idpost') or job.get('id')
        uid = job.get('uid') or ""
        link_full = job.get('link') or job.get('chia_se') or ""

        if post_id:
            id_list.append(str(post_id))
            print(f"\n{LC}[{label} JOB {index}/{len(jobs)}]{RESET} {W}Đang mở TikTok UID: {LY}{uid or 'Link'}{RESET}")

            open_tiktok(uid, link_full)
            countdown(job_delay, f"Đã mở TikTok, chờ hoàn thành Follow {label}")
            back_once()
            print(f"{LC}[↩] Đã thực hiện Back 1 lần (Trợ năng) sau Follow.{RESET}")

        if len(id_list) == gom_xu or index == len(jobs):
            if not id_list:
                continue

            id_str = ",".join(id_list)
            print(f"\n{LY}[⚡] Đang gửi Request gom xu {label} cho {len(id_list)} nhiệm vụ...{RESET}")

            result = claim_coins(phpsessid, id_str, nick_chay, mode=mode)
            if isinstance(result, dict) and (result.get('mess') or result.get('sodu') is not None or result.get('xu') is not None):
                mess = str(result.get('mess', ''))

                if is_claim_success(result):
                    stats["consecutive_errors"] = 0
                    stats[mode] += len(id_list)
                    stats["total"] += len(id_list)

                    if result.get('sodu') is not None:
                        total_xu = int(result['sodu'])
                    elif result.get('xu') is not None:
                        total_xu = int(result['xu'])

                    print(f"{LG}╔════════════════════ THÀNH CÔNG ({label}) ════════════════════╗{RESET}")
                    if mess:
                        print(f"{LG}║ {W}{mess}{RESET}")
                    print(f"{LG}║ {G}• Đã hoàn thành: {LY}{BOLD}{stats['total']}{RESET}{G} jobs (VIP: {stats['vip']} | Thường: {stats['normal']}){RESET}")
                    print(f"{LG}║ {G}• Tổng xu hiện tại: {LY}{BOLD}{total_xu:,}{RESET}{G} Xu{RESET}")
                    print(f"{LG}╚══════════════════════════════════════════════════════════════╝{RESET}")
                else:
                    stats["consecutive_errors"] += 1
                    print(f"{LR}[!] Nhận xu thất bại: {mess} (Lỗi {stats['consecutive_errors']}/{max_errors}){RESET}")
            else:
                stats["consecutive_errors"] += 1
                print(f"{LR}[!] Server không phản hồi (Lỗi {stats['consecutive_errors']}/{max_errors}){RESET}")

            if stats["consecutive_errors"] >= max_errors:
                print(f"\n{LR}[X] TÀI KHOẢN GẶP LỖI {stats['consecutive_errors']} LẦN LIÊN TIẾP. DỪNG TOOL!{RESET}")
                sys.exit(0)

            id_list = []
            countdown(2, "Chờ đợt gom tiếp theo")

    return total_xu


def main():
    banner()
    config = load_config()

    if config:
        print(f"{LC}──────────────────────────────────────────────────────────{RESET}")
        print(f"{LG}[?] Tìm thấy cấu hình từ lần chạy trước:{RESET}")
        masked_token = (config.get('access_token') or '')[:10]
        print(f"    • Access Token : {LY}{masked_token}...{RESET}")
        print(f"    • Nick Chạy    : {LY}{config.get('nick_chay') or 'Mặc định'}{RESET}")
        print(f"    • Delay        : {LY}{config.get('job_delay')}s{RESET} | Gom Xu: {LY}{config.get('gom_xu')}{RESET}")
        choice = input(f"{LC}[>] Bạn có muốn dùng lại cấu hình này không? (y/n): {RESET}").strip().lower()

        if choice == 'y' or choice == '':
            access_token = config.get('access_token')
            nick_chay = config.get('nick_chay', '')
            job_delay = config.get('job_delay', 5)
            gom_xu = config.get('gom_xu', 8)
            max_errors = config.get('max_errors', 5)
        else:
            config = None

    if not config:
        print(f"{LC}─────────────── KHỞI TẠO CẤU HÌNH ───────────────{RESET}")
        access_token = input(f"{LY}[>] Nhập Access Token TTC: {W}").strip()
        if not access_token:
            print(f"{LR}[X] Access Token không được để trống!{RESET}")
            return
        nick_chay = input(f"{LY}[>] Nhập ID/Username TikTok chạy (Để trống nếu dùng mặc định): {W}").strip()

        try:
            job_delay = int(input(f"{LY}[>] Nhập Delay giữa các Job (giây, Mặc định 5s): {W}").strip() or 5)
            gom_xu = int(input(f"{LY}[>] Nhập số lượng Job gom xu (Tối đa 8, Mặc định 8): {W}").strip() or 8)
            if gom_xu > 8 or gom_xu < 1:
                gom_xu = 8
            max_errors = int(input(f"{LY}[>] Số lần lỗi liên tiếp để DỪNG ACC (Mặc định 5): {W}").strip() or 5)
        except ValueError:
            job_delay, gom_xu, max_errors = 5, 8, 5

        save_config({
            "access_token": access_token,
            "nick_chay": nick_chay,
            "job_delay": job_delay,
            "gom_xu": gom_xu,
            "max_errors": max_errors
        })

    phpsessid, username, total_xu = get_cookies(access_token)
    if not phpsessid:
        print(f"\n{LR}[X] Đăng nhập thất bại. Kiểm tra lại Access Token!{RESET}")
        if os.path.exists(CONFIG_FILE):
            os.remove(CONFIG_FILE)
        return

    banner()
    print(f"{LC}══════════════════════════════════════════════════════════{RESET}")
    print(f" {LG}[+] TÀI KHOẢN   : {LY}{BOLD}{username.upper()}{RESET}")
    print(f" {LG}[+] CHẾ ĐỘ      : {LP}{BOLD}VIP -> TỰ ĐỘNG CHUYỂN JOB THƯỜNG{RESET}")
    print(f" {LG}[+] SỐ DƯ ĐẦU   : {LY}{BOLD}{total_xu:,} XU{RESET}")
    print(f" {LG}[+] MÔI TRƯỜNG  : {LP}{'Đa Luồng (' + nick_chay + ')' if nick_chay else 'Mặc Định'}{RESET}")
    print(f"{LC}══════════════════════════════════════════════════════════{RESET}\n")

    stats = {
        "consecutive_errors": 0,
        "vip": 0,
        "normal": 0,
        "total": 0,
    }
    current_mode = "vip"
    normal_cycles_since_vip_check = 0
    vip_recheck_interval = 3  # Sau mỗi 3 vòng quét job thường sẽ kiểm tra lại job VIP

    while True:
        if current_mode == "normal" and normal_cycles_since_vip_check >= vip_recheck_interval:
            normal_cycles_since_vip_check = 0
            print(f"{LC}[*] Kiểm tra lại xem đã có nhiệm vụ VIP mới chưa...{RESET}")
            vip_probe = get_jobs(phpsessid, nick_chay, mode="vip")
            if isinstance(vip_probe, list) and len(vip_probe) > 0:
                current_mode = "vip"
                print(f"{LG}[↑] Đã có job VIP mới, chuyển về chế độ VIP!{RESET}")
                total_xu = run_job_batch(
                    phpsessid, nick_chay, vip_probe, "vip",
                    gom_xu, job_delay, max_errors, total_xu, stats
                )
                continue

        label = ENDPOINTS[current_mode]["label"]
        print(f"{LP}[*] Đang quét hệ thống tìm kiếm nhiệm vụ Theo dõi chéo {label}...{RESET}")
        jobs = get_jobs(phpsessid, nick_chay, mode=current_mode)

        if isinstance(jobs, list) and len(jobs) > 0:
            if current_mode == "normal":
                normal_cycles_since_vip_check += 1
            total_xu = run_job_batch(
                phpsessid, nick_chay, jobs, current_mode,
                gom_xu, job_delay, max_errors, total_xu, stats
            )

        elif isinstance(jobs, dict):
            mess = jobs.get('mess', '')
            print(f"{LY}[!] Thông báo ({label}): {mess or jobs}{RESET}")
            if "cấu hình" in str(mess).lower() or "lỗi" in str(mess).lower():
                stats["consecutive_errors"] += 1
                if stats["consecutive_errors"] >= max_errors:
                    print(f"\n{LR}[X] Lỗi cấu hình Nick TikTok. Dừng Tool!{RESET}")
                    break

            if current_mode == "vip" and is_out_of_jobs(jobs):
                print(f"{LY}[↻] Hết job VIP, tự động chuyển sang lấy job THƯỜNG...{RESET}")
                current_mode = "normal"
                normal_cycles_since_vip_check = 0
                continue

            if current_mode == "normal":
                normal_cycles_since_vip_check += 1
            countdown(10, f"Chờ hệ thống cấp job {label} mới")

        else:
            if current_mode == "vip":
                print(f"{LY}[↻] Tạm hết hoặc không lấy được job VIP, tự động chuyển sang job THƯỜNG...{RESET}")
                current_mode = "normal"
                normal_cycles_since_vip_check = 0
                continue

            normal_cycles_since_vip_check += 1
            countdown(15, f"Tạm hết job {label}, đang nghỉ")


if __name__ == "__main__":
    main()
