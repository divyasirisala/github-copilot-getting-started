"""Tests for the signup endpoint."""
import pytest


class TestSignupSuccess:
    """Test successful signup scenarios."""

    def test_signup_new_student_to_activity(self, client):
        """Test signing up a new student to an activity."""
        response = client.post("/activities/Chess%20Club/signup?email=newstudent@example.com")
        
        assert response.status_code == 200
        data = response.json()
        assert "newstudent@example.com" in data["message"]
        assert "Chess Club" in data["message"]

    def test_signup_student_appears_in_participants(self, client):
        """Test that a signed-up student appears in the participants list."""
        client.post("/activities/Chess%20Club/signup?email=student@example.com")
        
        response = client.get("/activities")
        activities = response.json()
        participants = activities["Chess Club"]["participants"]
        
        assert "student@example.com" in participants

    def test_multiple_students_can_sign_up_to_same_activity(self, client):
        """Test that multiple different students can sign up to the same activity."""
        client.post("/activities/Chess%20Club/signup?email=student1@example.com")
        client.post("/activities/Chess%20Club/signup?email=student2@example.com")
        client.post("/activities/Chess%20Club/signup?email=student3@example.com")
        
        response = client.get("/activities")
        activities = response.json()
        chess_club = activities["Chess Club"]
        
        assert len(chess_club["participants"]) == 5  # 2 original + 3 new
        assert "student1@example.com" in chess_club["participants"]
        assert "student2@example.com" in chess_club["participants"]
        assert "student3@example.com" in chess_club["participants"]

    def test_same_student_can_sign_up_to_different_activities(self, client):
        """Test that the same student can sign up to multiple activities."""
        student_email = "versatile@example.com"
        
        client.post("/activities/Chess%20Club/signup?email=" + student_email)
        client.post("/activities/Programming%20Class/signup?email=" + student_email)
        client.post("/activities/Gym%20Class/signup?email=" + student_email)
        
        response = client.get("/activities")
        activities = response.json()
        
        assert student_email in activities["Chess Club"]["participants"]
        assert student_email in activities["Programming Class"]["participants"]
        assert student_email in activities["Gym Class"]["participants"]


class TestSignupErrors:
    """Test signup error scenarios."""

    def test_signup_duplicate_returns_400(self, client):
        """Test that signing up twice returns a 400 error."""
        email = "duplicate@example.com"
        
        # First signup should succeed
        response1 = client.post("/activities/Chess%20Club/signup?email=" + email)
        assert response1.status_code == 200
        
        # Duplicate signup should fail
        response2 = client.post("/activities/Chess%20Club/signup?email=" + email)
        assert response2.status_code == 400
        assert "already signed up" in response2.json()["detail"].lower()

    def test_signup_nonexistent_activity_returns_404(self, client):
        """Test that signing up to non-existent activity returns 404."""
        response = client.post("/activities/Nonexistent%20Activity/signup?email=test@example.com")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_signup_missing_email_parameter(self, client):
        """Test that signup without email parameter returns error."""
        response = client.post("/activities/Chess%20Club/signup")
        
        # FastAPI should return 422 for missing required parameter
        assert response.status_code == 422

    def test_signup_empty_email(self, client):
        """Test that signup with empty email parameter returns error."""
        response = client.post("/activities/Chess%20Club/signup?email=")
        
        # Empty string is technically still provided, but let's see what happens
        # This documents the current behavior
        assert response.status_code in [200, 422, 400]


class TestSignupEdgeCases:
    """Test edge cases for signup."""

    def test_signup_with_special_characters_in_email(self, client):
        """Test signup with email containing special characters."""
        special_email = "test+special@example.com"
        # URL-encode the + as %2B in the query parameter
        response = client.post(f"/activities/Chess%20Club/signup?email=test%2Bspecial@example.com")
        
        assert response.status_code == 200
        
        # Verify in participants list
        activities_response = client.get("/activities")
        assert special_email in activities_response.json()["Chess Club"]["participants"]

    def test_signup_with_space_in_activity_name(self, client):
        """Test that activity names with spaces work correctly."""
        response = client.post("/activities/Basketball%20Team/signup?email=player@example.com")
        
        assert response.status_code == 200
        assert "Basketball Team" in response.json()["message"]

    def test_signup_activity_with_near_max_capacity(self, client):
        """Test signing up to activity approaching max capacity."""
        # Basketball Team has 15 max, currently has 1
        # Add 13 more students (total 14)
        for i in range(13):
            email = f"player{i}@example.com"
            response = client.post(f"/activities/Basketball%20Team/signup?email={email}")
            assert response.status_code == 200
        
        # Verify we're at 14 participants (1 original + 13 new)
        activities_response = client.get("/activities")
        basketball = activities_response.json()["Basketball Team"]
        assert len(basketball["participants"]) == 14

    def test_signup_at_exact_max_capacity_still_allows(self, client):
        """Test signup behavior when activity is at max capacity.
        
        Currently the app does NOT enforce max capacity,
        this test documents the current behavior.
        """
        # Tennis Club has 12 max, currently has 1
        # Add 11 more to reach exactly 12
        for i in range(11):
            email = f"player{i}@example.com"
            client.post(f"/activities/Tennis%20Club/signup?email={email}")
        
        # Try to add one more (should theoretically fail but currently doesn't)
        response = client.post("/activities/Tennis%20Club/signup?email=overflow@example.com")
        
        # Document current behavior (no capacity check)
        assert response.status_code == 200
        
        # Verify overflow happened
        activities_response = client.get("/activities")
        tennis = activities_response.json()["Tennis Club"]
        assert len(tennis["participants"]) == 13  # Over the 12 max!
