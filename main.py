from src.collectors.tavily_collector import collect_discussions
from src.processing.audit_discussions import audit_discussions
from src.processing.export_questions import export_questions
from src.ai.share_of_voice import run_share_of_voice
from src.ai.content_generator import generate_content_drafts
from src.collectors.reddit_collector import collect_reddit_discussions


def main():
    print("\n===== PILGRIM GEO VISIBILITY ENGINE =====")

    print("\n[1/5] Collecting discussions...")
    collect_discussions()
    collect_reddit_discussions()

    print("\n[2/5] Auditing discussions...")
    audit_discussions()

    print("\n[3/5] Exporting question groups...")
    groups = export_questions()

    print("\n[4/5] Generating content drafts...")
    generate_content_drafts(groups)

    print("\n[5/5] Measuring AI share of voice...")
    run_share_of_voice()

    print("\n===== PIPELINE COMPLETED =====")


if __name__ == "__main__":
    main()