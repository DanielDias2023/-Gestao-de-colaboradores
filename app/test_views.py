from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User

class ViewsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
    def test_login_required_views(self):
        """Test all views that require authentication"""
        urls = [
            'pessoas_dashboard',
            'pessoas_upload',
        ]
        
        # Test unauthorized access
        for url_name in urls:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 302,
                           f"View {url_name} should redirect when not logged in")
            
        # Login and test authorized access
        self.client.login(username='testuser', password='testpass123')
        for url_name in urls:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200,
                           f"View {url_name} should be accessible when logged in")
            
    def test_public_views(self):
        """Test views that don't require authentication"""
        urls = [
            'login',
        ]
        
        for url_name in urls:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200,
                           f"Public view {url_name} should be accessible")
    
    def test_register_requires_staff(self):
        """Test that register view requires staff permission"""
        # Test unauthorized access
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 302,
                        "Register should redirect when not logged in")
        
        # Test non-staff user
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 302,
                        "Register should redirect for non-staff users")
        
        # Test staff user
        self.user.is_staff = True
        self.user.save()
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200,
                        "Register should be accessible for staff users")
            
    def test_logout(self):
        """Test logout redirect"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302,
                        "Logout should redirect")
        self.assertRedirects(response, reverse('login'),
                            msg_prefix="Logout should redirect to login page")