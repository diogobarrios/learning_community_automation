from django.core.management.base import BaseCommand
from libs.learning import CiscoLearning
from libs.utilities import get_logger
import asyncio

class Command(BaseCommand):
    help = 'Scrape and save questions to the database'

    def handle(self, *args, **options):
        
        logger = get_logger('cisco_learning.log', disable_level=None)
        learning = CiscoLearning(logger=logger, headless=False)
        asyncio.run(learning.learning_community())
        
        # Example: pass a page object or implement logic to start playwright here
        self.stdout.write("Running scraping...")
       

        self.stdout.write(self.style.SUCCESS('Scraping finished!'))