import pandas as pd
from datetime import datetime
from pathlib import Path

from streamlit import feedback


class FeedbackAgent:

    def __init__(self):

        self.feedback_file = (
            "data/feedback/feedback_history.csv"
        )

        Path(
            "data/feedback"
        ).mkdir(
            parents=True,
            exist_ok=True
        )

    # =====================================
    # SUBMIT FEEDBACK
    # =====================================

    def submit_feedback(

        self,

        equipment_id,

        failure_type,

        recommendation,

        rating,

        resolved,

        comments

    ):

        feedback = {

            "timestamp":
            datetime.now(),

            "equipment_id":
            equipment_id,

            "failure_type":
            failure_type,

            "recommendation":
            recommendation,

            "rating":
            rating,

            "resolved":
            resolved,

            "comments":
            comments

        }

        new_row = pd.DataFrame(
            [feedback]
        )

        try:

            existing = pd.read_csv(
                self.feedback_file
            )

            updated = pd.concat(
                [existing, new_row],
                ignore_index=True
            )

        except Exception:

            updated = new_row

        updated.to_csv(

            self.feedback_file,

            index=False

        )

        return {

            "status":
            "success"

        }

    # =====================================
    # LOAD HISTORY
    # =====================================

    def get_feedback_history(
        self
    ):

        return pd.read_csv(
            self.feedback_file
        )

    # =====================================
    # SUMMARY
    # =====================================

    def feedback_summary(
        self
    ):

        df = self.get_feedback_history()

        if len(df) == 0:

            return {

                "total_feedback": 0,

                "average_rating": 0,

                "resolution_rate": 0

            }

        resolution_rate = (

            (
                df["resolved"]
                .astype(str)
                .str.lower()
                == "yes"
            ).mean()
            * 100

        )

        return {

            "total_feedback":
            len(df),

            "average_rating":
            float(
                round(
                    df["rating"].mean(),
                    2
                )
            ),

            "resolution_rate":
            float(
                round(
                    resolution_rate,
                    2
                )
            )

        }


if __name__ == "__main__":

    agent = FeedbackAgent()

    result = agent.submit_feedback(

        equipment_id=
        "MTR-0001",

        failure_type=
        "Bearing Failure",

        recommendation=
        "Replace Bearing",

        rating=
        5,

        resolved=
        "Yes",

        comments=
        "Issue resolved"

    )

    print(result)

    print("\nCSV CONTENT")

    print(

        pd.read_csv(
            agent.feedback_file
        )

    )

    print("\nSUMMARY")

    print(
        agent.feedback_summary()
    )