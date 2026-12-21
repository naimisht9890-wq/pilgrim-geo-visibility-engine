from src.collectors.tavily_collector import collect_discussions
from src.processing.audit_discussions import audit_discussions
from src.processing.export_questions import export_questions
from src.ai.share_of_voice import run_share_of_voice


def main():
    print("\n===== PILGRIM GEO VISIBILITY ENGINE =====")

    print("\n[1/4] Collecting discussions...")
    collect_discussions()

    print("\n[2/4] Auditing discussions...")
    audit_discussions()

    print("\n[3/4] Exporting question groups...")
    export_questions()

    print("\n[4/4] Measuring AI share of voice...")
    run_share_of_voice()

    print("\n===== PIPELINE COMPLETED =====")


if __name__ == "__main__":
    main()