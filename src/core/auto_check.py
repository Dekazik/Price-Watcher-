import time
from core.monitor import check_all_products

CHECK_INTERVAL = 10 * 60


def auto_check():
    while True:
        time.sleep(CHECK_INTERVAL)
        try:
            check_all_products()
        except Exception as e:
            print(f"⚠️  Auto-check error: {e}")
