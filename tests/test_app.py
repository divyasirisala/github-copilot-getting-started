"""Tests for general app routing and behavior."""
import pytest


class TestRoot:
    """Test the root endpoint."""

    def test_root_redirects_to_index(self, client):
        """Test that GET / redirects to /static/index.html."""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307
        assert response.headers["location"] == "/static/index.html"

    def test_root_with_follow_redirects(self, client):
        """Test that following the redirect from / reaches the HTML file."""
        response = client.get("/", follow_redirects=True)
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")


class TestNonExistentEndpoints:
    """Test error handling for non-existent endpoints."""

    def test_nonexistent_activity_endpoint_returns_404(self, client):
        """Test that requesting a non-existent activity returns 404."""
        response = client.post("/activities/NonExistent/signup?email=test@example.com")
        assert response.status_code == 404
        assert response.json()["detail"] == "Activity not found"

    def test_nonexistent_unregister_returns_404(self, client):
        """Test that unregistering from non-existent activity returns 404."""
        response = client.post("/activities/NonExistent/unregister?email=test@example.com")
        assert response.status_code == 404


class TestActivitiesEndpoint:
    """Test the GET /activities endpoint."""

    def test_get_activities_returns_all_activities(self, client):
        """Test that GET /activities returns all activities."""
        response = client.get("/activities")
        assert response.status_code == 200
        activities = response.json()
        assert len(activities) == 9

    def test_get_activities_returns_correct_structure(self, client):
        """Test that each activity has required fields."""
        response = client.get("/activities")
        activities = response.json()

        for activity_name, details in activities.items():
            assert isinstance(activity_name, str)
            assert "description" in details
            assert "schedule" in details
            assert "max_participants" in details
            assert "participants" in details
            assert isinstance(details["participants"], list)

    def test_get_activities_includes_participants(self, client):
        """Test that activities include their participants."""
        response = client.get("/activities")
        activities = response.json()

        chess_club = activities["Chess Club"]
        assert "michael@mergington.edu" in chess_club["participants"]
        assert "daniel@mergington.edu" in chess_club["participants"]

    def test_get_activities_accuracy_after_signup(self, client):
        """Test that activities list is accurate after a signup."""
        # Sign up new participant
        client.post("/activities/Chess%20Club/signup?email=newstudent@mergington.edu")

        # Verify the list reflects the new signup
        response = client.get("/activities")
        activities = response.json()
        chess_club = activities["Chess Club"]

        assert "newstudent@mergington.edu" in chess_club["participants"]
        assert len(chess_club["participants"]) == 3
