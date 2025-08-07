from playwright.async_api import async_playwright
from random import randint
from typing import Optional 

from libs.authentication import Login, Logout
from libs.topics import Topic, GetQuestion, PostAnswer
from libs.llm import LLM


class CiscoLearning(Login):
    LOGIN_URL = 'https://learningnetwork.cisco.com/s/'
    
    # SELECTORS
    COOKIE_BANNER = '//button[@id="onetrust-reject-all-handler"]'
    
    def __init__(self, logger: object, username: Optional[str] = None, password: Optional[str] = None, headless: bool = True):
        self.logger = logger
        self.headless = headless
        Login.__init__(self, logger=self.logger, username=username, password=password, headless=self.headless)
    
    async def _browser_settings(self, pw: object) -> object:
        # Launch firefox in headless mode
        browser = await pw.firefox.launch(headless=self.headless)
        
        # Create a new context with the saved storage state.
        context = await browser.new_context(viewport={"width": 2560, "height": 1600})
        return context

    async def _page_settings(self, browser: object) -> object:
        page = await  browser.new_page()
        # Set random headers to make it harder to detect the bot
        await page.set_extra_http_headers(
            headers={
                "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:133.0) Gecko/20100101 Firefox/133.0",
            }
        )
        page.set_default_timeout(90000)

        return page

    async def _cookies_banner(self, page: object) -> None:
        """
        Reject cookies optimization by clicking on the button.

        Arguments:
            page (object): Playwright page object.
        """
        try:
            await page.wait_for_selector('//div[@role="dialog"]', timeout=3000)
            cookies_btn = page.locator(CiscoLearning.COOKIE_BANNER)
            self.logger.info("Rejecting cookies banner...")
            await cookies_btn.click()
            
        except Exception:
            self.logger.info("No cookies banner detected.")

    async def learning_community(self):
        try:
            async with async_playwright() as pw:
                browser = await self._browser_settings(pw)

                page = await self._page_settings(browser)

                await page.goto(CiscoLearning.LOGIN_URL, wait_until="load")

                # Wait for page to load
                await page.wait_for_timeout(randint(1000, 2000))

                # Click on the cookie banner
                await self._cookies_banner(page)

                # Login cisco community page
                await self.login(page)

                # Get a question from a random topic
                topic = Topic(logger=self.logger)
                await topic.trending_topics(page)

                # Choose a question from the topic choosen
                question_scraper = GetQuestion(logger=self.logger)
                question = await question_scraper.question(page)
                 
                #Ask for an answer to LLM
                llm = LLM(logger=self.logger)
                question = await llm.llm(question)

                # Post the answer linked with question
                post_answer = PostAnswer(logger=self.logger)
                await post_answer.answer(page, question)
                
                # Logout cisco community page
                logout = Logout(logger=self.logger)
                await logout.logout(page)
            
        except Exception as e:
            self.logger.exception(
                f"Failed to login cisco communtiy learning for username {self._USERNAME} - {e}"
            )



#TODO #4 view to have a stats from the bot and below a minimal table of bot logs activity 