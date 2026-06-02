-- Μερικά inserts για να αναδεικνύονται μερικές λειτουργίες της εφαρμογής. 
INSERT INTO USERS ("first_name", last_name, email, "date-of-birth", town,gender, "password")
VALUES
('John', 'Smith', 'john.smith@example.com', '1995-03-14', 'Athens', 'MALE', 'Pass1234'),
('Emily', 'Johnson', 'emily.johnson@example.com', '1998-07-22', 'Thessaloniki', 'FEMALE', 'Emily2024'),
('Michael', 'Brown', 'michael.brown@example.com', '1992-11-09', 'Patras', 'MALE', 'MikeSecure1'),
('Sophia', 'Davis', 'sophia.davis@example.com', '2000-01-18', 'Heraklion', 'FEMALE', 'SophiaPwd'),
('Daniel', 'Miller', 'daniel.miller@example.com', '1997-05-30', 'Larissa', 'MALE', 'DanPass99'),
('Olivia', 'Wilson', 'olivia.wilson@example.com', '1994-09-12', 'Volos', 'FEMALE', 'Olivia321'),
('James', 'Moore', 'james.moore@example.com', '1991-06-25', 'Ioannina', 'MALE', 'JamesPass'),
('Emma', 'Taylor', 'emma.taylor@example.com', '1999-12-03', 'Kalamata', 'FEMALE', 'Emma2025'),
('William', 'Anderson', 'william.anderson@example.com', '1989-08-17', 'Chania', 'MALE', 'WillStrong'),
('Ava', 'Thomas', 'ava.thomas@example.com', '2001-04-27', 'Rhodes', 'FEMALE', 'AvaSecure'),
('Benjamin', 'Jackson', 'ben.jackson@example.com', '1993-02-11', 'Kavala', 'MALE', 'BenJ2023'),
('Mia', 'White', 'mia.white@example.com', '1996-10-08', 'Serres', 'FEMALE', 'MiaPass22'),
('Lucas', 'Harris', 'lucas.harris@example.com', '1990-01-29', 'Corfu', 'MALE', 'LucasPwd'),
('Charlotte', 'Martin', 'charlotte.martin@example.com', '1998-06-16', 'Nafplio', 'FEMALE', 'Char2024'),
('Alex', 'Lee', 'alex.lee@example.com', '1995-11-05', 'Sparta', 'OTHER', 'AlexUnique');


INSERT INTO ALBUMS ("name", "date", "user-id") 
VALUES 
('Summer 2025', '2025-06-19', 15),
('John''s Album', '2024-01-15', 1),
('Michael''s Photos', '2025-07-23', 3);

INSERT INTO FRIENDS ("user-id1", "user-id2") 
VALUES 
(15, 1),
(15, 2),
(1, 14),
(1, 13),
(1, 9),
(1, 5),
(1, 6),
(1, 2);