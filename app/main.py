
from dotenv import load_dotenv
from app.agent import run_research


def main():
    load_dotenv()

    print("=" * 50)
    print("       AI COMPANY INTELLIGENCE AGENT")
    print("=" * 50)

    company = input("\nEnter company name: ").strip()

    if not company:
        print("Please enter a company name.")
        return

    try:
        result = run_research(company)

        print("\n" + "=" * 50)
        print("           RESEARCH REPORT")
        print("=" * 50)

        print(result)

        print("\n" + "=" * 50)
        print("           RESEARCH COMPLETED")
        print("=" * 50)

    except KeyboardInterrupt:
        print("\nResearch cancelled.")

    except Exception as error:
        print(f"\nAn error occurred: {error}")


if __name__ == "__main__":
    main()
