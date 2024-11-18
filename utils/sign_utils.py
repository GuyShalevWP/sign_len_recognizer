import numpy as np


class SignUtils:
    """
    Utility class for processing and extracting features related to hand movement,
    facial expressions, and relative positions in sign language data.
    """

    # @staticmethod
    # def calculate_movement(current_landmarks: list[object], previous_landmarks: list[object]) -> list[float]:
    #     """
    #     Calculates the movement (displacement) of landmarks between two frames.

    #     :param current_landmarks: List of current frame landmarks.
    #     :param previous_landmarks: List of previous frame landmarks.
    #     :return: List of displacement values (dx, dy, dz) for each landmark.
    #     """
    #     movements = []
    #     for curr, prev in zip(current_landmarks, previous_landmarks):
    #         dx = curr.x - prev.x
    #         dy = curr.y - prev.y
    #         dz = curr.z - prev.z
    #         movements.extend([dx, dy, dz])
    #     return movements
    @staticmethod
    def calculate_movement(current_landmarks: np.ndarray, previous_landmarks: np.ndarray) -> list[float]:
        """
        Calculates the movement (displacement) of landmarks between two frames.

        :param current_landmarks: NumPy array of current frame landmarks (n_landmarks, 3).
        :param previous_landmarks: NumPy array of previous frame landmarks (n_landmarks, 3).
        :return: List of displacement values (dx, dy, dz) for each landmark.
        """
        # Ensure both inputs are NumPy arrays
        current_landmarks = np.array(current_landmarks)
        previous_landmarks = np.array(previous_landmarks)

        # Handle mismatched shapes by padding or truncating to the smaller size
        min_landmarks = min(current_landmarks.shape[0], previous_landmarks.shape[0])
        current_landmarks = current_landmarks[:min_landmarks]
        previous_landmarks = previous_landmarks[:min_landmarks]

        # Calculate displacement (dx, dy, dz) for each landmark
        movements = current_landmarks - previous_landmarks  # Element-wise subtraction
        return movements.flatten().tolist()  # Flatten and return as a list

    @staticmethod
    def calculate_relative_position(
        landmarks: list[object], reference_points: list[object]
    ) -> list[float]:
        """
        Calculates the relative positions of a set of landmarks with respect to reference points.

        :param landmarks: List of landmarks to calculate positions for.
        :param reference_points: List of reference points (e.g., body or face landmarks).
        :return: List of relative positions (dx, dy, dz) for each landmark.
        """
        if not landmarks or not reference_points:
            return []

        # Calculate the reference point center
        center_x = sum(point.x for point in reference_points) / len(reference_points)
        center_y = sum(point.y for point in reference_points) / len(reference_points)
        center_z = sum(point.z for point in reference_points) / len(reference_points)

        # Calculate relative positions
        relative_positions = []
        for lm in landmarks:
            relative_positions.extend([
                lm.x - center_x,
                lm.y - center_y,
                lm.z - center_z
            ])

        return relative_positions

    # @staticmethod
    # def calculate_velocity(current_landmarks: list[object], previous_landmarks: list[object], dt: float) -> list[float]:
    #     """
    #     Calculates the velocity of landmarks between two frames.

    #     :param current_landmarks: List of current frame landmarks.
    #     :param previous_landmarks: List of previous frame landmarks.
    #     :param dt: Time difference between the frames.
    #     :return: List of velocity values (vx, vy, vz) for each landmark.
    #     """
    #     if dt == 0:
    #         return [0.0] * (len(current_landmarks) * 3)  # No movement if time difference is zero

    #     velocities = []
    #     for curr, prev in zip(current_landmarks, previous_landmarks):
    #         vx = (curr.x - prev.x) / dt
    #         vy = (curr.y - prev.y) / dt
    #         vz = (curr.z - prev.z) / dt
    #         velocities.extend([vx, vy, vz])
    #     return velocities

    @staticmethod
    def calculate_velocity(current_landmarks: np.ndarray, previous_landmarks: np.ndarray, dt: float) -> list[float]:
        """
        Calculates the velocity of landmarks between two frames.

        :param current_landmarks: NumPy array of current frame landmarks (n_landmarks, 3).
        :param previous_landmarks: NumPy array of previous frame landmarks (n_landmarks, 3).
        :param dt: Time difference between the frames.
        :return: List of velocity values (vx, vy, vz) for each landmark.
        """
        if dt == 0:
            return [0.0] * (len(current_landmarks.flatten()))  # No movement if time difference is zero

        # Ensure both inputs are NumPy arrays
        current_landmarks = np.array(current_landmarks)
        previous_landmarks = np.array(previous_landmarks)

        # Align shapes by truncating to the smaller size
        min_landmarks = min(current_landmarks.shape[0], previous_landmarks.shape[0])
        current_landmarks = current_landmarks[:min_landmarks]
        previous_landmarks = previous_landmarks[:min_landmarks]

        # Calculate velocity (vx, vy, vz) for each landmark
        velocities = (current_landmarks - previous_landmarks) / dt  # Element-wise division
        return velocities.flatten().tolist()  # Flatten and return as a list


    @staticmethod
    def calculate_finger_angles(hand_landmarks: list[object]) -> list[float]:
        """
        Calculates the angles between finger joints for a single hand.

        :param hand_landmarks: List of landmarks for a single hand.
        :return: List of angles between finger joints.
        """
        if not hand_landmarks:
            return []

        angles = []
        # Define finger joint groups (e.g., [MCP, PIP, DIP, TIP])
        finger_joints = [
            [5, 6, 7, 8],  # Index finger
            [9, 10, 11, 12],  # Middle finger
            [13, 14, 15, 16],  # Ring finger
            [17, 18, 19, 20],  # Pinky finger
        ]

        for joints in finger_joints:
            for i in range(len(joints) - 2):  # Calculate angle at each joint (except the last)
                p1 = hand_landmarks[joints[i]]
                p2 = hand_landmarks[joints[i + 1]]
                p3 = hand_landmarks[joints[i + 2]]

                # Compute angle using the cosine rule
                v1 = np.array([p1.x - p2.x, p1.y - p2.y, p1.z - p2.z])
                v2 = np.array([p3.x - p2.x, p3.y - p2.y, p3.z - p2.z])
                cos_theta = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
                angle = np.degrees(np.arccos(np.clip(cos_theta, -1.0, 1.0)))
                angles.append(angle)

        return angles
    
    @staticmethod
    def extract_hand_features(hand_landmarks1: list[object], hand_landmarks2: list[object] = None) -> dict[str, float | None]:
        """
        Extracts various features related to a single hand or between two hands.

        :param hand_landmarks1: Landmarks of the first hand.
        :param hand_landmarks2: Landmarks of the second hand (optional).
        :return: Dictionary of features, including openness, hand-to-hand distance, etc.
        """
        features = {}

        # Calculate hand openness for the first hand
        if hand_landmarks1:
            wrist = hand_landmarks1[0]
            fingertips = [hand_landmarks1[i] for i in [4, 8, 12, 16, 20]]
            distances = [
                SignUtils.calculate_distance(wrist, fingertip) for fingertip in fingertips
            ]
            features["openness_hand1"] = sum(distances) / len(distances)

        # Calculate hand openness for the second hand (if provided)
        if hand_landmarks2:
            wrist = hand_landmarks2[0]
            fingertips = [hand_landmarks2[i] for i in [4, 8, 12, 16, 20]]
            distances = [
                SignUtils.calculate_distance(wrist, fingertip) for fingertip in fingertips
            ]
            features["openness_hand2"] = sum(distances) / len(distances)

        # Calculate hand-to-hand distance (if both hands are provided)
        if hand_landmarks1 and hand_landmarks2:
            wrist1 = hand_landmarks1[0]
            wrist2 = hand_landmarks2[0]
            features["hand_to_hand_distance"] = SignUtils.calculate_distance(wrist1, wrist2)

        return features

    @staticmethod
    def calculate_distance(point_a: object, point_b: object) -> float:
        """
        Calculates the Euclidean distance between two landmarks.

        :param point_a: First landmark.
        :param point_b: Second landmark.
        :return: Euclidean distance.
        """
        return ((point_a.x - point_b.x) ** 2 +
                (point_a.y - point_b.y) ** 2 +
                (point_a.z - point_b.z) ** 2) ** 0.5

    @staticmethod
    def calculate_facial_expression(face_landmarks: list[object]) -> dict[str, float | None]:
        """
        Calculates facial expression features from face landmarks, including mouth openness, 
        eyebrow positions/angles, and lip curvature for expressions like smiles or frowns.

        :param face_landmarks: List of facial landmarks.
        :return: Dictionary of extracted features or None if landmarks are unavailable.
        """
        if not face_landmarks:
            return None

        features = {}

        # Example: Mouth openness
        upper_lip = face_landmarks[13]
        lower_lip = face_landmarks[14]
        mouth_openness = np.linalg.norm(
            np.array([upper_lip.x, upper_lip.y, upper_lip.z]) - np.array([lower_lip.x, lower_lip.y, lower_lip.z])
        )
        features["mouth_openness"] = mouth_openness

        # Example: Lip curvature
        left_lip = face_landmarks[61]
        right_lip = face_landmarks[291]
        lip_center = face_landmarks[0]
        curvature = ((left_lip.y + right_lip.y) / 2) - lip_center.y
        features["lip_curvature"] = curvature

        # Example: Eyebrow angles
        left_eyebrow_inner = face_landmarks[55]
        left_eyebrow_outer = face_landmarks[70]
        left_eye_top = face_landmarks[159]
        left_eyebrow_angle = np.arctan2(
            left_eyebrow_inner.y - left_eye_top.y, left_eyebrow_inner.x - left_eye_top.x
        ) - np.arctan2(
            left_eyebrow_outer.y - left_eye_top.y, left_eyebrow_outer.x - left_eye_top.x
        )
        features["left_eyebrow_angle"] = np.degrees(left_eyebrow_angle)

        right_eyebrow_inner = face_landmarks[336]
        right_eyebrow_outer = face_landmarks[276]
        right_eye_top = face_landmarks[386]
        right_eyebrow_angle = np.arctan2(
            right_eyebrow_inner.y - right_eye_top.y, right_eyebrow_inner.x - right_eye_top.x
        ) - np.arctan2(
            right_eyebrow_outer.y - right_eye_top.y, right_eyebrow_outer.x - right_eye_top.x
        )
        features["right_eyebrow_angle"] = np.degrees(right_eyebrow_angle)

        return features

    @staticmethod
    def temporal_smoothing(data: list[float], window_size: int = 5) -> list[float]:
        """
        Applies a moving average filter to smooth temporal data.

        :param data: List of numerical data to smooth.
        :param window_size: Size of the moving average window.
        :return: Smoothed data.
        """
        smoothed = np.convolve(data, np.ones(window_size) / window_size, mode="valid").tolist()
        return smoothed

    @staticmethod
    def aggregate_features(features: list[dict]) -> dict[str, float]:
        """
        Aggregates temporal features into statistical summaries.

        :param features: List of feature dictionaries from multiple frames.
        :return: Dictionary of aggregated features.
        """
        aggregated = {}
        for key in features[0].keys():
            values = [frame[key] for frame in features if key in frame]
            aggregated[f"{key}_mean"] = np.mean(values)
            aggregated[f"{key}_std"] = np.std(values)
            aggregated[f"{key}_max"] = np.max(values)
            aggregated[f"{key}_min"] = np.min(values)
        return aggregated

    @staticmethod
    def normalize_landmarks(landmarks: list[object], mode: str = "bounding_box") -> list[float]:
        """
        Normalizes landmarks based on the specified mode.

        :param landmarks: List of landmarks to normalize.
        :param mode: Normalization mode:
            - "bounding_box": Normalize based on the bounding box of landmarks.
            - "global": Normalize relative to a global reference point.
        :return: List of normalized (x, y, z) coordinates.
        """
        if not landmarks:
            return []

        if mode == "bounding_box":
            x_coords = [lm.x for lm in landmarks]
            y_coords = [lm.y for lm in landmarks]
            z_coords = [lm.z for lm in landmarks]

            min_x, min_y, min_z = min(x_coords), min(y_coords), min(z_coords)
            max_x, max_y, max_z = max(x_coords), max(y_coords), max(z_coords)

            normalized = []
            for lm in landmarks:
                normalized.extend([
                    (lm.x - min_x) / (max_x - min_x) if max_x - min_x != 0 else 0,
                    (lm.y - min_y) / (max_y - min_y) if max_y - min_y != 0 else 0,
                    (lm.z - min_z) / (max_z - min_z) if max_z - min_z != 0 else 0,
                ])
            return normalized

        elif mode == "global":
            reference = landmarks[0]
            return [
                coord - ref
                for lm in landmarks
                for coord, ref in zip((lm.x, lm.y, lm.z), (reference.x, reference.y, reference.z))
            ]

        raise ValueError(f"Unsupported normalization mode: {mode}")
