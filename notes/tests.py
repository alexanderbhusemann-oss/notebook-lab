import os
from django.conf import settings
from django.contrib.auth.models import User
from django.test import TestCase, Client, override_settings
from .models import Note
FIXED = os.environ.get('LAB_EXPECT_FIXED') == '1'

class SecurityBehaviourTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password='Demo-Notebook-2026!')
        self.bob = User.objects.create_user('bob', password='Demo-Notebook-2026!')
        self.note = Note.objects.create(owner=self.alice, title='Alice secret', body='ALICE-PRIVATE')
        self.client.force_login(self.bob)

    def test_1_ownership(self):
        response = self.client.get(f'/notes/{self.note.pk}/')
        self.assertEqual(response.status_code, 404 if FIXED else 200)
        self.assertEqual(b'ALICE-PRIVATE' in response.content, not FIXED)

    def test_2_injection(self):
        response = self.client.get('/search/', {'q': "' OR 1=1 -- "})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(b'ALICE-PRIVATE' in response.content, not FIXED)

    def test_3_error_disclosure(self):
        # Test runner forces DEBUG=False, so explicitly select the shipped mode.
        with override_settings(DEBUG=not FIXED):
            response = self.client.get('/route-that-does-not-exist/')
            self.assertEqual(response.status_code, 404)
            self.assertEqual(b'config.urls' in response.content, not FIXED)

    def test_4_weak_password(self):
        self.client.logout()
        response = self.client.post('/register/', {'username':'newperson','password':'123'})
        self.assertEqual(response.status_code, 400 if FIXED else 302)
        self.assertEqual(User.objects.filter(username='newperson').exists(), not FIXED)
        if not FIXED:
            self.assertTrue(self.client.login(username='newperson', password='123'))

    def test_5_audit(self):
        self.client.logout()
        if FIXED:
            with self.assertLogs('notes.security', level='WARNING') as records:
                self.client.post('/login/', {'username':'alice','password':'wrong-secret'})
            self.assertIn('login_failed', records.output[0])
            self.assertNotIn('wrong-secret', records.output[0])
        else:
            with self.assertNoLogs('notes.security', level='WARNING'):
                self.client.post('/login/', {'username':'alice','password':'wrong-secret'})

    def test_normal_usage(self):
        self.client.logout()
        self.assertEqual(self.client.get('/').status_code,302)
        response = self.client.post('/register/', {'username':'charlie','password':'Train-River-Notebook-872!'})
        self.assertEqual(response.status_code,302)
        self.client.post('/', {'title':'Travel','body':'My own plan'})
        note = Note.objects.get(title='Travel')
        self.assertEqual(note.owner.username,'charlie')
        self.assertContains(self.client.get(f'/notes/{note.pk}/'),'My own plan')
        self.assertContains(self.client.get('/search/', {'q':'Travel'}),'My own plan')
        self.assertNotContains(self.client.get('/'),'Alice secret')
        self.client.post('/logout/')
        self.assertEqual(self.client.get('/').status_code,302)
        self.assertTrue(self.client.login(username='charlie',password='Train-River-Notebook-872!'))

    def test_csrf_is_preserved(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post('/register/', {'username':'x','password':'123'}).status_code,403)
