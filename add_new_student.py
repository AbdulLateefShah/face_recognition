import cv2
import os
import pickle
import face_recognition
import psycopg2

# === PostgreSQL Connection ===
conn = psycopg2.connect(
    host="localhost",
    database="face_recognition_db",
    user="postgres",
    password="5438223"  # <-- your password
)
cursor = conn.cursor()

# === Ask for student details ===
name = input("Enter student's name (must match image file name): ")
major = input("Enter major (e.g., Computer Science): ")
year = input("Enter year (e.g., 2025): ")
standing = input("Enter standing (e.g., Good): ")

# === Webcam capture ===
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Failed to open webcam.")
    exit()

print("Press 's' to save image when ready, or 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Failed to grab frame.")
        break

    cv2.imshow("Add New Student - Press 's' to save", frame)

    key = cv2.waitKey(1)
    if key & 0xFF == ord('s'):
        img_name = f"{name}.jpg"
        save_path = os.path.join("Images", img_name)
        cv2.imwrite(save_path, frame)
        print(f"✅ Image saved as {save_path}")
        break
    elif key & 0xFF == ord('q'):
        print("👋 Exiting without saving.")
        cap.release()
        cv2.destroyAllWindows()
        exit()

cap.release()
cv2.destroyAllWindows()

# === Insert into PostgreSQL ===
cursor.execute("""
    INSERT INTO students (name, major, year, standing) 
    VALUES (%s, %s, %s, %s)
""", (name, major, year, standing))
conn.commit()
print(f"✅ Student '{name}' added to database.")

# === Update encodings ===
print("🔄 Updating encodings...")

encodeList = []
studentIds = []

imagePaths = os.listdir("Images")
for filename in imagePaths:
    if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
        imgPath = os.path.join("Images", filename)
        img = cv2.imread(imgPath)

        if img is None:
            print(f"❌ Could not read image: {filename}")
            continue

        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encodings = face_recognition.face_encodings(imgRGB)

        if encodings:
            encodeList.append(encodings[0])
            studentId = os.path.splitext(filename)[0]
            studentIds.append(studentId)
            print(f"✅ Encoded: {filename} as ID: {studentId}")
        else:
            print(f"⚠️ No face found in: {filename}")

# Save new encodings
with open('EncodeFile.p', 'wb') as f:
    pickle.dump([encodeList, studentIds], f)

print("✅ EncodeFile.p updated successfully!")

# === Close DB connection ===
cursor.close()
conn.close()
print("👋 Database connection closed.")
