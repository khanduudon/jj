"""
Temporary Mail Module - mail.tm
Creates disposable email accounts and waits for OTP verification emails.
"""

import requests
import time
import re
import random
import string
import logging

logger = logging.getLogger(__name__)

MAILTM_BASE = "https://api.mail.tm"


class TempMail:
    """Temporary email using mail.tm API"""

    def __init__(self):
        self.email = None
        self.password = None
        self.token = None
        self.account_id = None

    def create(self):
        """Create a temporary email account"""
        try:
            # Get available domains
            resp = requests.get(f"{MAILTM_BASE}/domains", timeout=10)
            resp.raise_for_status()
            data = resp.json()

            if isinstance(data, dict) and "hydra:member" in data:
                domains = [d["domain"] for d in data["hydra:member"]]
            elif isinstance(data, list):
                domains = [d["domain"] for d in data]
            else:
                domains = [d["domain"] for d in data.get("hydra:member", [])]

            if not domains:
                logger.error("No domains available")
                return None

            domain = domains[0]
            username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=12))
            self.email = f"{username}@{domain}"
            self.password = ''.join(random.choices(string.ascii_letters + string.digits, k=16))

            # Create account
            resp = requests.post(
                f"{MAILTM_BASE}/accounts",
                json={"address": self.email, "password": self.password},
                timeout=15
            )
            resp.raise_for_status()
            self.account_id = resp.json().get("id")

            # Get auth token
            token_resp = requests.post(
                f"{MAILTM_BASE}/token",
                json={"address": self.email, "password": self.password},
                timeout=15
            )
            token_resp.raise_for_status()
            self.token = token_resp.json().get("token")

            logger.info(f"Temp email created: {self.email}")
            return self.email

        except Exception as e:
            logger.error(f"Failed to create temp email: {e}")
            return None

    def get_messages(self):
        """Get all messages in the inbox"""
        if not self.token:
            return []
        try:
            resp = requests.get(
                f"{MAILTM_BASE}/messages",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, dict) and "hydra:member" in data:
                return data["hydra:member"]
            return data if isinstance(data, list) else []
        except Exception as e:
            logger.error(f"Failed to get messages: {e}")
            return []

    def get_message_content(self, msg_id):
        """Get full content of a specific message"""
        if not self.token:
            return None
        try:
            resp = requests.get(
                f"{MAILTM_BASE}/messages/{msg_id}",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"Failed to get message content: {e}")
            return None

    def wait_for_otp(self, max_wait=120, poll_interval=5):
        """
        Wait for OTP verification email and extract the 6-digit code.
        Returns the OTP code string or None.
        """
        logger.info(f"Waiting for OTP email at {self.email} (max {max_wait}s)")
        start = time.time()

        while time.time() - start < max_wait:
            try:
                messages = self.get_messages()
            except Exception as e:
                logger.error(f"Error fetching messages: {e}")
                messages = []

            for msg in messages:
                subject = msg.get("subject", "") or ""
                from_addr = msg.get("from", {}) or {}
                if isinstance(from_addr, dict):
                    from_str = from_addr.get("address", "") or ""
                else:
                    from_str = str(from_addr)

                # Also check "from" as string
                if not from_str:
                    from_str = str(msg.get("from", ""))

                is_privy = "privy" in from_str.lower() or "privy" in subject.lower()
                is_verification = (
                    "verif" in subject.lower() or
                    "code" in subject.lower() or
                    "confirm" in subject.lower() or
                    "otp" in subject.lower() or
                    "log in" in subject.lower() or
                    "sign in" in subject.lower()
                )

                if is_privy or is_verification:
                    # Get full message
                    msg_id = msg.get("id")
                    if msg_id:
                        content = self.get_message_content(msg_id)
                    else:
                        content = msg

                    if content:
                        otp = self._extract_otp(content)
                        if otp:
                            logger.info(f"Found OTP: {otp}")
                            return otp

            time.sleep(poll_interval)

        logger.warning(f"Timed out waiting for OTP at {self.email}")
        return None

    def _extract_otp(self, message):
        """Extract 6-digit OTP code from email content"""
        # Combine all text fields
        text_parts = []
        for field in ["text", "html", "body", "mail_body", "mail_html", "content", "bodyHtml", "bodyText"]:
            val = message.get(field, "")
            if val:
                if isinstance(val, (list, dict)):
                    text_parts.append(str(val))
                else:
                    text_parts.append(str(val))

        # Also check intro/excerpt/subject
        for field in ["intro", "excerpt", "subject"]:
            val = message.get(field, "")
            if val:
                if isinstance(val, (list, dict)):
                    text_parts.append(str(val))
                else:
                    text_parts.append(str(val))

        full_text = "\n".join(text_parts)

        if not full_text.strip():
            return None

        # Pattern 1: 6 consecutive digits preceded by keywords
        patterns = [
            r'(?:code|otp|verification|pin|verify|your)\s*(?:is|:)?\s*(\d{6})',
            r'(?:code|otp|verification|pin|verify)[:\s]*(\d{6})',
            r'\b(\d{6})\b',  # Any 6-digit number
        ]

        for pattern in patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            if matches:
                return matches[0]

        return None

    def cleanup(self):
        """Delete the temporary email account"""
        if self.token and self.account_id:
            try:
                requests.delete(
                    f"{MAILTM_BASE}/accounts/{self.account_id}",
                    headers={"Authorization": f"Bearer {self.token}"},
                    timeout=10
                )
                logger.info(f"Cleaned up temp mail: {self.email}")
            except Exception as e:
                logger.error(f"Failed to cleanup: {e}")


if __name__ == "__main__":
    mail = TempMail()
    email = mail.create()
    print(f"Created: {email}")
    if email:
        print("Waiting 60s for any email...")
        msgs = mail.get_messages()
        print(f"Messages: {len(msgs)}")
    mail.cleanup()
