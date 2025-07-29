from utils import get_logger
from random import randint 
from bs4 import BeautifulSoup
from typing import Dict

class Topic:
    # SELECTORS
    COMMUNITIES_BUTTON = 'button:has-text("Communities")'
    ALL_TOPICS = '//ul[contains(@class, "slds-list_vertical")]//span[normalize-space(text())="All Topics"]'
    TRENDING_TOPICS_LIST = '//ul[contains(@class, "topicList")]'
    TRENDING_TOPICS = '//li[@class="topicItem"]'
    
    
    def __init__(self, logger: object):
        self.logger = logger

    def _select_communities_section(self, page: object):
        
        self.logger.debug("Clicking on 'Communities' section...")
        communities_btn = page.locator(Topic.COMMUNITIES_BUTTON)
        communities_btn.wait_for(state="visible", timeout=randint(5000, 7000))
        communities_btn.click()

    def _select_all_topics_section(self, page: object):
        
        self.logger.debug("Clicking on 'All Topics' section...")
        all_topics = page.locator(Topic.ALL_TOPICS)
        all_topics.wait_for(state="visible", timeout=randint(5000, 7000))
        all_topics.click()
    
    def _select_random_trending_topic(self, page: object):
        
        self.logger.debug("Clicking on a trending topic...")
        page.wait_for_selector(Topic.TRENDING_TOPICS_LIST)
        
        # Locate all topic links
        topic_links = page.locator(Topic.TRENDING_TOPICS)
        
        count = topic_links.count()
        if count == 0:
            self.logger.warning("No trending topics found to click.")
        self.logger.debug(f"Found {count} trending topics...")
        
        random_index = randint(1, count - 1)
        chosen_topic = topic_links.nth(random_index)
        topic_text = chosen_topic.inner_text()
        
        self.logger.info(f"Clicking on topic: {topic_text}...")
        chosen_topic.click()        
    
    def trending_topics(self, page: object):
        
        # Click 'Communities' button on navigation bar
        self._select_communities_section(page)
        
        # Click on all topics button
        self._select_all_topics_section(page)
        
        self.logger.debug("Waiting for topics table to load...")
        page.wait_for_selector('table')
        
        # Click in a randomly trending topic
        self._select_random_trending_topic(page)
        
        page.wait_for_load_state('domcontentloaded')
        
    def post_topic(self, page: object):
        
        pass 
        # pull from database
        
        # Ask to LLM 
        
        # post the answer from LLM
        

class Question:
    # SELECTORS
    TAB_BAR = '//div[@class="uiTabBar"]'
    SORT_BUTTON = '//button[contains(@id, "combobox-button-")]'
    LATEST_POST = '//lightning-base-combobox-item//span[@title="Latest Posts"]'
    QUESTIONS = '//li[@class="compactFeedListItem"]'
    ARTICLE = 'article.cuf-feedElement.cuf-feedItem'
    AUTHOR = 'a.cuf-entityLink'
    DESCRIPTION = '.cuf-body.cuf-questionTitle span.uiOutputText'
    PUBLISHED = '.cuf-subPreamble a.cuf-timestamp'
    TAG_TOPIC = '.topicName'
    QUESTION_LINK = '.cuf-subPreamble a.cuf-timestamp'
    
    def __init__(self, logger: object):
        self.logger = logger 
    
    @staticmethod
    def is_answered(question_chosen: object) -> bool:
        
        return question_chosen.locator("feeds_metrics-answered").count() > 0
    
    @staticmethod
    def get_data(page: object) -> Dict[str, str]:
        
        page.wait_for_timeout(randint(5000, 10000))
        
        # Locate the article by data-id attribute
        article = page.query_selector(Question.ARTICLE)

        # Extract author
        author = article.query_selector(Question.AUTHOR).inner_text().strip()

        # Extract description (including line breaks)
        description = article.query_selector(Question.DESCRIPTION).inner_text().strip()

        # Extract published date (title attribute)
        published_date = article.query_selector(Question.PUBLISHED).get_attribute('title')

        # Extract tag topic
        tag_topic = article.query_selector(Question.TAG_TOPIC).inner_text().strip()

        # Extract URL (relative link)
        url = article.query_selector(Question.QUESTION_LINK).get_attribute('href')

        return {
            "author": author,
            "description": description,
            "published_date": published_date,
            "tag_topic": tag_topic,
            "url": url,
        }
        
    def _sort_by_latest_posts(self, page: object):
        
        self.logger.debug("Sorting posts...")
        sort_button = page.locator(Question.SORT_BUTTON)
        sort_button.click()
        
        dropdown = page.get_by_role("listbox", name="Sort by:")
        dropdown.wait_for(state="visible", timeout=5000)
        
        # Locate the option "Latest Posts"
        latest_option = page.locator(Question.LATEST_POST)

        # Click it
        latest_option.click()
    
    def _select_question_unanswered(self, page: object) -> Dict[str, str]:
        
        # Locate all topic links
        questions = page.locator(Question.QUESTIONS)
        
        count = questions.count()
        if count == 0:
            self.logger.warning("No trending topics found to click.")
            return None 
        
        for _ in range(5): 
            random_index = randint(0, count - 1)
            chosen_question = questions.nth(random_index)
            
            if not Question.is_answered(chosen_question):
                question_text = chosen_question.inner_text()
                self.logger.info(f"Choose question: {question_text}")
                
                with page.expect_navigation():
                    chosen_question.click()
                    data = Question.get_data(page)
                
                return data
        
        self.logger.warning("No unanswered question found after several attempts.")
        return None 
    
    def question(self, page: object):
        
        page.wait_for_selector(Question.TAB_BAR)
        
        # Sort posts
        self._sort_by_latest_posts(page)
        
        # Select an unaswered question
        data = self._select_question_unanswered(page)
        print(data)
        # insert into database
    
   
if __name__ == '__main__':
    
    logger = get_logger("topics.log", disable_level=None)
    
    #TODO Database script
    #TODO PostTopic
    #TODO LLM request<->response script
    
    