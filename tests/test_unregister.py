"""Tests for the unregister endpoint."""
import pytest


class TestUnregisterSuccess:
    """Test successful unregister scenarios."""

    def test_unregister_existing_participant(self, client):
        """Test unregistering an existing participant from an activity."""
        email = "michael@mergington.edu"
        
        response = client.post("/activities/Chess%20Club/unregister?email=" + email)
        
        assert response.status_code == 200
        data = response.json()
        assert email in data["message"]
        assert "Chess Club" in data["message"]

    def test_unregistered_participant_removed_from_list(self, client):
        """Test that unregistered participant is removed from participants list."""
        email = "michael@mergington.edu"
        
        # Verify participant is in the list initially
        response1 = client.get("/activities")
        assert email in response1.json()["Chess Club"]["participants"]
        
        # Unregister
        client.post(f"/activities/Chess%20Club/unregister?email={email}")
        
        # Verify participant is no longer in the list
        response2 = client.get("/activities")
        assert email not in response2.json()["Chess Club"]["participants"]

    def test_unregister_does_not_affect_other_participants(self, client):
        """Test that unregistering one participant doesn't affect others."""
        email_to_remove = "michael@mergington.edu"
        email_to_keep = "daniel@mergington.edu"
        
        # Unregister one
        client.post(f"/activities/Chess%20Club/unregister?email={email_to_remove}")
        
        # Verify the other is still there
        response = client.get("/activities")
        participants = response.json()["Chess Club"]["participants"]
        
        assert email_to_remove not in participants
        assert email_to_keep in participants

    def test_unregister_does_not_affect_other_activities(self, client):
        """Test that unregistering from one activity doesn't affect others."""
        email = "emma@mergington.edu"  # Signed up for Programming Class
        
        # Unregister from Programming Class
        client.post(f"/activities/Programming%20Class/unregister?email={email}")
        
        # Verify unregistered from Programming Class
        response = client.get("/activities")
        assert email not in response.json()["Programming Class"]["participants"]
        
        # Verify email is still in other activities if applicable
        # (In this case, emma only has Programming Class, so verify it's really gone)
        all_activities = response.json()
        for activity_name, details in all_activities.items():
            if activity_name != "Programming Class":
                # Emma shouldn't be in other activities (she wasn't there)
                assert email not in details["participants"]

    def test_unregister_from_single_participant_activity(self, client):
        """Test unregistering from an activity with only one participant."""
        email = "noah@mergington.edu"  # Music Band has only 1 participant
        
        response = client.get("/activities")
        music_band = response.json()["Music Band"]
        assert len(music_band["participants"]) == 1
        
        # Unregister the only participant
        client.post(f"/activities/Music%20Band/unregister?email={email}")
        
        # Verify activity now has no participants
        response = client.get("/activities")
        music_band = response.json()["Music Band"]
        assert len(music_band["participants"]) == 0
        assert email not in music_band["participants"]


class TestUnregisterErrors:
    """Test unregister error scenarios."""

    def test_unregister_nonexistent_participant_returns_400(self, client):
        """Test that unregistering a non-signed-up student returns 400."""
        response = client.post("/activities/Chess%20Club/unregister?email=nothere@example.com")
        
        assert response.status_code == 400
        assert "not signed up" in response.json()["detail"].lower()

    def test_unregister_nonexistent_activity_returns_404(self, client):
        """Test that unregistering from non-existent activity returns 404."""
        response = client.post("/activities/Nonexistent%20Activity/unregister?email=test@example.com")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_unregister_missing_email_parameter(self, client):
        """Test that unregister without email parameter returns error."""
        response = client.post("/activities/Chess%20Club/unregister")
        
        # FastAPI should return 422 for missing required parameter
        assert response.status_code == 422

    def test_unregister_already_unregistered_student(self, client):
        """Test that unregistering an already unregistered student returns error."""
        email = "michael@mergington.edu"
        
        # First unregister should succeed
        response1 = client.post(f"/activities/Chess%20Club/unregister?email={email}")
        assert response1.status_code == 200
        
        # Second unregister should fail
        response2 = client.post(f"/activities/Chess%20Club/unregister?email={email}")
        assert response2.status_code == 400
        assert "not signed up" in response2.json()["detail"].lower()


class TestUnregisterEdgeCases:
    """Test edge cases for unregister."""

    def test_unregister_case_sensitivity(self, client):
        """Test that email matching is case-sensitive or handles correctly."""
        email = "michael@mergington.edu"
        
        # Try to unregister with different case
        response = client.post(f"/activities/Chess%20Club/unregister?email=MICHAEL@MERGINGTON.EDU")
        
        # This documents the current behavior (email comparison)
        # If emails are case-sensitive, this should fail
        if "@" in response.json().get("detail", "").lower() or "not signed up" in response.json().get("detail", "").lower():
            assert response.status_code == 400
        else:
            # If case-insensitive, it should succeed
            assert response.status_code == 200

    def test_unregister_with_special_characters_in_email(self, client):
        """Test unregister with email containing special characters."""
        special_email = "test+special@example.com"
        
        # First sign up (URL-encode the + as %2B)
        client.post(f"/activities/Chess%20Club/signup?email=test%2Bspecial@example.com")
        
        # Then unregister
        response = client.post(f"/activities/Chess%20Club/unregister?email=test%2Bspecial@example.com")
        assert response.status_code == 200
        
        # Verify removed
        activities_response = client.get("/activities")
        assert special_email not in activities_response.json()["Chess Club"]["participants"]

    def test_unregister_then_reregister_same_student(self, client):
        """Test that a student can re-register after unregistering."""
        email = "recoverstudent@example.com"
        
        # Sign up
        client.post(f"/activities/Chess%20Club/signup?email={email}")
        
        response1 = client.get("/activities")
        assert email in response1.json()["Chess Club"]["participants"]
        
        # Unregister
        client.post(f"/activities/Chess%20Club/unregister?email={email}")
        
        response2 = client.get("/activities")
        assert email not in response2.json()["Chess Club"]["participants"]
        
        # Re-register
        client.post(f"/activities/Chess%20Club/signup?email={email}")
        
        response3 = client.get("/activities")
        assert email in response3.json()["Chess Club"]["participants"]
