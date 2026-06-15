import pandas as pd


class AlertAgent:

    def __init__(self):

        self.alert_df = pd.read_csv(
            "data/synthetic/anomaly_alerts.csv"
        )

        # Alias for dashboard/pages
        self.df = self.alert_df

    # =====================================
    # LOAD ALERTS
    # =====================================

    def load_alerts(self):

        return self.alert_df

    # =====================================
    # ALERT SUMMARY
    # =====================================

    def alert_summary(self):

        total_alerts = len(
            self.alert_df
        )

        open_alerts = len(

            self.alert_df[
                self.alert_df["status"]
                != "Resolved"
            ]

        )

        critical_alerts = len(

            self.alert_df[
                self.alert_df["severity"]
                == "Critical"
            ]

        )

        resolved_alerts = len(

            self.alert_df[
                self.alert_df["status"]
                == "Resolved"
            ]

        )

        avg_resolution_time = round(

            self.alert_df[
                "resolution_time_hours"
            ].mean(),

            2

        )

        return {

            "total_alerts":
            total_alerts,

            "open_alerts":
            open_alerts,

            "critical_alerts":
            critical_alerts,

            "resolved_alerts":
            resolved_alerts,

            "avg_resolution_time":
            avg_resolution_time

        }

    # =====================================
    # SEVERITY DISTRIBUTION
    # =====================================

    def severity_distribution(self):

        return (

            self.alert_df[
                "severity"
            ]
            .value_counts()

        )

    # =====================================
    # STATUS DISTRIBUTION
    # =====================================

    def status_distribution(self):

        return (

            self.alert_df[
                "status"
            ]
            .value_counts()

        )

    # =====================================
    # PLANT SECTION ALERTS
    # =====================================

    def plant_section_alerts(self):

        return (

            self.alert_df[
                "plant_section"
            ]
            .value_counts()

        )

    # =====================================
    # CRITICAL ALERTS
    # =====================================

    def critical_alerts(self):

        return (

            self.alert_df[

                self.alert_df[
                    "severity"
                ] == "Critical"

            ]

        )

    # =====================================
    # RECENT ALERTS
    # =====================================

    def recent_alerts(
        self,
        limit=20
    ):

        df = self.alert_df.copy()

        df[
            "alert_timestamp"
        ] = pd.to_datetime(

            df[
                "alert_timestamp"
            ]

        )

        return (

            df.sort_values(

                "alert_timestamp",

                ascending=False

            )

            .head(limit)

        )


# =====================================
# TEST
# =====================================

if __name__ == "__main__":

    agent = AlertAgent()

    print("\n" + "=" * 60)
    print("ALERT SUMMARY")
    print("=" * 60)

    summary = (
        agent.alert_summary()
    )

    for k, v in summary.items():

        print(
            f"{k}: {v}"
        )