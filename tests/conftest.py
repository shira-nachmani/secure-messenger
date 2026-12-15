"""Runs before the tests are imported: gives the app test-only secrets."""
import os

os.environ.setdefault("ENCRYPTION_KEY", "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8=")  # test only
os.environ.setdefault("SECRET_KEY", "test-only-secret-key-not-for-real-use")