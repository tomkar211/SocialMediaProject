DROP TABLE IF EXISTS PHOTO_TAGS CASCADE;
DROP TABLE IF EXISTS LIKES CASCADE;
DROP TABLE IF EXISTS FRIENDS CASCADE;
DROP TABLE IF EXISTS "COMMENTS" CASCADE;
DROP TABLE IF EXISTS PHOTOS CASCADE;
DROP TABLE IF EXISTS ALBUMS CASCADE;
DROP TABLE IF EXISTS TAGS CASCADE;
DROP TABLE IF EXISTS USERS CASCADE;

-- Πίνακας με χρήστες.
CREATE TABLE USERS(	
  "user-id" SERIAL,
  "first_name" VARCHAR(50) NOT NULL,
  last_name VARCHAR(50) NOT NULL,
  email VARCHAR(120) UNIQUE NOT NULL,
  "date-of-birth" DATE,
  town VARCHAR(50),
  gender VARCHAR(6) CHECK (gender IN ('MALE', 'FEMALE', 'OTHER')),
  "password" VARCHAR(20) NOT NULL,
  activity INTEGER DEFAULT 0, -- Προσθήκη του activity attribute για το leaderboard.
  PRIMARY KEY("user-id")
);

-- Πίνακας των album.
CREATE TABLE ALBUMS(
  "album-id" SERIAL,
  "name" VARCHAR(20) NOT NULL,
  "date" DATE NOT NULL,
  "user-id" INTEGER,
  PRIMARY KEY("album-id"),
  FOREIGN KEY("user-id") REFERENCES USERS("user-id") ON DELETE CASCADE
);

-- Πίνακας των φωτογραφιών.
CREATE TABLE PHOTOS(
  "photo-id" SERIAL,
  caption TEXT,
  "data" BYTEA NOT NULL,
  "album-id" INTEGER NOT NULL,
  PRIMARY KEY("photo-id"),
  FOREIGN KEY ("album-id") REFERENCES ALBUMS("album-id") ON DELETE CASCADE
);

-- Πίνακας των tag.
CREATE TABLE TAGS(
  "name" VARCHAR(20) UNIQUE NOT NULL,
  PRIMARY KEY("name")
);

-- Πίνακας των σχολίων.
CREATE TABLE "COMMENTS"(
  "comment-id" SERIAL,
  "text" TEXT NOT NULL,
  "post-date" DATE NOT NULL,
  "user-id" INTEGER,
  "photo-id" INTEGER,
  PRIMARY KEY("comment-id"),
  FOREIGN KEY("user-id") REFERENCES USERS("user-id") ON DELETE CASCADE,
  FOREIGN KEY("photo-id") REFERENCES PHOTOS("photo-id") ON DELETE CASCADE
);

-- Πίνακας συσχέτισης μια φωτογραφίας με ένα tag.
CREATE TABLE PHOTO_TAGS(
  "photo-id" INTEGER REFERENCES PHOTOS("photo-id") ON DELETE CASCADE,
  "name" VARCHAR(20) REFERENCES TAGS("name") ON DELETE CASCADE,
  PRIMARY KEY("photo-id", "name")
);

-- Πίνακας συσχέτισης δύο διαφορετικών χρηστών για τη λειτουργία φίλων.
CREATE TABLE FRIENDS (
	"user-id1" INTEGER REFERENCES USERS("user-id") ON DELETE CASCADE,
	"user-id2" INTEGER REFERENCES USERS("user-id") ON DELETE CASCADE,
	PRIMARY KEY ("user-id1", "user-id2"),
	CHECK ("user-id1" != "user-id2")
);

-- Πίνακας συσχέτισης φωτογραφιών με έναν χρήστη για τη λειτουργία των like.
CREATE TABLE LIKES (
	"user-id" INTEGER NOT NULL ,
	"photo-id" INTEGER NOT NULL ,
	PRIMARY	KEY ("user-id", "photo-id"),
	FOREIGN KEY ("user-id") REFERENCES USERS ("user-id") ON DELETE CASCADE,
	FOREIGN KEY ("photo-id") REFERENCES PHOTOS ("photo-id") ON DELETE CASCADE
);



-- TRIGGERS
-- Trigger που απαγορεύει το σχόλιο χρήστη σε δική του φωτογραφία. 
CREATE OR REPLACE FUNCTION check_self_comment() RETURNS TRIGGER AS $$
BEGIN

	IF EXISTS (	
		SELECT 1 
		FROM PHOTOS p, ALBUMS a
		WHERE p."album-id" = a."album-id"
		AND p."photo-id" = NEW."photo-id" AND a."user-id" = NEW."user-id"
	)THEN
		RAISE EXCEPTION 'You cannot comment on your photos';
	END IF;
	RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER check_self_comment_trigger
BEFORE INSERT ON "COMMENTS"
FOR EACH ROW EXECUTE FUNCTION check_self_comment();



-- Trigger που αυξάνει το acitivity ενός χρήστη για κάθε comment. 
CREATE OR REPLACE FUNCTION activity_tracking() RETURNS TRIGGER AS $$
BEGIN

	UPDATE USERS
	SET activity = activity + 1
	WHERE "user-id" = NEW."user-id";
	RETURN NEW;
END;
$$ LANGUAGE plpgsql;


-- Trigger που αυξάνει το acitivity ενός χρήστη για κάθε φωτογραφία. 
CREATE OR REPLACE FUNCTION album_activity() RETURNS TRIGGER AS $$
BEGIN
	UPDATE USERS
	SET activity = activity + 1 
	WHERE "user-id" = (
		SELECT "user-id"
		FROM ALBUMS
		WHERE "album-id" = NEW."album-id"

	);
	RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger που μειώνει το acitivity ενός χρήστη για κάθε φωτογραφία που διαγράφει. 
CREATE OR REPLACE FUNCTION photo_delete_activity() RETURNS TRIGGER AS $$
BEGIN
	UPDATE USERS
	SET activity = activity - 1 
	WHERE "user-id" = (
		SELECT "user-id"
		FROM ALBUMS
		WHERE "album-id" = OLD."album-id"

	);
	RETURN OLD;
END;
$$ LANGUAGE plpgsql;


CREATE TRIGGER photo_delete 
AFTER DELETE ON PHOTOS
FOR EACH ROW EXECUTE FUNCTION photo_delete_activity();


CREATE TRIGGER comment_activity 
AFTER INSERT ON "COMMENTS"
FOR EACH ROW EXECUTE FUNCTION activity_tracking();

CREATE TRIGGER photo_activity 
AFTER INSERT ON PHOTOS
FOR EACH ROW EXECUTE FUNCTION album_activity();
