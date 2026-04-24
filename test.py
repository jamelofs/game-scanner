
import cv2
import numpy as np
import os

import pyautogui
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
    # Replace with your video file path
    video_path = "20260222104829.mp4"
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print("Error: Could not open video file.")
        return

    print("Press 'q' to quit.")
    frame_count = 0
    while True:
        # ret, frame = cap.read()
        frame = cv2.cvtColor(np.array(pyautogui.screenshot()), cv2.COLOR_RGB2BGR)
        # If frame not read correctly, video has ended
        # if not ret:
        #     print("End of video or failed to read frame.")
        #     break
        height, width = frame.shape[:2]
        # crop = frame[250:height-210, 30:width-115]
        crop = frame[250:height-300, 730:width-780]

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
                x1, y1, x2, y2 = line[0]
                cv2.line(crop, (x1, y1), (x2, y2), (0, 255, 0), 2)
                for i in range(len(line_positions)-1):
                    y_top = line_positions[i]
                    # cv2.putText(crop, f"Line {i}", (10, y_top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 1)
                    y_bottom = line_positions[i+1]
                    region = crop[y_top:y_bottom, :]
                    region_height = region.shape[0]
                    if(region_height > 60):  # Skip very small regions
                        filename = f"{output_dir}/frame{frame_count}_region{i}.png"

                        #region = region[5:region_height-5,0:region.shape[1]-0]  # general
                        region = region[15:region_height-15,20:region.shape[1]-320]  # VS numbers
                        #region = region[15:region_height-37,163:region.shape[1]-0]  # VS names
                        #region = region[15:region_height-10,17:region.shape[1]-330]  # SCI numbers
                        #region = region[10:region_height-20,187:region.shape[1]-0]  # SCI names
                        cv2.imwrite(filename, region)
        cv2.imshow("Video (Color)", crop)
        cv2.imshow("Video (Grayscale)", gray)
        # IMMORTALMFKNKLOWN
        # Lostlove1421
        # Wait 25ms between frames (adjust for playback speed)
        if cv2.waitKey(25) & 0xFF == ord('q'):
            break

        frame_count += 1
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
