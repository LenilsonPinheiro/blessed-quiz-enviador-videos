class GraphGenerator:
    def __init__(self, data):
        self.data = data

    def generate_published_content_graph(self):
        import matplotlib.pyplot as plt

        languages = list(self.data['published'].keys())
        published_counts = [len(self.data['published'][lang]) for lang in languages]
        unsent_counts = [len(self.data['unsent'][lang]) for lang in languages]
        to_generate_counts = [len(self.data['to_generate'][lang]) for lang in languages]

        x = range(len(languages))

        plt.figure(figsize=(10, 6))
        plt.bar(x, published_counts, width=0.2, label='Published', color='b', align='center')
        plt.bar([p + 0.2 for p in x], unsent_counts, width=0.2, label='Unsent', color='orange', align='center')
        plt.bar([p + 0.4 for p in x], to_generate_counts, width=0.2, label='To Generate', color='g', align='center')

        plt.xlabel('Languages')
        plt.ylabel('Count')
        plt.title('Published Content Report')
        plt.xticks([p + 0.2 for p in x], languages)
        plt.legend()
        plt.tight_layout()
        plt.show()

    def generate_quiz_graph(self):
        import matplotlib.pyplot as plt

        quiz_data = self.data['quizzes']
        published_quizzes = len(quiz_data['published'])
        unsent_quizzes = len(quiz_data['unsent'])
        to_generate_quizzes = len(quiz_data['to_generate'])

        labels = ['Published', 'Unsent', 'To Generate']
        sizes = [published_quizzes, unsent_quizzes, to_generate_quizzes]
        colors = ['lightblue', 'orange', 'lightgreen']

        plt.figure(figsize=(8, 5))
        plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=140)
        plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
        plt.title('Quiz Publication Status')
        plt.show()