import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
from .utlis import *
from .sudukoSolver import solve
import cv2


def sudokuMain(image):
    ########################################################################
    heightImg = 450
    widthImg = 450
    model = intializePredectionModel()  # LOAD THE CNN MODEL
    ########################################################################


    # 1. PREPARE THE IMAGE
    img = cv2.imread(image)
    # RESIZE IMAGE TO MAKE IT A SQUARE IMAGE
    img = cv2.resize(img, (widthImg, heightImg))

    # CREATE A BLANK IMAGE FOR TESTING DEBUGING IF REQUIRED
    imgBlank = np.zeros((heightImg, widthImg, 3), np.uint8)
    imgThreshold = preProcess(img)
    # cv2.imshow('preprocess frame', imgThreshold)

    # #### 2. FIND ALL COUNTOURS
    imgContours = img.copy()  # COPY IMAGE FOR DISPLAY PURPOSES
    imgBigContour = img.copy()  # COPY IMAGE FOR DISPLAY PURPOSES
    contours, hierarchy = cv2.findContours(
        imgThreshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)  # FIND ALL CONTOURS
    cv2.drawContours(imgContours, contours, -1, (0, 255, 0),
                    3)  # DRAW ALL DETECTED CONTOURS
    # cv2.imshow('courtors', imgContours)


    # 3. FIND THE BIGGEST COUNTOUR AND USE IT AS SUDOKU
    biggest, maxArea = biggestContour(contours)  # FIND THE BIGGEST CONTOUR

    if biggest.size != 0:
        biggest = reorder(biggest)
        cv2.drawContours(imgBigContour, biggest, -1, (0, 0, 255),
                        25)  # DRAW THE BIGGEST CONTOUR
        # cv2.imshow("Big Contours", imgBigContour)

        pts1 = np.float32(biggest)  # PREPARE POINTS FOR WARP
        pts2 = np.float32([[0, 0], [widthImg, 0], [0, heightImg], [
                        widthImg, heightImg]])  # PREPARE POINTS FOR WARP
        matrix = cv2.getPerspectiveTransform(pts1, pts2)  # GER
        imgWarpColored = cv2.warpPerspective(img, matrix, (widthImg, heightImg))
        imgDetectedDigits = imgBlank.copy()
        imgWarpColored = cv2.cvtColor(imgWarpColored, cv2.COLOR_BGR2GRAY)

        # 4. SPLIT THE IMAGE AND FIND EACH DIGIT AVAILABLE
        imgSolvedDigits = imgBlank.copy()
        boxes = splitBoxes(imgWarpColored)

        numbers = getPredection(boxes, model)
        imgDetectedDigits = displayNumbers(
            imgDetectedDigits, numbers, color=(104, 143, 0))
        # cv2.imshow('Numbers', imgDetectedDigits)

        numbers = np.asarray(numbers)
        posArray = np.where(numbers > 0, 0, 1)

        # 5. FIND SOLUTION OF THE BOARD
        board = np.array_split(numbers, 9)
        try:
            solve(board)
        except:
            pass
        
        flatList = []
        for sublist in board:
            for item in sublist:
                flatList.append(item)
        solvedNumbers = flatList*posArray
        imgSolvedDigits = displayNumbers(imgSolvedDigits, solvedNumbers, color=(66, 224, 250))
        # cv2.imshow("Solved Number", imgSolvedDigits)

        # #### 6. OVERLAY SOLUTION
        pts2 = np.float32(biggest)  # PREPARE POINTS FOR WARP
        pts1 = np.float32([[0, 0], [widthImg, 0], [0, heightImg], [
                        widthImg, heightImg]])  # PREPARE POINTS FOR WARP
        matrix = cv2.getPerspectiveTransform(pts1, pts2)  # GER
        
        imgInvWarpColored = img.copy()
        imgInvWarpColored = cv2.warpPerspective(
            imgSolvedDigits, matrix, (widthImg, heightImg))
        inv_perspective = cv2.addWeighted(imgInvWarpColored, 1, img, 0.5, 1)
        imgDetectedDigits = drawGrid(imgDetectedDigits)
        imgSolvedDigits = drawGrid(imgSolvedDigits)
        
        # cv2.imshow("imgSolvedDigits", (imgDetectedDigits + imgSolvedDigits))
        # if cv2.waitKey(0):
        #     cv2.destroyAllWindows()
        return (inv_perspective, (imgDetectedDigits + imgSolvedDigits))
    else:
        print("No Sudoku Found")
        # Return blank/original image placeholders so caller doesn't throw TypeError on unpacking
        # Create a blank image same size as standard template output
        imgBlank = np.zeros((heightImg, widthImg, 3), np.uint8)
        imgOriginal = cv2.imread(image)
        if imgOriginal is not None:
            imgOriginal = cv2.resize(imgOriginal, (widthImg, heightImg))
        else:
            imgOriginal = imgBlank
        return (imgOriginal, imgBlank)