import unittest
from app import app, hash_password
class GymTrackerTets(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        app.config ['TESTING']= True
    def test_hash_logic(self):
        pw="Harouna2006"
        self.assertEqual(hash_password(pw), hash_password(pw))
    def test_login_page(self):
        response = self.app.get('/login')
        self.assertEqual(response._status_code, 200)
        self.assertIn(b'Log In Section',response.data)
    def test_reset_password_link(self):
        response = self.app.get('reset_password')
        self.assertEqual(response.status_code, 200)
if __name__ == "__main__":
    unittest.main()