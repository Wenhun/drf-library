from django.contrib.auth import get_user_model
from django.test import TestCase

from rest_framework import status
from rest_framework.test import APIClient


class JWTAuthTests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()

        self.user = get_user_model().objects.create_user(
            email="testuser@test.com",
            password="StrongPassword123",
        )

        self.token_url = "/api/user/token/"
        self.protected_url = "/api/library/books/"

    def test_get_jwt_token_success(self) -> None:
        response = self.client.post(
            self.token_url,
            {
                "email": "testuser@test.com",
                "password": "StrongPassword123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_get_jwt_token_invalid_credentials(self) -> None:
        response = self.client.post(
            self.token_url,
            {
                "email": "testuser@test.com",
                "password": "wrong_password",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_access_protected_endpoint_without_token(self) -> None:
        response = self.client.get(self.protected_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_access_protected_endpoint_with_token(self) -> None:
        token_response = self.client.post(
            self.token_url,
            {
                "email": "testuser@test.com",
                "password": "StrongPassword123",
            },
            format="json",
        )

        access_token = token_response.data["access"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        response = self.client.get(self.protected_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_login_with_nonexistent_email(self) -> None:
        response = self.client.post(
            self.token_url,
            {
                "email": "unknown@test.com",
                "password": "StrongPassword123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
