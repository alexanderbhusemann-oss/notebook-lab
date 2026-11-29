from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from notes.models import Note
class Command(BaseCommand):
    help = 'Create fictional demo users in a fresh database; never reset existing users.'
    def handle(self, *args, **options):
        for username, title, body in [('alice','Alice private plan','ALICE-PRIVATE: fictional holiday budget EUR 750.'),('bob','Bob shopping list','Milk and bread.')]:
            if User.objects.filter(username=username).exists():
                self.stdout.write(username + ' already exists; unchanged.')
                continue
            user = User.objects.create_user(username=username, password='Demo-Notebook-2026!')
            note = Note.objects.create(owner=user, title=title, body=body)
            self.stdout.write(f'{username}: note /notes/{note.pk}/; password Demo-Notebook-2026!')
