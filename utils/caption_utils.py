"""
Manages the loading, displaying, and cleaning of images.
"""
import cv2

class CaptionManager:
    def __init__(self) -> None:
        """
        Initializes the CaptionManager to handle subtitle display.
        """
        self.max_width_ratio=0.7 
        self.max_lines=2
        self.line_height = 30

    def add_subtitle(self, frame, text):
        """
        Adds subtitles to the bottom of the video frame.

        Parameters
        ----------
        frame: The video frame where the subtitles will be added.
        text: The text string to display as subtitles.

        Returns
        ----------
        The updated frame with subtitles overlaid.
        """
        
        H, W, _ = frame.shape
        max_width = int(W * self.max_width_ratio)
        subtitle_height = self.line_height * self.max_lines
        overlay = frame.copy()
        
        # Split text into words and wrap into lines
        words = text.split()
        lines, current_line = [], ""

        for word in words:
            test_line = f"{current_line} {word}".strip()
            text_size = cv2.getTextSize(test_line, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
            if text_size[0] <= max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)

        # Handle overflow: Only keep the last max_lines lines
        if len(lines) > self.max_lines:
            lines = lines[-self.max_lines:]

        # Draw each line on the frame
        start_y = H - subtitle_height
        for i, line in enumerate(lines):
            text_size = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
            text_x = (W - text_size[0]) // 2
            text_y = start_y + i * self.line_height + self.line_height - 10

            # Draw rectangle background for each line
            subtitle_x1 = text_x - 10
            subtitle_x2 = text_x + text_size[0] + 10
            subtitle_y1 = text_y - self.line_height + 10
            subtitle_y2 = text_y + 10
            cv2.rectangle(overlay, (subtitle_x1, subtitle_y1), (subtitle_x2, subtitle_y2), (0, 0, 0), -1)

            # Draw the text on top
            cv2.putText(overlay, line, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)

        # Merge the overlay with transparency
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
        return frame