import requests
from collections import defaultdict, Counter

class ActivityAnalyzer:
    """Analyze GitHub user activity from the public events API."""

    def __init__(self, username: str):
        """
        Initialize the analyzer with a GitHub username.

        Args:
            username (str): GitHub username to analyze.
        """
        self.username = username
        self.base_url = f"https://api.github.com/users/{username}/events/public"

    def fetch_events(self):
        """
        Fetch recent public events for the user from GitHub's API.

        Returns:
            list: List of event objects from the API.

        Raises:
            RuntimeError: If the API rate limit is exceeded or the request fails.
        """
        try:
            response = requests.get(self.base_url)
            # Check for API rate limiting
            if (
                response.status_code == 403
                and "X-RateLimit-Remaining" in response.headers
                and response.headers["X-RateLimit-Remaining"] == "0"
            ):
                raise RuntimeError("GitHub API rate limit exceeded. Please try again later.")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise RuntimeError(f"Failed to fetch events: {e}")

    def analyze(self):
        """
        Analyze the user's recent activity across repositories.

        Returns:
            dict: Mapping of repository names to a summary of activity, including:
                - top_3_events: List of tuples (event_type, count) for the top 3 event types.
                - owned_by_user: Boolean indicating if the user owns the repository.
        """
        events = self.fetch_events()
        # Map repo name to list of event types and ownership status
        repo_details = defaultdict(lambda: {"owned_by_user": False, "events": []})
        # Group event types by repository
        for event in events:
            repo_info = event.get("repo")
            event_type = event.get("type")
            repo_name = event["repo"]["name"]
            actor = event.get("actor", {})
            event_user = actor.get("login", "")
            repo_owner = repo_name.split("/")[0]
            # Flag repo as owned by user if the owner matches the username
            owned_by_user = (repo_owner.lower() == event_user.lower())
            if not repo_info or not event_type:
                continue  # Skip malformed events
            if not repo_name:
                continue
            repo_details[repo_name]["owned_by_user"] = owned_by_user
            repo_details[repo_name]["events"].append(event_type)

        results = {}
        for repo, details in repo_details.items():
            counter = Counter(details["events"])
            top_3 = counter.most_common(3)
            results[repo] = {
                "top_3_events": top_3,
                "owned_by_user": details["owned_by_user"],
            }
        return results
