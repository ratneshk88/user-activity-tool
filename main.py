import argparse
from user_activity_analyzer.analyzer import ActivityAnalyzer


def main():
    parser = argparse.ArgumentParser(description="Analyze GitHub user activity")
    parser.add_argument("username", help="GitHub username")
    args = parser.parse_args()
    analyzer = ActivityAnalyzer(args.username)
    results = analyzer.analyze()

    for repo, details in results.items():
        print(f"\nRepo: {repo}")
        print(f"Owned by user: {details['owned_by_user']}")
        print("Top 3 event types:")
        for etype, count in details["top_3_events"]:
            print(f"{etype}: {count}")


if __name__ == "__main__":
    main()
