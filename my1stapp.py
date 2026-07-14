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

# Εγγραφή Χρηστών
@myapp.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':  # Στοιχεία που απαιτούνται για την εγγραφή του χρήστη. 
        f_name = request.form.get('first_name')
        l_name = request.form.get('last_name')
        email = request.form.get('email')
        dob    = request.form.get('dob')   
        town   = request.form.get('town')
        gender = request.form.get('gender')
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
        except: # Σε κάθε αποτυχημένη προσπάθεια εισαγωγής κάνουμε rollback το query για να μην έχουμε πρόβλημα με transactions που βρίσκονται σε κατάσταση σφάλματος. 
            conn.rollback()
            if cursor:
                cursor.close()
            return "Error: There seems to be an account with this email already in use :("

    return render_template('register.html') # Επιστροφής αντίστοιχης σελίδας html.

# Σελίδα μετά την επιτυχή εγγραφή του χρήστη. 
@myapp.route('/welcome')
def welcome():
    user_name = session.get('user_name', 'Guest')
    return render_template('welcome.html', name=user_name)

# Αναζήτηση Χρήστη για Προσθήκη Φίλου
@myapp.route('/search', methods=['GET', 'POST'])
def search():
    users = []
    if request.method == 'POST':

        search = request.form.get('fsrch') # Χρήση του request.form.get για την εξαγωγή του input του χρήστη από την σελίδα html.
        if search : 
            cursor = conn.cursor()
            search_query = """
                        SELECT first_name, last_name, "user-id", email
                        FROM USERS
                        WHERE first_name LIKE %s OR last_name LIKE %s OR email LIKE %s
            """
            string = f"%{search}%"

            cursor.execute(search_query, (string, string, string))
            users = cursor.fetchall()
            cursor.close()
    return render_template('search.html', users=users)

# Σύνδεση σε Λογαριασμό
@myapp.route('/login', methods=['GET', 'POST'])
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
            cursor.close()
            return redirect(url_for('profile'))
        else:
            cursor.close()
            return "Invalid email or password. <a href='/login'>Try again</a>"
    
    return render_template('login.html')

# Το Dashboard του χρήστη. Η βασική σελίδα του Κ29Photo
@myapp.route('/profile')
def profile():

    if 'user_id' not in session: # Ελέγχουμε αν το request για τη συγκεκριμένη σελίδα έρχεται από συνδεδεμένο χρήστη. 
        return render_template('login.html') # Αν δεν είναι συνδεδεμένος, απορρίπτουμε το αίτημα. 
    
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
        cursor.close()
        return render_template('profile.html', name=user_name)
    
    return "User not found."

# (Λειτουργία) Προσθήκη Φίλου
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

# Προβολή Φίλων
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
        conn.rollback()
        return "Uh Oh something went wrong :("

# (Λειτουργία) Αποσύνδεση από Λογαριασμό
@myapp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# Προβολή Φωτογραφιών από Άλμπουμ
@myapp.route('/album/<int:album_id>/<int:albumIdUser>')
def photos(album_id, albumIdUser):
    if 'user_id' in session:
        user_id = session['user_id']
    else:
        user_id = None

    cursor = conn.cursor()
    query = """
            SELECT "photo-id", caption, data
            FROM PHOTOS
            WHERE "album-id" = %s
            """
    cursor.execute(query,(album_id,))
    photo_binary = cursor.fetchall()
    photos_b64 = []
    query = """
            SELECT COUNT("user-id")
            FROM LIKES
            WHERE "photo-id" = %s
            """
    has_liked = """
            SELECT COUNT("user-id")
            FROM LIKES
            WHERE "photo-id" = %s AND "user-id" = %s
            """
    for photo in photo_binary:
        cursor.execute(query,(photo[0],))
        temp = cursor.fetchone()
        like = temp[0]
        cursor.execute(has_liked,(photo[0],user_id))
        temp = cursor.fetchone()
        liked = temp[0]
        b64_img = base64.b64encode(photo[2]).decode('utf-8') # Συναρτήσεις που χρειάζονται για τη μετατροπή από binary σε εικόνα.
        photos_b64.append((photo[0], photo[1], b64_img, like, liked))
    
    cursor.close()
    return render_template('photos.html', photos=photos_b64, user_id = user_id, album_user_id = albumIdUser, albumId = album_id, userId = user_id)

