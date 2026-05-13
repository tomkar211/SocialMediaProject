from flask import Flask, request, render_template, make_response, redirect, url_for, session
import psycopg2
import base64


myapp = Flask(__name__)
myapp.secret_key = 'dev_key_123'


# Στοιχεία σύνδεσης με τη βάση

DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "k29photo"
DB_USER = "postgres"
DB_PASS = "postgres"

conn = psycopg2.connect (
                        host=DB_HOST,
                        port=DB_PORT,
                        dbname=DB_NAME,
                        user=DB_USER,
                        password=DB_PASS
                        )

@myapp.route('/') 
def home():
    return render_template('home.html')

@myapp.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':  # Στοιχεία που απαιρούνται για την εγγραφή του χρήστη. 
        f_name = request.form.get('first_name')

        f_name = request.form.get('first_name')
        l_name = request.form.get('last_name')
        email = request.form.get('email')
        dob    = request.form.get('dob')   
        town   = request.form.get('town')
        gender = request.form.get('gender')
        pwd    = request.form.get('password')

        pwd = request.form.get('password')

        cursor = conn.cursor()
        # Εισαγωγή του νέου λογαριασμού στη βάση.
        insert_query = """ 
            INSERT INTO USERS (first_name, last_name, email, "date-of-birth", town, gender, "password")
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """

        try:
            data_tuple = (f_name, l_name, email, dob, town, gender, pwd)
            
            cursor.execute(insert_query, data_tuple)
            
            conn.commit()

            session['user_name'] = f_name
            
            cursor.close()
            return redirect(url_for('welcome'))
        
        except:
            conn.rollback() 
            if cursor:
                cursor.close()
            return f"Error: There seems to be an account with this email already in use :("

    return render_template('register.html')


@myapp.route('/welcome')  # Σελίδα μετά την επιτυχή εγγραφή του χρήστη. 
def welcome():
    user_name = session.get('user_name', 'Guest')
    return render_template('welcome.html', name=user_name)

@myapp.route('/search', methods=['GET', 'POST'])
def search():
    users = []
    if request.method == 'POST':

        search = request.form.get('fsrch')
        if search : 
            cursor = conn.cursor()
            search_query = """
                        SELECT "user-id", first_name, last_name
                        FROM USERS
                        WHERE first_name LIKE %s OR last_name LIKE %s  
            """
            string = f"%{search}%"

            cursor.execute(search_query, (string, string))
            users = cursor.fetchall()
            cursor.close()
    return render_template('search.html', users=users)



if __name__ == '__main__':
    myapp.run(debug=True)