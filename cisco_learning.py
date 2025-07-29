from utils import get_logger
from playwright.sync_api import sync_playwright
from random import randint
from typing import Optional 

from authentication import Login, Logout
from topics import Topic, Question


class CiscoLearning(Login):
    LOGIN_URL = 'https://learningnetwork.cisco.com/s/'
    
    # SELECTORS
    COOKIE_BANNER = '//button[@id="onetrust-reject-all-handler"]'
    
    def __init__(self, logger: object, username: Optional[str] = None, password: Optional[str] = None, headless: bool = True):
        self.logger = logger
        self.headless = headless
        Login.__init__(self, logger=self.logger, username=username, password=password, headless=self.headless)
    
    def __browser_settings(self, pw: object) -> object:
        # Launch firefox in headless mode
        browser = pw.firefox.launch(headless=self.headless)
        
        # Create a new context with the saved storage state.
        context = browser.new_context(viewport={"width": 2560, "height": 1600})
        return context

    def __page_settings(self, browser: object) -> object:
        page = browser.new_page()
        # Set random headers to make it harder to detect the bot
        page.set_extra_http_headers(
            headers={
                "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:133.0) Gecko/20100101 Firefox/133.0",
            }
        )
        page.set_default_timeout(90000)

        return page

    def __cookies_banner(self, page: object) -> None:
        """
        Reject cookies optimization by clicking on the button.

        Arguments:
            page (object): Playwright page object.
        """
        # Locate the alert dialog containing the cookies banner
        alert_element = page.get_by_role("dialog")
        if alert_element:
            # Locate the button to reject cookies
            cookies_btn = page.locator(CiscoLearning.COOKIE_BANNER)

            # Click the button to close the alert dialog
            self.logger.info("Rejecting cookies banner...")
            cookies_btn.click()

    def learning_community(self):
        try:
            with sync_playwright() as pw:
                browser = self.__browser_settings(pw)

                page = self.__page_settings(browser)

                page.goto(CiscoLearning.LOGIN_URL, wait_until="load")

                # Wait for page to load
                page.wait_for_timeout(randint(1000, 2000))

                # Click on the cookie banner
                self.__cookies_banner(page)

                # Login cisco community page
                self.login(page)

                # Get a question from a random topic
                topic = Topic(logger=self.logger)
                topic.trending_topics(page)

                # Choose a question from the topic choosen
                question = Question(logger=self.logger)
                question.question(page)
                
                page.wait_for_timeout(randint(5000, 10000))
                # Post the response for that topic
                #self.post_topic(page)
                
                # Logout cisco community page
                logout = Logout(logger=self.logger)
                logout.logout(page)

        except Exception as e:
            logger.exception(
                f"Failed to login cisco communtiy learning for username {self._USERNAME} - {e}"
            )


if __name__ == '__main__':
    
    logger = get_logger('cisco_learning.log', disable_level=None)
    learning = CiscoLearning(logger=logger, headless=False)
    learning.learning_community()
