from flask import Flask, request, render_template, make_response
import psycopg2
import base64


myapp = Flask(__name__)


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

    if request.method == 'POST':
        
        f_name = request.form.get('first_name')
        l_name = request.form.get('last_name')
        email = request.form.get('email')
        dob    = request.form.get('dob')   
        town   = request.form.get('town')
        gender = request.form.get('gender')
        pwd    = request.form.get('password')


        cursor = conn.cursor()
        insert_query = """
            INSERT INTO USERS (first_name, last_name, email, "date-of-birth", town, gender, "password")
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """

        try:
            data_tuple = (f_name, l_name, email, dob, town, gender, pwd)
            
            cursor.execute(insert_query, data_tuple)
            
            conn.commit()
            cursor.close()
            return "Registration successful! <a href='/'>Go Home</a>"
        
        except Exception as e:
            conn.rollback() 
            if cursor:
                cursor.close()
            return f"Error: {e}"

    return render_template('register.html')
if __name__ == '__main__':
    myapp.run(debug=True)