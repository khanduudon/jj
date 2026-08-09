"""
Xento.org Account Creator - Quick Account Creation (Non-Telegram)
Use this for testing or creating accounts directly from CLI.
"""

import asyncio
import sys
import logging
import time
from datetime import datetime

from temp_mail import TempMail
from xento_signup import XentoSignup

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def create_account(referral_code: str = None):
    """Create a single xento.org account"""
    temp_mail = TempMail()
    signup = XentoSignup(headless=True)

    try:
        # Step 1: Create temp email
        print("\n" + "=" * 50)
        print("  Xento.org Account Creator")
        print("=" * 50)

        email = temp_mail.create()
        if not email:
            print("❌ Failed to create temporary email!")
            return None

        print(f"\n✅ Step 1: Email created: {email}")

        # Step 2: Launch browser
        print("⏳ Step 2: Launching browser...")
        await signup.start()

        # Step 3: Navigate and sign in
        url = "https://xento.org"
        if referral_code:
            import re
            match = re.search(r'[?&]ref=([2-9A-HJ-NP-Za-hj-np-z]{8})', referral_code)
            if match:
                code = match.group(1).upper()
            else:
                code = referral_code.strip().upper()
            url = f"https://xento.org/?ref={code}"
            print(f"🔗 Using referral: {code}")

        print(f"⏳ Step 3: Navigating to {url}...")
        await signup.page.goto(url, wait_until="networkidle", timeout=30000)
        await asyncio.sleep(3)

        # Click sign-in
        print("⏳ Clicking sign-in button...")
        signin_ok = await signup._click_signin()
        if not signin_ok:
            print("❌ Could not find sign-in button!")
            await signup.take_screenshot(f"/tmp/xento_fail_{int(time.time())}.png")
            return None

        await asyncio.sleep(2)

        # Enter email
        print(f"⏳ Entering email: {email}")
        email_ok = await signup._enter_email(email)
        if not email_ok:
            print("❌ Could not enter email!")
            return None

        await asyncio.sleep(2)

        # Step 4: Wait for OTP
        print("⏳ Step 4: Waiting for OTP email (max 120s)...")
        print("   Checking inbox...")

        otp_code = temp_mail.wait_for_otp(max_wait=120, poll_interval=5)

        if not otp_code:
            print("❌ Could not auto-detect OTP!")
            # Ask user for manual input
            otp_code = input("📧 Enter OTP manually (6 digits): ").strip()

        if not otp_code or len(otp_code) != 6:
            print("❌ Invalid OTP!")
            return None

        print(f"✅ OTP found: {otp_code}")

        # Enter OTP
        print("⏳ Step 5: Entering OTP...")
        otp_ok = await signup._enter_otp(otp_code)
        if not otp_ok:
            print("❌ Could not enter OTP!")
            return None

        await asyncio.sleep(3)

        # Handle referral
        print("⏳ Handling referral prompt...")
        await signup._handle_referral_prompt(referral_code)
        await asyncio.sleep(2)

        # Check login
        logged_in = await signup._check_logged_in()

        result = {
            "email": email,
            "otp": otp_code,
            "referral_used": referral_code,
            "success": logged_in,
            "created_at": datetime.now().isoformat(),
        }

        print("\n" + "=" * 50)
        if logged_in:
            print("🎉 ACCOUNT CREATED SUCCESSFULLY!")
        else:
            print("⚠️  Account status uncertain (may still be valid)")
        print("=" * 50)
        print(f"📧 Email: {email}")
        print(f"🔗 Referral: {referral_code or 'None'}")
        print(f"✅ Logged in: {logged_in}")
        print("=" * 50)

        return result

    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.error(f"Account creation failed: {e}", exc_info=True)
        return None

    finally:
        await signup.close()
        temp_mail.cleanup()


async def batch_create(count: int = 1, referral_code: str = None):
    """Create multiple accounts"""
    results = []
    for i in range(count):
        print(f"\n{'='*50}")
        print(f"  Creating account {i+1}/{count}")
        print(f"{'='*50}")

        result = await create_account(referral_code)
        if result:
            results.append(result)
        else:
            print(f"⚠️ Account {i+1} failed, continuing...")

        # Cool down between accounts
        if i < count - 1:
            print("⏳ Waiting 10 seconds before next account...")
            await asyncio.sleep(10)

    print(f"\n{'='*50}")
    print(f"  Results: {len(results)}/{count} accounts created")
    print(f"{'='*50}")

    return results


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Xento.org Account Creator")
    parser.add_argument("--referral", "-r", help="Referral code or URL")
    parser.add_argument("--count", "-n", type=int, default=1, help="Number of accounts")
    parser.add_argument("--no-headless", action="store_true", help="Show browser window")

    args = parser.parse_args()

    if args.count > 1:
        asyncio.run(batch_create(args.count, args.referral))
    else:
        asyncio.run(create_account(args.referral))


if __name__ == "__main__":
    main()
