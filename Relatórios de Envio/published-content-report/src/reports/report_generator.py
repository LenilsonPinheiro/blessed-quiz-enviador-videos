class ReportGenerator:
    def __init__(self, db_helper, youtube_helper, x_helper):
        self.db_helper = db_helper
        self.youtube_helper = youtube_helper
        self.x_helper = x_helper

    def generate_report(self):
        report_data = {
            "published_content": self.get_published_content(),
            "local_unsent_content": self.get_local_unsent_content(),
            "content_to_generate": self.get_content_to_generate(),
        }
        self.format_report(report_data)

    def get_published_content(self):
        published_psalms = self.db_helper.query_published_psalms()
        published_quizzes = self.db_helper.query_published_quizzes()
        published_verses = self.db_helper.query_published_verses()
        
        return {
            "psalms": published_psalms,
            "quizzes": published_quizzes,
            "verses": published_verses,
        }

    def get_local_unsent_content(self):
        unsent_psalms = self.db_helper.query_unsent_psalms()
        unsent_quizzes = self.db_helper.query_unsent_quizzes()
        unsent_verses = self.db_helper.query_unsent_verses()
        
        return {
            "psalms": unsent_psalms,
            "quizzes": unsent_quizzes,
            "verses": unsent_verses,
        }

    def get_content_to_generate(self):
        psalms_to_generate = self.db_helper.query_psalms_to_generate()
        quizzes_to_generate = self.db_helper.query_quizzes_to_generate()
        verses_to_generate = self.db_helper.query_verses_to_generate()
        
        return {
            "psalms": psalms_to_generate,
            "quizzes": quizzes_to_generate,
            "verses": verses_to_generate,
        }

    def format_report(self, report_data):
        # Here you would format the report data for output
        # This could include printing to console, saving to a file, etc.
        print("Published Content Report:")
        print("Published Psalms:", report_data["published_content"]["psalms"])
        print("Published Quizzes:", report_data["published_content"]["quizzes"])
        print("Published Verses:", report_data["published_content"]["verses"])
        print("Local Unsent Psalms:", report_data["local_unsent_content"]["psalms"])
        print("Local Unsent Quizzes:", report_data["local_unsent_content"]["quizzes"])
        print("Local Unsent Verses:", report_data["local_unsent_content"]["verses"])
        print("Content to Generate Psalms:", report_data["content_to_generate"]["psalms"])
        print("Content to Generate Quizzes:", report_data["content_to_generate"]["quizzes"])
        print("Content to Generate Verses:", report_data["content_to_generate"]["verses"])