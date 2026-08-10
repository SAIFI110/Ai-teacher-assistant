from pathlib import Path

import pandas as pd


def load_curriculum() -> str:

    file_path = Path("data/LO.xlsx")

    if not file_path.exists():
        raise FileNotFoundError(
            f"Curriculum file not found: {file_path}"
        )

    df = pd.read_excel(
        file_path,
        header=1,
    )

    required_columns = {
        "Domain",
        "Learning Outcome",
    }

    missing_columns = (
        required_columns
        - set(df.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing curriculum columns: "
            f"{missing_columns}"
        )

    curriculum_rows = []

    for _, row in df.iterrows():

        domain = str(
            row["Domain"]
        ).strip()

        learning_outcome = str(
            row["Learning Outcome"]
        ).strip()

        if (
            not domain
            or domain.lower() == "nan"
        ):
            continue

        if (
            not learning_outcome
            or learning_outcome.lower()
            == "nan"
        ):
            continue

        curriculum_rows.append(
            {
                "domain": domain,
                "learning_outcome":
                    learning_outcome,
            }
        )

    curriculum_text = "\n\n".join(
        (
            f"Domain: {item['domain']}\n"
            f"Learning Outcome: "
            f"{item['learning_outcome']}"
        )
        for item in curriculum_rows
    )

    return curriculum_text