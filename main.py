import cv2
import numpy as np
import mediapipe as mp
import os

webcam=cv2.VideoCapture(0)
webcam.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
webcam.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)


folder='palette'
palettes=os.listdir(folder)
palette_list=[]
for imgpath in palettes:
    image=cv2.imread(os.path.join(folder,imgpath))
    image=cv2.resize(image,(1280,100))
    palette_list.append(image)

hands=mp.solutions.hands.Hands()
draw_utils=mp.solutions.drawing_utils
current_palette=0
color=(255,255,255)
xp,yp=0,0
thickness=7
canvas=np.zeros((720,1280,3),np.uint8)
while True:
    _,img=webcam.read()
    img=cv2.flip(img,1)
    rgb_img=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
    results=hands.process(rgb_img)
    img[0:100,0:1280]=palette_list[current_palette]
    captured_hands=results.multi_hand_landmarks

    if captured_hands:
        for hand in captured_hands:
            draw_utils.draw_landmarks(img, hand)
            landmarks=hand.landmark

            index_up=landmarks[8].y<landmarks[6].y
            middle_up=landmarks[12].y<landmarks[10].y

            if index_up and not middle_up:
                x1,y1=(int(landmarks[8].x*1280),int(landmarks[8].y*720))
                cv2.circle(img,(x1,y1),10,color,-1)
                if xp == 0 and yp == 0:
                    xp, yp = x1, y1
                if color==(0,0,0):
                    thickness=50
                elif color!=(0,0,0):
                    thickness=7
                cv2.line(canvas, (xp, yp), (x1, y1), color, thickness)
                xp,yp=x1,y1

            if not index_up:
                xp, yp= 0 , 0
            if index_up and middle_up:
                x1, y1 = (int(landmarks[8].x * 1280), int(landmarks[8].y * 720))
                x2, y2 = (int(landmarks[12].x * 1280), int(landmarks[12].y * 720))
                # cv2.rectangle(img,(x1,y1),(x2,y2),(255,0,0),-1)
                if current_palette==4 and y1>120:
                        center=(x1,y1)
                        radius=int(np.hypot(x2-x1,y2-y1))
                        cv2.circle(canvas,center,radius,color,thickness)
                elif current_palette==5 and y1>120:
                    cv2.rectangle(canvas,(x1,y1),(x2,y2),color,thickness)
                elif current_palette==6 and y1>120:
                    pt1 = (x1, y1)
                    pt2 = (x1 - abs(x2 - x1) // 2, y2)
                    pt3 = (x1 + abs(x2 - x1) // 2, y2)
                    pts = np.array([pt1, pt2, pt3], np.int32)
                    cv2.polylines(canvas, [pts], isClosed=True, color=color, thickness=3)
                xp,yp=0,0
                if int(landmarks[8].y * 720) < 120:
                    if 170<x1<200:
                        current_palette=0
                        color=(255,255,255)
                        cv2.putText(img,'white',(x1,y1),cv2.FONT_HERSHEY_SIMPLEX,1,color,2)
                    elif 310<x1<350:
                        color=(0,255,0)
                        cv2.putText(img, 'green', (x1, y1), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
                        current_palette = 1
                    elif 470<x1<530:
                        color=(0,0,255)
                        cv2.putText(img, 'red', (x1, y1), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
                        current_palette = 2
                    elif 600<x1<660:
                        color=(255,0,0)
                        cv2.putText(img, 'blue', (x1, y1), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
                        current_palette = 3
                    elif 740<x1<790:
                        cv2.putText(img, 'circle', (x1, y1), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
                        current_palette = 4
                    elif 820<x1<890:
                        cv2.putText(img, 'rectangle', (x1, y1), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
                        current_palette = 5
                    elif 940<x1<1000:
                        cv2.putText(img, 'triangle', (x1, y1), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
                        current_palette = 6
                    elif 1100<x1<1200:
                        cv2.putText(img, 'eraser', (x1, y1), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
                        current_palette = 7
                        color=(0,0,0)

    gray=cv2.cvtColor(canvas,cv2.COLOR_BGR2GRAY)
    _,mask_inv=cv2.threshold(gray,50,255,cv2.THRESH_BINARY_INV)
    mask_inv=cv2.cvtColor(mask_inv,cv2.COLOR_GRAY2BGR)
    img=cv2.bitwise_and(img,mask_inv)
    img=cv2.bitwise_or(canvas,img)
    cv2.imshow('Virtual Painter',img)
    if cv2.waitKey(1) & 0xFF==ord('q'):
        break
webcam.release()
cv2.destroyAllWindows()