# Προβολή Άλμπουμ
@myapp.route('/albums')
def albums():
    cursor = conn.cursor()

    query = """
            SELECT "album-id", "name", "date", "user-id"
            FROM ALBUMS 
            """
    cursor.execute(query)
    albums_fetched = cursor.fetchall()
    cursor.close()
    return render_template('albums.html', albums = albums_fetched)

# Προβολή Άλμπουμ του Χρήστη
@myapp.route('/my_albums', methods=['GET', 'POST'])
def my_albums():

    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']

    query = """
            SELECT "album-id", "name", "date", "user-id"
            FROM ALBUMS 
            WHERE "user-id" = %s
            """
    cursor = conn.cursor()
    cursor.execute(query,(user_id,))
    albums_fetched = cursor.fetchall()
    cursor.close()
    return render_template('my_albums.html', albums = albums_fetched)

# (Λειτουργία) Διαγραφή Άλμπουμ
@myapp.route('/delete_album/<int:album_id>', methods = ['POST'])
def delete_album(album_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']

    query = """
            DELETE FROM ALBUMS 
            WHERE "album-id" = %s
            AND "user-id" = %s
            """
    cursor = conn.cursor()
    try:
        cursor.execute(query,(album_id, user_id,))
    except:
        conn.rollback()
        cursor.close()
        return 'Uh Oh something went wrong :('
    conn.commit()
    cursor.close()
    return redirect(url_for('my_albums'))

# (Λειτουργία) Διαγραφή Φωτογραφίας
@myapp.route('/delete_photo/<int:photo_id>/<int:albumId>/<int:idUser>', methods = ['POST'])
def delete_photo(photo_id, albumId, idUser):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    query = """
            DELETE FROM PHOTOS 
            WHERE "photo-id" = %s
            """
    cursor = conn.cursor()
    try:
        cursor.execute(query,(photo_id,))
    except:
        conn.rollback()
        cursor.close()
        return 'Uh Oh something went wrong :('
    conn.commit()
    cursor.close()
    return redirect(url_for('photos', album_id = albumId, albumIdUser = idUser))

# Προβολή Δραστηριότητας
@myapp.route('/leaderboard')
def leaderboard():
    cursor = conn.cursor()
    try:
        # Βρίσκουμε τους πρώτους 10 χρήστετς με υψηλότερο activity score.
        query = """
                SELECT "first_name", "last_name", activity
                FROM USERS
                ORDER BY activity DESC
                LIMIT 10;
                """
        cursor.execute(query)
        leaderboard_users = cursor.fetchall()
        cursor.close()
    except:
        conn.rollback()
        return "Uh Oh something went wrong :("
    return render_template('leaderboard.html', users = leaderboard_users)

# (Λειτουργία) Ανέβασμα Φωτογραφίας
@myapp.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    tag_list = []

    if request.method == 'POST':
        cursor = conn.cursor()
        album_id = request.form.get("album-id")
        photo = request.files.get("photo")
        caption = request.form.get("caption")
        tag_input = request.form.get("tag")
        file_binary_data = psycopg2.Binary(photo.read()) if photo else None

        if tag_input:
            tag_list = [item.strip() for item in tag_input.split(",")]

        query = """
                INSERT INTO PHOTOS (caption, data, "album-id") 
                VALUES(%s, %s, %s)
                RETURNING "photo-id";
                """
        # Για κάθε tag που επιλέγει ο χρήστης, προσπαθούμε να το προσθέσουμε στον πίνακα, αν υπάρχει ήδη, δεν συνεχίζουμε. 
        tag_ins = """
                INSERT INTO TAGS("name")
                VALUES(%s)
                ON CONFLICT ("name") DO NOTHING;
                
                """
        photo_tag_ins = """
                        INSERT INTO PHOTO_TAGS("photo-id", "name")
                        VALUES(%s, %s)
                        """
        try:
            cursor.execute(query, (caption, file_binary_data, album_id))
            photo_id = cursor.fetchone()[0]

            for tag in tag_list:
                cursor.execute(tag_ins,(tag,))
                cursor.execute(photo_tag_ins,(photo_id, tag,))

            conn.commit()
            return render_template('success_up.html')

        except:
            conn.rollback()
            cursor.close()
            return 'Uh Oh, something went wrong while uploading your photo :('
        
        finally:
            cursor.close()

    cursor = conn.cursor()
    query = """SELECT "album-id", name
               FROM ALBUMS
               WHERE "user-id" = %s
               """
    cursor.execute(query, (user_id,))
    user_albums = cursor.fetchall()
    cursor.close()
    return render_template('upload.html', albums = user_albums)

# (Λειτουργία) Δημιουργία Άλμπουμ
@myapp.route('/create_album', methods=['GET', 'POST'])
def create_album():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    if request.method == 'POST':
        name = request.form.get('album_name')
        date = request.form.get('album_date')
        cursor = conn.cursor()
        query = """
                INSERT INTO ALBUMS (name,date,"user-id")
                VALUES (%s,%s,%s)
                """
        cursor.execute(query, (name,date,user_id))
        conn.commit()
        cursor.close()
        return render_template('success_album.html')
    return render_template('create_album.html')

# Αναζήτηση Φωτογραφίων με Βάση την Ετικέτα
@myapp.route('/search_photos', methods=['GET'])
@myapp.route('/search_photos/<tag>/<stat>', methods=['GET'])
def search_photos(tag = None, stat = 'search'):
    photos_b64 = []
    if 'user_id' in session:
        user_id = session['user_id']
    else:
        user_id = None


    search_tag = request.args.get('psrch') or tag
    if search_tag:
        cursor = conn.cursor()
        query = """
                SELECT p."photo-id", p.caption, p.data
                FROM  PHOTOS p, PHOTO_TAGS t
                WHERE t."name" = %s
                    AND p."photo-id" = t."photo-id"
                """
        try:
            string = search_tag.split()
            photo_binary = []
            for word in string:
                cursor.execute(query,(word,))
                photo_binary.append(cursor.fetchall())

            query = """
                    SELECT COUNT("user-id")
                    FROM LIKES
                    WHERE "photo-id" = %s
                    """
            has_liked = """
                        SELECT COUNT("user-id")
                        FROM LIKES
                        WHERE "photo-id" = %s AND "user-id" = %s
                        """
            for i in range(len(photo_binary)):
                for photo in photo_binary[i]:
                    cursor.execute(query,(photo[0],))
                    temp = cursor.fetchone()
                    like = temp[0]
                    cursor.execute(has_liked,(photo[0],user_id))
                    temp = cursor.fetchone()
                    liked = temp[0]
                    b64_img = base64.b64encode(photo[2]).decode('utf-8')
                    photos_b64.append((photo[0], photo[1], b64_img, like, liked))
        except:
           return 'Uh Oh something went wrong'
        finally:
            conn.rollback()
            cursor.close()

    return render_template('search_photos.html', photos=photos_b64, status = stat, user_id = user_id, album_user_id = -1, albumId = -1, userId = user_id)

# Προβολή Ετικετών
@myapp.route('/tags')
def tags():
    query = """
            SELECT "name"
            FROM TAGS
            """
    cursor = conn.cursor()
    
    cursor.execute(query)
    tags_fetched = cursor.fetchall()
    return render_template('tags.html', tags = tags_fetched)

# Προβολή Διάσημων Ετικετών
@myapp.route('/pop_tag')
def pop_tag():
    query = """
            SELECT "name", COUNT("name") AS usage
            FROM PHOTO_TAGS
            GROUP BY "name"
            ORDER BY usage DESC
            LIMIT 5;
            """
    cursor = conn.cursor()
    
    cursor.execute(query)
    tags_fetched = cursor.fetchall()
    return render_template('tags.html', tags = tags_fetched)

# (Λειτουργία) Likes
@myapp.route('/likes/<album_id>/<albumIdUser>/<photoId>/<userId>', methods=['POST'])
def likes(album_id = -1, albumIdUser = -1, photoId = -1, userId = -1):
    cursor = conn.cursor()
    query = """
            INSERT INTO LIKES ("user-id", "photo-id") VALUES(%s, %s)     
            """
    # Έλεγχος αν υπάρχει like.
    check_like = """
                SELECT 1
                FROM LIKES
                WHERE "user-id" = %s AND "photo-id" = %s
                """
    cursor.execute(check_like,(userId, photoId))
    liked = cursor.fetchone()
    try:
        if liked: # Αν υπάρχει like τότε το πάτημα του κουμπίου αντιστοιχεί σε unlike.
            delete_query = """
                            DELETE FROM LIKES
                            WHERE "user-id" = %s AND "photo-id" = %s
                            """
            cursor.execute(delete_query, (userId, photoId,))
        else:
            cursor.execute(query, (userId, photoId,))
            
        conn.commit()
    except:
        conn.rollback()
        return 'Uh Oh something went wrong :('
    finally:
        cursor.close()
    return redirect(request.referrer)

# (Λειτουργία) Προβολή Χρηστών που έκαναν Like σε Φωτογραφία
@myapp.route('/liked_by/<photoId>', methods=['GET'])
def liked_by(photoId):
    cursor = conn.cursor()
    
    query = """
            SELECT u."first_name", u.last_name
            FROM LIKES l, USERS u
            WHERE l."photo-id" = %s AND l."user-id" = u."user-id"
            """
    cursor.execute(query, (photoId,))
    liked = cursor.fetchall()
    cursor.close()
    return render_template('liked_by.html', names = liked)

# Προσθήκη Comment
@myapp.route('/comments/<photoId>/<curruser>', methods=['GET', 'POST'])
def comments(photoId, curruser):
    if 'user_id' in session:
        user_id = session['user_id']
    else:
        user_id = None
    
    cursor = conn.cursor()

    if request.method == 'POST':
        text = request.form.get("text")
        query = """
                INSERT INTO "COMMENTS" ("text", "post-date", "user-id", "photo-id")
                VALUES(%s, CURRENT_DATE, %s, %s)
                """
        
        cursor.execute(query, (text,user_id,photoId))
        conn.commit()
        cursor.close()
        return redirect(url_for('comments', photoId = photoId, curruser = curruser))
    else:
        # Χρήση του COALESCE στην περίπτωση που κάνει comment ένας guest και δεν έχει id,first_name και last_name. 
        query = """
                SELECT 
                COALESCE(u."first_name", 'Guest') AS first_name, 
                COALESCE(u.last_name, 'User') AS last_name, 
                c."text", 
                c."post-date"
                FROM "COMMENTS" c
                LEFT JOIN USERS u ON c."user-id" = u."user-id"
                WHERE c."photo-id" = %s
                ORDER BY c."post-date" DESC
                """
        cursor.execute(query, (photoId,))
        comm = cursor.fetchall()

        query = """
                SELECT a."user-id"
                FROM PHOTOS p, ALBUMS a
                WHERE p."photo-id" = %s AND p."album-id" = a."album-id"
                """
        cursor.execute(query, (photoId,))
        
        photouser = cursor.fetchall()
        cursor.close()
        return render_template('comments.html', comments = comm, curruser = user_id, puser = photouser[0])

# (Λειτουργία) Αναζήτηση Comment  
@myapp.route('/search_comments', methods=['GET', 'POST'])
def search_comments():
    comments_fetched = []
    if request.method == 'POST':

        search = request.form.get('csrch')
        if search : 
            cursor = conn.cursor()
            query = """
                SELECT 
                COALESCE(u."first_name", 'Guest') AS first_name, 
                COALESCE(u.last_name, 'User') AS last_name, 
                COUNT(c."text") AS matches
                FROM "COMMENTS" c
                LEFT JOIN USERS u ON c."user-id" = u."user-id"  
                WHERE c."text"  = %s
                GROUP BY u."user-id", u.first_name, u.last_name
                ORDER BY matches DESC
                    """
            try:
                cursor.execute(query,(search,))

            except Exception as e:
                cursor.close()
                return str(e)
            
            comments_fetched = cursor.fetchall()
            
    return render_template('search_comments.html', comments = comments_fetched)

# Προτεινόμενοι Φίλοι
@myapp.route('/recommended_friends')
def recommended_friends():
    if 'user_id' in session:
        user_id = session['user_id']
    cursor = conn.cursor()
    query = """
            SELECT u."user-id", u."first_name", u.last_name
            FROM FRIENDS f1, FRIENDS f2, USERS u
            WHERE f1."user-id1" = %s AND f1."user-id2" = f2."user-id1" AND f2."user-id2" = u."user-id"
            EXCEPT
            SELECT u."user-id", u."first_name", u.last_name 
            FROM USERS u, FRIENDS f3
            WHERE f3."user-id2" = u."user-id" AND f3."user-id1" = %s OR u."user-id" = %s
            """
    cursor.execute(query, (user_id,user_id,user_id,))
    friendOfFriend = cursor.fetchall()
    cursor.close()
    return render_template('recommended_users.html', users = friendOfFriend, userid = user_id)

# Προβολή Παρόμοιων Φωτογραφιών με βάση τις Ετικέτες
@myapp.route('/you_may_also_like')
def you_may_also_like():
    if 'user_id' in session:
        user_id = session['user_id']
    
    cursor = conn.cursor()
    query = """
            WITH UserTags AS (SELECT name
                              FROM PHOTO_TAGS
                              WHERE "photo-id" IN (SELECT p."photo-id"
                                                  FROM PHOTOS p, ALBUMS a
                                                  WHERE p."album-id" = a."album-id" AND a."user-id" = %s)
                              GROUP BY name
                              ORDER BY COUNT(name) DESC, name ASC
                              LIMIT 5)

            SELECT "photo-id", caption, data
            FROM PHOTOS
            WHERE "photo-id" IN (SELECT "photo-id"
                                 FROM PHOTO_TAGS
                                 WHERE name IN (SELECT name FROM UserTags) AND "photo-id" NOT IN (SELECT p2."photo-id"
                                                                                                  FROM PHOTOS p2, ALBUMS a2
                                                                                                  WHERE a2."album-id" = p2."album-id" AND a2."user-id" = %s)
                                 GROUP BY("photo-id")
                                 ORDER BY COUNT(name))
            """
    cursor.execute(query, (user_id,user_id,))
    photo_binary = cursor.fetchall()
    photos_b64 = []
    query = """
            SELECT COUNT("user-id")
            FROM LIKES
            WHERE "photo-id" = %s
            """
    has_liked = """
            SELECT COUNT("user-id")
            FROM LIKES
            WHERE "photo-id" = %s AND "user-id" = %s
            """
    for photo in photo_binary:
        cursor.execute(query,(photo[0],))
        temp = cursor.fetchone()
        like = temp[0]
        cursor.execute(has_liked,(photo[0],user_id))
        temp = cursor.fetchone()
        liked = temp[0]
        b64_img = base64.b64encode(photo[2]).decode('utf-8')
        photos_b64.append((photo[0], photo[1], b64_img, like, liked))

    cursor.execute(query,(user_id,))
    temp = cursor.fetchone()
    liked = temp[0]

    cursor.close()

    return render_template('you_may_also_like.html', photos = photos_b64, user_id = user_id, userId = user_id, album_user_id = -1, albumId = -1)

if __name__ == '__main__':
    myapp.run(debug=True)