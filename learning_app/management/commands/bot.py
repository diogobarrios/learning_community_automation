from django.core.management.base import BaseCommand
from libs.learning import CiscoLearning
from libs.utilities import get_logger
import asyncio

class Command(BaseCommand):
    help = 'Scrape and save questions to the database'

    def handle(self, *args, **options):
        
        logger = get_logger('cisco_learning.log', disable_level=None)
        self.logger.debug("Running scraping...")
        learning = CiscoLearning(logger=logger, headless=True)
        asyncio.run(learning.learning_community())
        
        self.logger.info(self.style.SUCCESS('Scraping finished!'))