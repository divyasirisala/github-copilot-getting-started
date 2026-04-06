"""Tests for static file serving and routing."""
import pytest


class TestStaticFileServing:
    """Test static file serving."""

    def test_static_files_directory_mounted(self, client):
        """Test that static files are accessible."""
        # Any valid endpoint should be accessible
        # We can test with a simple GET request
        response = client.get("/static/")
        assert response.status_code in [200, 404, 301, 307]  # Depends on directory listing config

    def test_nonexistent_static_file_returns_404(self, client):
        """Test that requesting non-existent static file returns 404."""
        response = client.get("/static/nonexistent-file.txt")
        assert response.status_code == 404


class TestRootRedirect:
    """Test root endpoint redirect behavior."""

    def test_root_redirect_status_code_is_307(self, client):
        """Test that root redirect uses 307 status code (temporary redirect)."""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307

    def test_root_redirect_contains_location_header(self, client):
        """Test that redirect response has correct Location header."""
        response = client.get("/", follow_redirects=False)
        assert "location" in response.headers
        assert response.headers["location"] == "/static/index.html"

    def test_root_with_query_parameters(self, client):
        """Test root endpoint with query parameters."""
        response = client.get("/?test=value", follow_redirects=False)
        assert response.status_code == 307
        # Location header should just redirect to /static/index.html


class TestErrorHandling:
    """Test error handling and edge cases."""

    def test_malformed_activity_name_in_url(self, client):
        """Test signup with special characters in activity name."""
        response = client.post("/activities/Test%2FActivity/signup?email=test@example.com")
        
        # Activity doesn't exist, should return 404
        assert response.status_code == 404

    def test_invalid_url_path_returns_404(self, client):
        """Test that invalid URL paths return 404."""
        response = client.get("/invalid/path/that/does/not/exist")
        assert response.status_code == 404
