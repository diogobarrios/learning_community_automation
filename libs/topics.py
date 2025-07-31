from random import randint 
from typing import Dict
from datetime import datetime
from learning_app.models import Question
from asgiref.sync import sync_to_async

from libs.utilities import get_logger

class Topic:
    # SELECTORS
    COMMUNITIES_BUTTON = 'button:has-text("Communities")'
    ALL_TOPICS = '//ul[contains(@class, "slds-list_vertical")]//span[normalize-space(text())="All Topics"]'
    TRENDING_TOPICS_LIST = '//ul[contains(@class, "topicList")]'
    TRENDING_TOPICS = '//li[@class="topicItem"]'
 
    def __init__(self, logger: object):
        self.logger = logger

    async def _select_communities_section(self, page: object):
        
        self.logger.debug("Clicking on 'Communities' section...")
        communities_btn = page.locator(Topic.COMMUNITIES_BUTTON)
        await communities_btn.wait_for(state="visible", timeout=randint(5000, 7000))
        await communities_btn.click()

    async def _select_all_topics_section(self, page: object):
        
        self.logger.debug("Clicking on 'All Topics' section...")
        all_topics = page.locator(Topic.ALL_TOPICS)
        await all_topics.wait_for(state="visible", timeout=randint(5000, 7000))
        await all_topics.click()
    
    async def _select_random_trending_topic(self, page: object):
        
        self.logger.debug("Clicking on a trending topic...")
        await  page.wait_for_selector(Topic.TRENDING_TOPICS_LIST)
        
        # Locate all topic links
        topic_links = page.locator(Topic.TRENDING_TOPICS)
        
        count = await topic_links.count()
        if count == 0:
            self.logger.warning("No trending topics found to click.")
        self.logger.debug(f"Found {count} trending topics...")
        
        random_index = randint(1, count - 1)
        chosen_topic = topic_links.nth(random_index)
        topic_text = await chosen_topic.inner_text()
        
        self.logger.info(f"Clicking on topic: {topic_text}...")
        await chosen_topic.click()        
    
    async def trending_topics(self, page: object):
        
        # Click 'Communities' button on navigation bar
        await self._select_communities_section(page)
        
        # Click on all topics button
        await self._select_all_topics_section(page)
        
        self.logger.debug("Waiting for topics table to load...")
        await  page.wait_for_selector('table')
        
        # Click in a randomly trending topic
        await self._select_random_trending_topic(page)
        
        await page.wait_for_load_state('domcontentloaded')


