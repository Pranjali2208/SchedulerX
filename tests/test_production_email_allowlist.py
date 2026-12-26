"""Regression tests for the real two-address production access policy.

Run with: python -m unittest discover -s tests -p 'test_production_email_allowlist.py' -v
"""
import unittest

import _appenv  # sets an isolated instance directory before importing app
import app as flask_app
import auth


class ProductionEmailAllowlistTests(unittest.TestCase):
    def setUp(self):
        auth.limiter.reset()
        with flask_app.app.app_context():
            auth.save_registered_users([])
        self.client = flask_app.app.test_client()
        self.csrf = self.client.get("/auth/csrf").get_json()["csrf_token"]

    def post(self, path, payload):
        return self.client.post(
            path,
            json=payload,
            headers={"X-CSRF-Token": self.csrf},
        )

    def test_policy_helper_accepts_only_the_two_exact_addresses(self):
        self.assertTrue(auth.is_approved_user_email("ankitaa.patil@ritindia.edu"))
        self.assertTrue(auth.is_approved_user_email("mahadev.dige@ritindia.edu"))
        for other in (
            "someone@gmail.com",
            "test@ritindia.edu",
            "ankitaa.patil@gmail.com",
            "mahadev.dige@ritindia.com",
            "other@ritindia.edu",
        ):
            self.assertFalse(auth.is_approved_user_email(other), other)

    def test_every_other_email_is_rejected_by_registration_api(self):
        for email in (
            "someone@gmail.com",
            "test@ritindia.edu",
            "ankitaa.patil@gmail.com",
            "mahadev.dige@ritindia.com",
            "other@ritindia.edu",
        ):
            response = self.post("/auth/register", {
                "full_name": "Test User",
                "email": email,
                "password": "123",
                "confirm_password": "123",
            })
            self.assertEqual(response.status_code, 403, (email, response.get_json()))

    def test_central_server_guard_rejects_other_emails_before_csrf_or_lookup(self):
        # These requests intentionally omit X-CSRF-Token. The central allowlist
        # guard must reject unknown identities before reaching the route handler.
        for email in ("someone@gmail.com", "test@ritindia.edu", "other@ritindia.edu"):
            registered = self.client.post("/auth/register", json={
                "full_name": "Not Approved",
                "email": email,
                "password": "123",
                "confirm_password": "123",
            })
            self.assertEqual(registered.status_code, 403, (email, registered.get_json()))

            signed_in = self.client.post("/auth/login", json={
                "email": email,
                "password": "admin",
            })
            self.assertEqual(signed_in.status_code, 401, (email, signed_in.get_json()))

    def test_only_registered_approved_addresses_can_sign_in(self):
        for email, password in (
            ("ankitaa.patil@ritindia.edu", "123"),
            ("mahadev.dige@ritindia.edu", "!@#"),
        ):
            response = self.post("/auth/register", {
                "full_name": "Approved User",
                "email": email,
                "password": password,
                "confirm_password": password,
            })
            self.assertEqual(response.status_code, 201, response.get_json())
            signed_in = self.post("/auth/login", {"email": email, "password": password})
            self.assertEqual(signed_in.status_code, 200, signed_in.get_json())
            self.post("/auth/logout", {})

        for email in ("someone@gmail.com", "test@ritindia.edu", "other@ritindia.edu"):
            response = self.post("/auth/login", {"email": email, "password": "admin"})
            self.assertEqual(response.status_code, 401, (email, response.get_json()))

    def test_admin_admin_login_remains_available(self):
        response = self.post("/auth/login", {"email": "admin", "password": "admin"})
        self.assertEqual(response.status_code, 200, response.get_json())
        self.assertEqual(response.get_json()["role"], "administrator")

    def test_old_unapproved_user_records_are_removed_on_startup_policy_run(self):
        from werkzeug.security import generate_password_hash
        with flask_app.app.app_context():
            auth.save_registered_users([{
                "id": "legacy-test-user",
                "full_name": "Legacy User",
                "email": "legacy@gmail.com",
                "password_hash": generate_password_hash("old-password"),
                "role": "user",
            }])
            removed = auth.enforce_approved_user_allowlist()
            self.assertEqual(removed, 1)
            self.assertEqual(auth.load_registered_users(), [])
        response = self.post("/auth/login", {"email": "legacy@gmail.com", "password": "old-password"})
        self.assertEqual(response.status_code, 401)
