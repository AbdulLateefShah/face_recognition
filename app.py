import cv2
import numpy as np
import face_recognition
import pickle
import psycopg2
import os
from datetime import datetime

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "face_recognition_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "5438223")

try:
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    cursor = conn.cursor()
    print("✅ Connected to PostgreSQL database")
except Exception as e:
    print("❌ Database connection failed:", e)


# === Load Encodings ===
try:
    print("Loading Encode File ...")
    with open('EncodeFile.p', 'rb') as file:
        encodeListKnown, studentNames = pickle.load(file)
    print("✅ Encode File Loaded")
except FileNotFoundError:
    print("❌ EncodeFile.p not found. Please generate it first.")
    exit()

# === Webcam Setup ===
source = "rtsp://admin:ADMIN%40123@192.168.0.2:554/Streaming/Channels/101"
cap = cv2.VideoCapture(source)

if not cap.isOpened():
    print("❌ Failed to open webcam. Check camera device mapping in Docker.")
    exit()

print("🎥 Press 'q' to exit the application")

# === Main Loop ===
while True:
    success, img = cap.read()
    if not success:
        print("⚠️ Failed to grab frame")
        break

    # Resize & Convert for speed
    imgS = cv2.resize(img, (0, 0), fx=0.25, fy=0.25)
    imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

    # Detect faces & encode
    faceCurFrame = face_recognition.face_locations(imgS)
    encodeCurFrame = face_recognition.face_encodings(imgS, faceCurFrame)

    for encodeFace, faceLoc in zip(encodeCurFrame, faceCurFrame):
        faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
        matchIndex = np.argmin(faceDis)

        if faceDis[matchIndex] < 0.5:
            student_name = studentNames[matchIndex]

            # Fetch student record from DB
            cursor.execute("SELECT id FROM students WHERE name = %s", (student_name,))
            row = cursor.fetchone()

            if row:
                student_db_id = row[0]

                # Check if attendance already marked today
                cursor.execute("""
                    SELECT 1 FROM attendance 
                    WHERE student_id = %s AND DATE(timestamp) = CURRENT_DATE
                """, (student_db_id,))
                record = cursor.fetchone()

                if not record:
                    cursor.execute("INSERT INTO attendance (student_id) VALUES (%s)", (student_db_id,))
                    conn.commit()
                    print(f"🟢 Attendance marked for {student_name}")
                else:
                    print(f"ℹ️ Attendance already marked today for {student_name}")

                # Draw rectangle & name
                y1, x2, y2, x1 = [v * 4 for v in faceLoc]
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.rectangle(img, (x1, y2 - 35), (x2, y2), (0, 255, 0), cv2.FILLED)
                cv2.putText(img, student_name, (x1 + 6, y2 - 6),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            else:
                print(f"⚠️ {student_name} not found in DB. Please add to DB first.")
        else:
            print("❌ No match found.")

    cv2.imshow("Webcam", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("👋 Exiting...")
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
cursor.close()
conn.close()
print("👋 Closed database connection and webcam.")