class GetQuestion:
    # SELECTORS
    TAB_BAR = '//div[@class="uiTabBar"]'
    SORT_BUTTON = '//button[contains(@id, "combobox-button-")]'
    LATEST_POST = '//lightning-base-combobox-item//span[@title="Latest Posts"]'
    QUESTIONS = '//li[@class="compactFeedListItem"]'
    ARTICLE = 'article.cuf-feedElement.cuf-feedItem'
    AUTHOR = 'a.cuf-entityLink'
    TITLE = '.cuf-body.cuf-questionTitle span.uiOutputText'
    DESCRIPTION = '.cuf-body.cuf-questionBody div.cuf-feedBodyText'
    PUBLISHED = '.cuf-subPreamble a.cuf-timestamp'
    TAG_TOPIC = '.topicName'
    QUESTION_LINK = '.cuf-subPreamble a.cuf-timestamp'
    
    def __init__(self, logger: object):
        self.logger = logger 
    
    @staticmethod
    async def is_answered(question_chosen: object) -> bool:
        
        return await question_chosen.locator("feeds_metrics-answered").count() > 0
    
    @staticmethod
    async def get_data(page: object) -> Dict[str, str]:
        
        await page.wait_for_timeout(randint(5000, 10000))
        
        # Locate the article by data-id attribute
        article = await page.query_selector(GetQuestion.ARTICLE)

        # extract each element
        author_element = await article.query_selector(GetQuestion.AUTHOR)
        author = (await author_element.inner_text()).strip() if author_element else ""

        title_element = await article.query_selector(GetQuestion.TITLE)
        title = (await title_element.inner_text()).strip() if title_element else ""

        description_element = await article.query_selector(GetQuestion.DESCRIPTION)
        description = (await description_element.inner_text()).strip() if description_element else ""

        published_element = await article.query_selector(GetQuestion.PUBLISHED)
        published_date = await published_element.get_attribute("title") if published_element else ""

        tag_topic_element = await article.query_selector(GetQuestion.TAG_TOPIC)
        tag_topic = (await tag_topic_element.inner_text()).strip() if tag_topic_element else ""

        url_element = await article.query_selector(GetQuestion.QUESTION_LINK)
        url = await url_element.get_attribute("href") if url_element else ""

        return {
            "author": author,
            "title": title,
            "description": description,
            "published_date": published_date,
            "tag_topic": tag_topic,
            "url": url,
        }
        
    async def _sort_by_latest_posts(self, page: object):
        
        self.logger.debug("Sorting posts...")
        sort_button = page.locator(GetQuestion.SORT_BUTTON)
        await sort_button.click()
        
        dropdown = page.get_by_role("listbox", name="Sort by:")
        await dropdown.wait_for(state="visible", timeout=5000)
        
        # Locate the option "Latest Posts"
        latest_option = page.locator(GetQuestion.LATEST_POST)

        # Click it
        await latest_option.click()
    
    async def _select_question_unanswered(self, page: object) -> Dict[str, str]:
        
        # Locate all topic links
        questions = page.locator(GetQuestion.QUESTIONS)
        
        count = await questions.count()
        if count == 0:
            self.logger.warning("No trending topics found to click.")
            return None 
        
        for _ in range(5): 
            random_index = randint(0, count - 1)
            chosen_question = questions.nth(random_index)
            
            if not await GetQuestion.is_answered(chosen_question):
                question_text = await chosen_question.inner_text()
                self.logger.info(f"Choose question: {question_text}")
                
                async with page.expect_navigation():
                    await chosen_question.click()
                    data = await GetQuestion.get_data(page)
                
                return data
        
        self.logger.warning("No unanswered question found after several attempts.")
        return None 
    
    async def question(self, page: object) -> str:
        
        ### HELPER FUNCTION ###
        def clean_date(raw_date: str):
            
            formats = [
                '%b %d, %Y, %I:%S %p',
                '%B %d, %Y, %I:%S %p',
            ]
            if not raw_date:
                return None 
            
            for format in formats:
                try:
                    return datetime.strptime(raw_date, format)
                except ValueError:
                    continue
            
            return raw_date 
        
        
        await page.wait_for_selector(GetQuestion.TAB_BAR)
        
        # Sort posts
        await self._sort_by_latest_posts(page)
        
        # Select an unaswered question
        data = await self._select_question_unanswered(page)
        if not data:
            self.logger.warning("No questions available. Terminating.")
            return None 
        self.logger.debug(f"Question data returned succesfully: {data}")
        
        # Cleaning date
        data['published_date'] = clean_date(data.get('published_date'))
        
        # cleaning url 
        data['url'] = "https://learningnetwork.cisco.com" + data.get('url')
        
        # Insert into DB
        # await sync_to_async(Question.objects.create)(
        #     title=data.get('title'),
        #     author=data.get('author'),
        #     published_date=data.get('published_date'),
        #     topic=data.get('tag_topic'),
        #     description=data.get('description'),
        #     link=data.get('url'),
        # )
        return data.get('author')

class PostAnswer(GetQuestion):
    # SELECTORS
    ANSWER_BUTTON = '//button[contains(@class, "cuf-commentTrigger")]'
    VOTE_BUTTON = '//button[contains(@class, "vote-button")]'
    ANSWER_BOX = '//div[contains(@class="slds-rich-text-editor__textarea")]'
    
    def __init__(self, logger: object):
        self.logger = logger
        super().__init__(self.logger)

    async def _click_to_answer(self, page: object):
        
        await page.wait_for_selector(PostAnswer.ANSWER_BUTTON)
        page.locator(PostAnswer.VOTE_BUTTON).click() #Vote
        page.locator(PostAnswer.ANSWER_BUTTON).click()
        await page.wait_for_timeout(randint(3000, 6000))
    
    async def _write_answer(self, page: object, author: str, response: str):
        
        combobox = page.locator(PostAnswer.ANSWER_BOX)
        await combobox.click()
        await combobox.type(f"@{author}\n{response}", delay=50)
        await page.wait_for_timeout(randint(2000, 3000))
        
        # Then submitted doing ctrl + enter 
        #await page.keyboard.press("Control+Enter")
        #wait page.wait_for_timeout(randint(3000, 5000))   
    
    async def answer(self, page: object, author: str, response: str):
        
        # key to all rest
        if not author:
            self.logger.warning("Author not collected...")
            return None 

        # click on 'answer' button
        await self._click_to_answer(page)
        
        # Write @author and LLM response
        await self._write_answer(page, author=author, response=response)
        
        # update Question model (replied=True and answer=response)
        # await sync_to_async(Question.objects.filter(author=author).update)(
        #     replied=True, 
        #     answer=response
        # )

    
    
    #TODO #1 PostAnswer worflow
    #TODO #2 LLM 
    #TODO #3 view to have a stats from the bot and below a minimal table of bot logs activity 
    
    