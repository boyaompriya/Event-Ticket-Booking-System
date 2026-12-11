
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status


class UserRegistrationTest(APITestCase):

    def setUp(self):
        self.register_url = "/api/auth/register/"

    # Test 1: Register user with valid details
    def test_user_registration_with_valid_details(self):
        data = {
            "username": "ompriya",
            "email": "ompriya@example.com",
            "password": "StrongPass123!"
        }

        response = self.client.post(
            self.register_url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            User.objects.filter(username="ompriya").exists()
        )

    # Test 2: Reject duplicate username
    def test_duplicate_username_registration(self):
        User.objects.create_user(
            username="ompriya",
            email="old@example.com",
            password="StrongPass123!"
        )

        data = {
            "username": "ompriya",
            "email": "new@example.com",
            "password": "StrongPass123!"
        }

        response = self.client.post(
            self.register_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # Test 3: Reject duplicate email
    def test_duplicate_email_registration(self):
        User.objects.create_user(
            username="existing",
            email="ompriya@example.com",
            password="StrongPass123!"
        )

        data = {
            "username": "newuser",
            "email": "ompriya@example.com",
            "password": "StrongPass123!"
        }

        response = self.client.post(
            self.register_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # Test 4: Verify password is stored as a hash
    def test_password_is_stored_as_hashed_value(self):
        data = {
            "username": "securityuser",
            "email": "security@example.com",
            "password": "StrongPass123!"
        }

        self.client.post(
            self.register_url,
            data,
            format="json"
        )

        user = User.objects.get(username="securityuser")

        self.assertNotEqual(user.password, "StrongPass123!")
        self.assertTrue(user.check_password("StrongPass123!"))


class UserLoginTest(APITestCase):

    def setUp(self):
        self.login_url = "/api/auth/login/"

        self.user = User.objects.create_user(
            username="ompriya",
            email="ompriya@example.com",
            password="StrongPass123!"
        )

    # Test 5: Login with valid credentials
    def test_login_with_valid_credentials(self):
        data = {
            "username": "ompriya",
            "password": "StrongPass123!"
        }

        response = self.client.post(
            self.login_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    # Test 6: Reject incorrect password
    def test_login_with_wrong_password(self):
        data = {
            "username": "ompriya",
            "password": "WrongPassword123!"
        }

        response = self.client.post(
            self.login_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # Test 7: Reject unknown username
    def test_login_with_unknown_username(self):
        data = {
            "username": "unknownuser",
            "password": "StrongPass123!"
        }

        response = self.client.post(
            self.login_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
