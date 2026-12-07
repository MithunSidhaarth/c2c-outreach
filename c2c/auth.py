"""LinkedIn session handling.

Live mode drives a real browser login with Selenium. Mock mode skips the
browser entirely and lets the rest of the pipeline run against sample data,
which is how demos and tests work without touching a real account.
"""
import time

from .config import Config


class LinkedInSession:
    LOGIN_URL = "https://www.linkedin.com/login"
    FEED_URL = "https://www.linkedin.com/feed/"

    def __init__(self, config: Config, mock: bool = False, headless: bool = True):
        self.config = config
        self.mock = mock
        self.headless = headless
        self.driver = None

    def login(self):
        """Open a session. In mock mode this is a no-op."""
        if self.mock:
            print("[auth] mock mode, skipping LinkedIn login")
            return self
        self.config.require_linkedin()
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager

        opts = Options()
        if self.headless:
            opts.add_argument("--headless=new")
        opts.add_argument("--no-sandbox")
        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()), options=opts
        )
        self.driver.get(self.LOGIN_URL)
        time.sleep(2)
        self.driver.find_element(By.ID, "username").send_keys(self.config.linkedin_email)
        self.driver.find_element(By.ID, "password").send_keys(self.config.linkedin_password)
        self.driver.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
        time.sleep(4)
        if "checkpoint" in self.driver.current_url or "challenge" in self.driver.current_url:
            raise RuntimeError(
                "LinkedIn asked for a verification challenge. "
                "Log in manually once and rerun, or use mock mode."
            )
        print("[auth] logged in to LinkedIn")
        return self

    def get(self, url):
        if self.mock:
            raise RuntimeError("mock session cannot fetch live pages")
        self.driver.get(url)
        time.sleep(3)
        return self.driver.page_source

    def close(self):
        if self.driver:
            self.driver.quit()
            self.driver = None

    def __enter__(self):
        return self.login()

    def __exit__(self, *exc):
        self.close()
