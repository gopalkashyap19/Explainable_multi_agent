import time
from django.core.management.base import BaseCommand
from finpay_backend.core.events import deliver_pending

class Command(BaseCommand):
    help='Deliver persisted security events; --watch retries until interrupted.'
    def add_arguments(self, parser):parser.add_argument('--watch',action='store_true')
    def handle(self,*args,**options):
        while True:
            result=deliver_pending()
            if result.get('delivered') or not options['watch']:self.stdout.write(str(result))
            if not options['watch']:break
            time.sleep(2)
