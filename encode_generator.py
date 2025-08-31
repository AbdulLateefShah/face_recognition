import cv2
import face_recognition
import os
import pickle

# === Folder containing student images ===
folderPath = 'Images'
imagePaths = os.listdir(folderPath)

encodeList = []
studentIds = []

print("🔄 Starting encoding...")

for filename in imagePaths:
    if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
        path = os.path.join(folderPath, filename)
        img = cv2.imread(path)

        if img is None:
            print(f"❌ Could not read image: {filename}")
            continue

        # Convert BGR to RGB
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # Encode face
        encodings = face_recognition.face_encodings(imgRGB)

        if encodings:
            encodeList.append(encodings[0])
            studentId = os.path.splitext(filename)[0]
            studentIds.append(studentId)
            print(f"✅ Encoded: {filename} as ID: {studentId}")
        else:
            print(f"⚠️ No face found in: {filename}")

# Save encodings and IDs to file
if encodeList:
    with open('EncodeFile.p', 'wb') as f:
        pickle.dump([encodeList, studentIds], f)
    print("✅ EncodeFile.p created successfully!")
else:
    print("❌ No encodings found. EncodeFile.p not created.")
