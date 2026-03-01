# filepath: published-content-report/published-content-report/src/main.py

import config
from utils.database_helper import DatabaseHelper
from reports.report_generator import ReportGenerator
from reports.graph_generator import GraphGenerator

def main():
    # Initialize configuration
    if config.ENABLE_PUBLISHED_CONTENT_REPORT:
        print("DEBUG: Starting the published content report generation process.")

        # Connect to the database
        db_helper = DatabaseHelper(config.DB_CONNECTION_STRING)
        db_helper.connect()

        # Generate the report
        report_generator = ReportGenerator(db_helper)
        report = report_generator.generate_report()

        # Generate graphs
        graph_generator = GraphGenerator()
        graph_generator.create_graphs(report)

        # Output the report
        print(report)

if __name__ == "__main__":
    main()