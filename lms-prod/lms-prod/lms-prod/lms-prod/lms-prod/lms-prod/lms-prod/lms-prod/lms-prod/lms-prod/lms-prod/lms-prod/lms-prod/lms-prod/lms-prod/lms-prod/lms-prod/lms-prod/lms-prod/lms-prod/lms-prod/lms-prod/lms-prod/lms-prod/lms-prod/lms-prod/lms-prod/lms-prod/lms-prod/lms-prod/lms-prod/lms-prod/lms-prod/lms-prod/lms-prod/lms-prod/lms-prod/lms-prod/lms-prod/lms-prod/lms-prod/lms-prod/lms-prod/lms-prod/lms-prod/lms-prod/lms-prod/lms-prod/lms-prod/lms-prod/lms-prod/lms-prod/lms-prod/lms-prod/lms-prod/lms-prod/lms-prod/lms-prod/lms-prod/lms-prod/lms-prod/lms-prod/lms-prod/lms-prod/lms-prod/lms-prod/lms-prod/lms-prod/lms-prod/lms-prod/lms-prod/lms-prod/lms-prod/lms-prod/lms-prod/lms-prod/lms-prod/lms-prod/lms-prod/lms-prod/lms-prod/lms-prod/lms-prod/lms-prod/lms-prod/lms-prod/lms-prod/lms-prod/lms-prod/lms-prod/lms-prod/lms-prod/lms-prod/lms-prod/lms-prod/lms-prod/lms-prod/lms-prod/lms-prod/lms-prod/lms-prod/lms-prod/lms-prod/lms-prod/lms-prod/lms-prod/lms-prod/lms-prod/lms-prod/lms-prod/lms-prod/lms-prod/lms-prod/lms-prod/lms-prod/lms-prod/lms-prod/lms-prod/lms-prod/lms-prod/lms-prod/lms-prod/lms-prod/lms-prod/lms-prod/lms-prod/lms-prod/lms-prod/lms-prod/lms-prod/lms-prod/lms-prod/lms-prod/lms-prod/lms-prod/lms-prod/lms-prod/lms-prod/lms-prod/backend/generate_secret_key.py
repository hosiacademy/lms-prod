#!/usr/bin/env python
"""
Generate a secure Django SECRET_KEY.

Usage:
    python generate_secret_key.py

This will output a secure random key that you can use in your .env file.
"""
from django.core.management.utils import get_random_secret_key

if __name__ == '__main__':
    secret_key = get_random_secret_key()
    print("\n" + "="*60)
    print("Generated Django SECRET_KEY:")
    print("="*60)
    print(f"\nSECRET_KEY={secret_key}\n")
    print("="*60)
    print("\nAdd this to your backend/.env file")
    print("NEVER commit this key to version control!")
    print("="*60 + "\n")
