def get_published_content(db_connection, language):
    cursor = db_connection.cursor()
    
    # Query for published Psalms
    cursor.execute("SELECT psalm_number, verse_number FROM Psalms WHERE published = 1 AND language = ?", (language,))
    published_psalms = cursor.fetchall()
    
    # Query for published quizzes
    cursor.execute("SELECT quiz_id, title FROM Quizzes WHERE published = 1 AND language = ?", (language,))
    published_quizzes = cursor.fetchall()
    
    return published_psalms, published_quizzes

def get_unsent_content(db_connection, language):
    cursor = db_connection.cursor()
    
    # Query for unsent Psalms
    cursor.execute("SELECT psalm_number, verse_number FROM Psalms WHERE sent = 0 AND language = ?", (language,))
    unsent_psalms = cursor.fetchall()
    
    # Query for unsent quizzes
    cursor.execute("SELECT quiz_id, title FROM Quizzes WHERE sent = 0 AND language = ?", (language,))
    unsent_quizzes = cursor.fetchall()
    
    return unsent_psalms, unsent_quizzes

def get_content_to_generate(db_connection, language):
    cursor = db_connection.cursor()
    
    # Query for Psalms that need to be generated
    cursor.execute("SELECT psalm_number, verse_number FROM Psalms WHERE generated = 0 AND language = ?", (language,))
    psalms_to_generate = cursor.fetchall()
    
    # Query for quizzes that need to be generated
    cursor.execute("SELECT quiz_id, title FROM Quizzes WHERE generated = 0 AND language = ?", (language,))
    quizzes_to_generate = cursor.fetchall()
    
    return psalms_to_generate, quizzes_to_generate

def generate_report(db_connection, language):
    published_psalms, published_quizzes = get_published_content(db_connection, language)
    unsent_psalms, unsent_quizzes = get_unsent_content(db_connection, language)
    psalms_to_generate, quizzes_to_generate = get_content_to_generate(db_connection, language)
    
    report = {
        "published": {
            "psalms": published_psalms,
            "quizzes": published_quizzes
        },
        "unsent": {
            "psalms": unsent_psalms,
            "quizzes": unsent_quizzes
        },
        "to_generate": {
            "psalms": psalms_to_generate,
            "quizzes": quizzes_to_generate
        }
    }
    
    return report