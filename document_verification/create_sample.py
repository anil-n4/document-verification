import cv2
import numpy as np

# Create a blank white image
img = np.ones((400, 600, 3), dtype=np.uint8) * 255

# Draw a border
cv2.rectangle(img, (20, 20), (580, 380), (0, 0, 0), 2)

# Add a header
cv2.putText(img, "OFFICIAL IDENTIFICATION CARD", (100, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
cv2.line(img, (100, 70), (500, 70), (0, 0, 0), 2)

# Add a fake photo box
cv2.rectangle(img, (50, 100), (200, 300), (0, 0, 0), 1)
cv2.putText(img, "PHOTO", (90, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (150, 150, 150), 2)

# Add text fields (Name and ID Match database)
cv2.putText(img, "Name: John Doe", (250, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
cv2.putText(img, "DOB: 01/01/1980", (250, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 1)
cv2.putText(img, "ID No: 123456789", (250, 250), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
cv2.putText(img, "Validity: 2030", (250, 300), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 1)

# Save to sample_docs
cv2.imwrite("sample_docs/sample_id.jpg", img)

# Create a forged version (tampered text region)
forged_img = img.copy()
# Blur the ID number slightly and overwrite with a slightly different font weight
cv2.rectangle(forged_img, (250, 220), (500, 260), (255, 255, 255), -1)
cv2.putText(forged_img, "ID No: 999999999", (250, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 0), 3)

cv2.imwrite("sample_docs/forged_id.jpg", forged_img)

print("Sample images created in sample_docs/")
