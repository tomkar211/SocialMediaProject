DROP TABLE IF EXISTS album_has_photos;
DROP TABLE IF EXISTS photo_has_tags;
DROP TABLE IF EXISTS USERS;
DROP TABLE IF EXISTS ALBUMS;
DROP TABLE IF EXISTS PHOTOS;
DROP TABLE IF EXISTS TAGS;
DROP TABLE IF EXISTS "COMMENTS";

CREATE TABLE USERS(
  "user-id" INTEGER,
  "name" VARCHAR(20),
  surname VARCHAR(20),
  email VARCHAR(20),
  "date-of-birth" DATE,
  town VARCHAR(20),
  gender VARCHAR(6) CHECK (gender IN ('MALE', 'FEMALE')),
  "password" VARCHAR(20),
  PRIMARY KEY("user-id")
);

CREATE TABLE ALBUMS(
  "album-id" INTEGER,
  "name" VARCHAR(20),
  "date" DATE,
  "user-id" INTEGER,
  PRIMARY KEY("album-id"),
  FOREIGN KEY("user-id") REFERENCES USERS("user-id")
);

CREATE TABLE PHOTOS(
  "photo-id" INTEGER,
  caption VARCHAR(45),
  "data" BYTEA,
  PRIMARY KEY("photo-id")
);

CREATE TABLE TAGS(
  "name" VARCHAR(20),
  PRIMARY KEY("name")
);

CREATE TABLE "COMMENTS"(
  "comment-id" INTEGER,
  "text" VARCHAR(90),
  "date" DATE,
  "user-id" INTEGER,
  "photo-id" INTEGER,
  PRIMARY KEY("comment-id"),
  FOREIGN KEY("user-id") REFERENCES USERS("user-id"),
  FOREIGN KEY("photo-id") REFERENCES PHOTOS("photo-id")
);

--Junction Tables to represent N:M realtions:

CREATE TABLE album_has_photos(
  "album-id" INTEGER REFERENCES ALBUMS("album-id") ON DELETE CASCADE,
  "photo-id" INTEGER REFERENCES PHOTOS("photo-id") ON DELETE CASCADE,
  PRIMARY KEY("album-id", "photo-id")
);

CREATE TABLE photo_has_tags(
  "photo-id" INTEGER REFERENCES PHOTOS("photo-id") ON DELETE CASCADE,
  "name" VARCHAR(20) REFERENCES TAGS("name") ON DELETE CASCADE,
  PRIMARY KEY("photo-id", "name")
);
