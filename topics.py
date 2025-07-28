from utils import get_logger
from random import randint 
from bs4 import BeautifulSoup


class Topic:
    # SELECTORS
    COMMUNITIES_BUTTON = 'button:has-text("Communities")'
    ALL_TOPICS = '//ul[contains(@class, "slds-list_vertical")]//span[normalize-space(text())="All Topics"]'
    
    def __init__(self, logger: object):
        self.logger = logger

    def select_topic(self, page: object):
        
        # Click 'Communities' button on navigation bar
        self.logger.debug("Clicking on 'Communities' button...")
        communities_btn = page.locator(Topic.COMMUNITIES_BUTTON)
        communities_btn.wait_for(state="visible", timeout=randint(5000, 7000))
        communities_btn.click()
        
        # Click on all topics button
        self.logger.debug("Clicking on 'All Topics' button...")
        all_topics = page.locator(Topic.ALL_TOPICS)
        all_topics.wait_for(state="visible", timeout=randint(5000, 7000))
        all_topics.click()
        
        self.logger.debug("Waiting for topics table to load...")
        page.wait_for_selector('table')
        
        # choose and click <a> href from trending topics
        
        # choose one <a> tag and click()
        
        # Choose one of the 3 latest post
        
        # insert in database the link, title, published, created, text, author
        
    def post_topic(self, page: object):
        
        pass 
        # pull from database
        
        # Ask to LLM 
        
        # post the answer from LLM
        
    
if __name__ == '__main__':
    
    logger = get_logger("topics.log", disable_level=None)