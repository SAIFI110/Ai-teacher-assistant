from app.graph.state import AssessmentState


class FormatterService:

    def format_assessment(
        self,
        state: AssessmentState,
    ) -> dict:

        assessment = state.get(
            "assessment",
            {},
        )

        markdown = ""

        title = assessment.get(
            "title",
            "Assessment",
        )

        topic = assessment.get(
            "topic",
            "",
        )

        assessment_type = assessment.get(
            "assessment_type",
            "",
        )

        markdown += f"# {title}\n\n"

        markdown += (
            f"**Topic:** {topic}\n\n"
        )

        markdown += (
            f"**Assessment Type:** "
            f"{assessment_type}\n\n"
        )

        markdown += "---\n\n"

        questions = assessment.get(
            "assessment",
            [],
        )

        for index, question in enumerate(
            questions,
            start=1,
        ):

            markdown += (
                f"## Question {index}\n\n"
            )

            markdown += (
                f"**Domain:** "
                f"{question.get('domain', '')}\n\n"
            )

            markdown += (
                f"**Subdomain:** "
                f"{question.get('subdomain', '')}\n\n"
            )

            markdown += (
                f"**Learning Outcome:** "
                f"{question.get('learning_outcome', '')}\n\n"
            )

            markdown += (
                f"**Question:** "
                f"{question.get('question', '')}\n\n"
            )

            options = question.get(
                "options",
                [],
            )

            if options:

                markdown += "**Options:**\n\n"

                for option in options:
                    markdown += (
                        f"- {option}\n"
                    )

                markdown += "\n"

            markdown += (
                f"**Answer:** "
                f"{question.get('answer', '')}\n\n"
            )

            explanation = question.get(
                "explanation"
            )

            if explanation:

                markdown += (
                    f"**Explanation:** "
                    f"{explanation}\n\n"
                )

            markdown += "---\n\n"

        return {
            "markdown": markdown
        }


formatter_service = FormatterService()