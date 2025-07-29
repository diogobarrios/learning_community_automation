from utils import get_logger
from random import randint
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv, find_dotenv
import os


class CredentialsException(Exception):
    pass


class LoginException(Exception):
    pass


class Login:
    # SELECTORS
    PARENT_LOGIN = '//div[@class="login"]'
    CHILD_LOGIN = '//a[@class="login-link"]'
    EMAIL_SELECTOR = '//input[starts-with(@id, "input") and @type="text"]'
    EMAIL_SELECTOR_OUTSIDE = '//div[@class="auth-content"]'
    BUTTON_NEXT_PARENT_SELECT = '//div[@class="o-form-button-bar"]'
    BUTTON_NEXT_SELECTOR = '//input[@class="button button-primary"]'
    PASSWORD_PARENT_SELECTOR = '//span[@data-se="o-form-input-credentials.passcode"]'
    PASSWORD_CHILD_SELECTOR = '//input[starts-with(@id, "input") and contains(@class, "password-with-toggle")]'
    LOGIN_SUBMIT_SELECTOR = '//input[@class="button button-primary"]'
    USER_SECTION = (
        '//div[@class="slds-var-p-horizontal_large slds-var-p-vertical_medium"]'
    )

    def __init__(
        self,
        logger: object,
        username: Optional[str] = None,
        password: Optional[str] = None,
        headless: bool = True,
        ):
        self.logger = logger
        self._load_env('.env')
        self.headless = headless
        Login._USERNAME = (
            username if username else os.getenv("USERNAME")
        )
        Login._PASSWORD = (
            password if password else os.getenv("PASSWORD")
        )
        logger.debug(
            f"Loaded: username: {bool(self._USERNAME)}, password: {bool(self._PASSWORD)}"
        )

    def _load_env(self, target: str = None) -> None:
        try:
            env_path = find_dotenv(target)
            env_loaded = load_dotenv(env_path)

            if not env_loaded:
                self.logger.critical(".env file not loaded.")
                return None

            self.logger.debug(f".env file loaded from {env_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to load .env file - {e}")
            return None

    def __login_button(self, page: object) -> None:
        parent_login = page.locator(Login.PARENT_LOGIN)
        login = parent_login.locator(Login.CHILD_LOGIN)
        login.click()
        page.wait_for_timeout(randint(2000, 3000))
        self.logger.debug("Clicked on login button...")

    def __locate_email_textbox_input_username(self, page: object) -> None:
        page.wait_for_selector(Login.EMAIL_SELECTOR)
        email_input = page.locator(Login.EMAIL_SELECTOR)
        email_input.click()
        self.logger.debug("Clicked on email textbox...")
        page.wait_for_timeout(randint(5000, 6000))
        email_input.fill(Login._USERNAME.strip())
        self.logger.debug("Inserted username on email textbox...")
        page.wait_for_timeout(randint(4000, 6000))
        page.click(Login.EMAIL_SELECTOR_OUTSIDE)
        self.logger.debug("Clicked ouside the email textbox...")

    def __locate_next_button(self, page: object) -> None:
        next = page.locator(Login.BUTTON_NEXT_PARENT_SELECT)
        next.locator(Login.BUTTON_NEXT_SELECTOR)
        page.click(Login.BUTTON_NEXT_SELECTOR)
        page.wait_for_timeout(randint(6000, 8000))
        self.logger.debug("Clicked on the next button...")

    def __locate_password_textbox_input_password(self, page: object) -> None:
        page.wait_for_selector(Login.PASSWORD_PARENT_SELECTOR)
        parent = page.locator(Login.PASSWORD_PARENT_SELECTOR)
        password_input = parent.locator(Login.PASSWORD_CHILD_SELECTOR)
        password_input.fill(Login._PASSWORD.strip())
        page.wait_for_timeout(randint(4000, 5000))
        self.logger.debug("Inserted password on the password textbox...")

    def __submit_button(self, page: object) -> None:
        login = page.locator(Login.LOGIN_SUBMIT_SELECTOR)
        login.click()
        page.wait_for_selector(Login.USER_SECTION)
        page.wait_for_timeout(randint(10000, 15000))
        self.logger.debug("Clicked on the Submit button...")

    def login(self, page: object) -> None:
        current_date = datetime.now().date().strftime("%Y-%m-%d")
        self.logger.info(
            f"Starting login community learning process for username {self._USERNAME} @ {current_date}"
        )

        if not all([self._USERNAME, self._PASSWORD]):
            raise CredentialsException("Username/password not loaded.")

        try:
            # Click login button
            self.__login_button(page)

            # Locate email textbox and input username
            self.__locate_email_textbox_input_username(page)

            # Locate 'Next' button
            self.__locate_next_button(page)

            # Locate password textbox and input password
            self.__locate_password_textbox_input_password(page)

            # Login
            self.__submit_button(page)

            self.logger.info(
                f"Sucessfully logged in Cisco Community Learning for username {self._USERNAME}"
            )

        except LoginException as e:
            self.logger.error(f"Failed to login for username {self._USERNAME} - {e}")


class Logout(Login):
    # SELECTORS
    PROFILE_SECTION = '//a[@class="trigger-link  "]'
    LOGOUT_SELECTOR = '//li[contains(@class, "logOut")]/a[@title="Logout"]'
    
    def __init__(self, logger: object):
        self.logger = logger
        super().__init__(logger=self.logger)
    
    def logout(self, page: object) -> None:
        
        # Click on the profile
        profile = page.locator(Logout.PROFILE_SECTION)
        profile.click()
        self.logger.debug(f"Located the Profile for {self._USERNAME}")
        
        # Find logout button
        logout = page.locator(self.LOGOUT_SELECTOR)
        logout.click()
        self.logger.debug("Located the Menu List > Logout button...")

        self.logger.info(
            f"Sucessfully logged out Cisco Community Learning for username {self._USERNAME}"
        )

if __name__ == '__main__':
    
    logger = get_logger("authentication.log", disable_level=None)