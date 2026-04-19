import cv2

coordinates = [] # define a list to save coordinates

print("When image appears, click the center of the three circular objects, then press q")
print("Press q when done")

def click_event(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        coordinates.append((x, y))
        print(f"Clicked at: ({x}, {y})")
        cv2.circle(img, (x, y), 3, (0, 0, 255), -1) # Mark the clicked point
        cv2.imshow('image', img)

img = cv2.imread('example_two_positions.jpg')
#img = cv2.imread('images/part_2.jpg')
cv2.imshow('image', img)

cv2.setMouseCallback('image', click_event)

cv2.waitKey(0)
cv2.destroyAllWindows()

print("Saved coordinates:", coordinates)