
from importlib.metadata import files

import cv2
import numpy as np
import os
import pyautogui
def process_capture_images(screenshotdir, foundNum, foundName,output):
    images_folder = "vsNum"
    name_folder = "vsName"
    image_files_num = [
        os.path.join(images_folder, f)
        for f in os.listdir(images_folder)
        if f.endswith(('.jpg', '.png', '.PNG')) and f not in foundNum
    ]    
    templates_num = [cv2.imread(f) for f in image_files_num]
    templates_gray_num = [cv2.cvtColor(t, cv2.COLOR_BGR2GRAY) for t in templates_num]


    image_files_name = [
        os.path.join(name_folder, f)
        for f in os.listdir(name_folder)
        if f.endswith(('.jpg', '.png', '.PNG')) and f not in foundName
    ]    
    templates_name = [cv2.imread(f) for f in image_files_name]
    templates_name_gray = [cv2.cvtColor(t, cv2.COLOR_BGR2GRAY) for t in templates_name]
    
    frames = [os.path.join(screenshotdir, f) for f in os.listdir(screenshotdir) if f.endswith(('.jpg','.png', '.PNG'))]
    for framex in frames:
    # Crop frame
        frame = cv2.imread(framex)
        height, width = frame.shape[:2]
        frame_crop = frame.copy()
        frame_draw = frame_crop.copy()

        # Convert cropped frame to grayscale
        frame_gray = cv2.cvtColor(frame_crop, cv2.COLOR_BGR2GRAY)

        # Template matching on cropped frame
        for idx, template_gray in enumerate(templates_gray_num):
            h, w = template_gray.shape

            if h > frame_gray.shape[0] or w > frame_gray.shape[1]:
                continue

            res = cv2.matchTemplate(frame_gray, template_gray, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(res)
            if max_val > 0.95:
                top_left = max_loc
                bottom_right = (top_left[0] + w, top_left[1] + h)

                # Draw rectangle and text live
                cv2.rectangle(frame_draw, top_left, bottom_right, (0, 255, 0), 3)
                cv2.putText(frame_draw, f"Matched: {os.path.basename(image_files_num[idx])}",
                            (top_left[0], max(top_left[1]-10, 0)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
                for idxn, template_gray_name in enumerate(templates_name_gray):
                    h, w = template_gray_name.shape

                    if h > frame_gray.shape[0] or w > frame_gray.shape[1]:
                        continue

                    res = cv2.matchTemplate(frame_gray, template_gray_name, cv2.TM_CCOEFF_NORMED)
                    _, max_val, _, max_loc = cv2.minMaxLoc(res)
                    if max_val > 0.92:
                        top_left = max_loc
                        bottom_right = (top_left[0] + w, top_left[1] + h)
                        cv2.rectangle(frame_draw, top_left, bottom_right, (255, 0, 0), 3)
                        cv2.putText(frame_draw, f"Matched: {os.path.basename(image_files_num[idx])}",
                                    (top_left[0], max(top_left[1]-10, 0)),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,0,0), 2)
                        print(f"Matched: {os.path.basename(image_files_num[idx])} with {os.path.basename(image_files_name[idxn])}")
                        foundNum.append(os.path.basename(image_files_num[idx]))
                        foundName.append(os.path.basename(image_files_name[idxn]))
                        
                        output[int(os.path.basename(image_files_num[idx])[:-4])] = os.path.basename(image_files_name[idxn])[:-4]
def remove_close_lines(lines, distance_threshold=17):
    """Remove lines that are very close to each other (horizontal lines)."""
    if lines is None:
        return []
    
    filtered_lines = []
    lines_sorted = sorted(lines, key=lambda l: l[0][1])  # sort by y1

    for line in lines_sorted:
        x1, y1, x2, y2 = line[0]
        keep = True
        for f_line in filtered_lines:
            fx1, fy1, fx2, fy2 = f_line[0]
            # Check if y coordinates are within distance threshold
            if abs(y1 - fy1) < distance_threshold:
                keep = False
                break
        if keep:
            filtered_lines.append(line)
    return filtered_lines
def main():

    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    foundNum = []
    foundName = []
    output = {}
    print("Press 'q' to quit.")
    frame_count = 0
    while True:
        inputt = input("Press Enter to capture screen...")
        if(inputt == 'q'):
            break
        if(inputt == 'd'):
            filelist = [ f for f in os.listdir('output')]
            for f in filelist:
                os.remove(os.path.join('output', f))
        if(inputt == 'p'):
             for key in sorted(output.keys()):
                print(f"{key}: {output[key]}")
        frame = cv2.cvtColor(np.array(pyautogui.screenshot()), cv2.COLOR_RGB2BGR)
        height, width = frame.shape[:2]
        crop = frame[250:height-295, 730:width-780]

        # Convert to grayscale (optional)
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        min_line_length = 330  # minimum line length in pixels
        max_line_gap = 5      # maximum allowed gap between line segments

        lines = cv2.HoughLinesP(
            edges,
            rho=1,
            theta=np.pi / 180,
            threshold=100,
            minLineLength=min_line_length,
            maxLineGap=max_line_gap
        )
        if lines is not None:
            horizontal_lines = [line for line in lines if abs(line[0][1] - line[0][3]) < 5]
            # Remove lines that are very close to each other
            unique_lines = remove_close_lines(horizontal_lines, distance_threshold=10)
            line_positions = sorted([line[0][1] for line in unique_lines])
            for line in unique_lines:
                for i in range(len(line_positions)-1):
                    y_top = line_positions[i]
                    y_bottom = line_positions[i+1]
                    region = crop[y_top:y_bottom, :]
                    region_height = region.shape[0]
                    if(region_height > 60):  # Skip very small regions
                        filename = f"{output_dir}/frame{frame_count}_region{i}.png"
                        cv2.imwrite(filename, region)
        frame_count += 1
        cv2.imshow("Video (Color)", crop)
        cv2.imshow("Video (Grayscale)", gray)

        # Wait 25ms between frames (adjust for playback speed)

        process_capture_images("output", foundNum, foundName,output)
    cv2.destroyAllWindows()
    sorted_keys = sorted(output.keys())
    for key in sorted_keys:
        print(f"{output[key]}")
if __name__ == "__main__":
    main()


