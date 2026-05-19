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
    conn.rollback()
    return render_template('home.html')


@myapp.route('/register', methods=['GET', 'POST']) # Εγγραφή Χρηστών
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
                        SELECT first_name, last_name, "user-id"
                        FROM USERS
                        WHERE first_name LIKE %s OR last_name LIKE %s 
            """
            string = f"%{search}%"

            cursor.execute(search_query, (string, string))
            users = cursor.fetchall()
            cursor.close()
    return render_template('search.html', users=users)


@myapp.route('/login', methods=['GET', 'POST']) # Σελίδα Login Χρηστών
def login():

    if request.method == 'POST':

        session.clear()

        email_in = request.form.get('email')
        password_in = request.form.get('password')
        cursor = conn.cursor()

        query = """
                SELECT "user-id" 
                FROM USERS
                WHERE email = %s
                    AND password = %s
                """
        cursor.execute(query,(email_in, password_in))
        user = cursor.fetchone()

        if user:
            session['user_id'] = user[0] 
            return redirect(url_for('profile'))
        else:
            return "Invalid email or password. <a href='/login'>Try again</a>"
    
    return render_template('login.html')

@myapp.route('/profile') # Το Dashboard του χρήστη. Η βασική σελίδα του Κ29Photo
def profile():

    if 'user_id' not in session:
        return render_template('login.html')
    
    user_id = session['user_id']
    cursor = conn.cursor()

    query = """
            SELECT first_name 
            FROM USERS
            WHERE "user-id" = %s 
            """
    cursor.execute(query, (user_id,))
    res = cursor.fetchone() 
    cursor.close()

    if res:
        user_name = res[0]
    
        return render_template('profile.html', name=user_name)
    
    return "User not found."


@myapp.route('/add-friend/<int:friend_id>')
def add_friend(friend_id):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        my_id = session['user_id']
        cursor = conn.cursor()

        try:
            query = 'INSERT INTO FRIENDS ("user-id1", "user-id2") VALUES (%s, %s)'
            cursor.execute(query, (my_id, friend_id))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error adding friend: {e}")
            return "You are already friends with this person! <a href='/profile'>Back</a>"

        cursor.close()
        return redirect(url_for('profile'))

@myapp.route('/friends')
def friends():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    cursor = conn.cursor()

    try:
        query = """
                SELECT first_name, last_name
                FROM USERS
                WHERE "user-id" IN (SELECT "user-id2"
                                FROM FRIENDS
                                WHERE "user-id1" = %s
                )
                """
        cursor.execute(query, (user_id,))
        friend_results = cursor.fetchall() 
        cursor.close()
        return render_template('friends.html', friends=friend_results)
    except:
        return "Uh Oh something went wrong :("
    
@myapp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@myapp.route('/album/<int:album_id>')
def photos(album_id):
    cursor = conn.cursor()
    query = """
            SELECT caption, data
            FROM PHOTOS
            WHERE "album-id" = %s
            """
    cursor.execute(query,(album_id,))
    photo_binary = cursor.fetchall()
    photos_b64 = []
    for photo in photo_binary :
        b64_img = base64.b64encode(photo[1]).decode('utf-8')
        photos_b64.append((photo[0], b64_img))
    
    cursor.close()
    return render_template('photos.html', photos=photos_b64)

@myapp.route('/albums')
def albums():
    cursor = conn.cursor()

    query = """
            SELECT "album-id", "name", "date"
            FROM ALBUMS 
            """
    cursor.execute(query)
    albums_fetched = cursor.fetchall()
    cursor.close()
    return render_template('albums.html', albums = albums_fetched)


@myapp.route('/leaderboard')
def leaderboard():

    cursor = conn.cursor()

    query = """
            SELECT "first_name", "last_name", activity
            FROM USERS
            ORDER BY activity DESC
            LIMIT 10;
            """
    cursor.execute(query)
    leaderboard_users = cursor.fetchall()
    cursor.close()
    return render_template('leaderboard.html', users = leaderboard_users)

@myapp.route('/my_albums', methods=['GET'])
def my_albums():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    cursor = conn.cursor()

    album_q = """
            SELECT "album-id", "name", "date"
            FROM ALBUMS 
            WHERE "user-id" = %s
            """
    cursor.execute(album_q,(session['user_id'],))
    albums_fetched = cursor.fetchall()
    cursor.close()
    return render_template('my_albums.html', albums = albums_fetched)

@myapp.route('/my_albums/<int:album_id>', methods=['GET', 'POST'])
def upload(album_id):
    if request.method == 'POST':
        image = request.files.get('photo')
        caption = request.form.get('caption')
        if image:
            binary = image.read()
            cursor = conn.cursor()
            query = """
                    INSERT INTO PHOTOS (caption, "data", "album-id")
                    VALUES (%s, %s, %s)
                    """
            try: 
                cursor.execute(query,(caption, binary, album_id))
                conn.commit()
            except:
                conn.rollback()
                return "Something went wrong :("
            finally:
                cursor.close()
    return render_template('upload.html')
if __name__ == '__main__':
    myapp.run(debug=True)