"""
Test script for the Resume Upload API.
Run this while the FastAPI server is running (uvicorn main:app --reload).
"""
import requests
import os

BASE_URL = "http://127.0.0.1:8000"

def test_upload_valid_pdf():
    """Test Case 1: Upload a valid PDF file."""
    print("=" * 50)
    print("TEST 1: Upload valid PDF")
    print("=" * 50)
    # Create a small dummy PDF for testing
    dummy_pdf = b"%PDF-1.4 dummy resume content"
    files = {"file": ("resume.pdf", dummy_pdf, "application/pdf")}
    data = {"user_id": "123"}
    response = requests.post(f"{BASE_URL}/upload-resume", data=data, files=files)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 200, "Expected 200 OK"
    assert response.json()["message"] == "uploaded"
    print("✅ PASSED\n")


def test_upload_without_file():
    """Test Case 2: Upload without a file (should fail)."""
    print("=" * 50)
    print("TEST 2: Upload without file")
    print("=" * 50)
    data = {"user_id": "123"}
    response = requests.post(f"{BASE_URL}/upload-resume", data=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 422, "Expected 422 Validation Error"
    print("✅ PASSED\n")


def test_upload_unsupported_format():
    """Test Case 3: Upload an unsupported file format (should fail)."""
    print("=" * 50)
    print("TEST 3: Upload unsupported format (.txt)")
    print("=" * 50)
    files = {"file": ("notes.txt", b"plain text content", "text/plain")}
    data = {"user_id": "123"}
    response = requests.post(f"{BASE_URL}/upload-resume", data=data, files=files)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 400, "Expected 400 Bad Request"
    print("✅ PASSED\n")


def test_upload_large_file():
    """Test Case 4: Upload a file that exceeds the size limit (should fail)."""
    print("=" * 50)
    print("TEST 4: Upload large file (>10MB)")
    print("=" * 50)
    # Create a file larger than 10 MB
    large_content = b"x" * (11 * 1024 * 1024)
    files = {"file": ("big_resume.pdf", large_content, "application/pdf")}
    data = {"user_id": "123"}
    response = requests.post(f"{BASE_URL}/upload-resume", data=data, files=files)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 400, "Expected 400 Bad Request"
    print("✅ PASSED\n")


if __name__ == "__main__":
    print("\n🚀 Running Resume Upload API Tests\n")
    try:
        test_upload_valid_pdf()
        test_upload_without_file()
        test_upload_unsupported_format()
        test_upload_large_file()
        print("=" * 50)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 50)
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Could not connect to the server.")
        print("   Make sure the server is running with: uvicorn main:app --reload")
    except AssertionError as e:
        print(f"❌ TEST FAILED: {e}")
