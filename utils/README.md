# SignUtils: A Utility Class for Sign Language Feature Extraction

## Overview

The `SignUtils` class provides a set of utilities for processing and extracting features from hand and facial landmarks to support sign language recognition. These methods include calculations for movement, velocity, facial expressions, and hand-to-hand relationships, enabling both static and dynamic sign recognition.

This document outlines the functionality of each method, along with the underlying mathematical concepts.

---

## Table of Contents

1. [Features](#features)
2. [Method Details](#method-details)
    - [calculate_movement](#calculate_movement)
    - [calculate_velocity](#calculate_velocity)
    - [calculate_finger_angles](#calculate_finger_angles)
    - [calculate_facial_expression](#calculate_facial_expression)
    - [temporal_smoothing](#temporal_smoothing)
    - [aggregate_features](#aggregate_features)
    - [normalize_landmarks](#normalize_landmarks)
3. [Usage](#usage)
4. [Mathematical Equations](#mathematical-equations)

---

## Features

-   **Movement**: Measure displacement of landmarks between consecutive frames.
-   **Velocity**: Compute the rate of change of displacement over time.
-   **Finger Angles**: Calculate angles between joints to determine finger postures.
-   **Facial Expression Analysis**: Extract key features such as mouth openness, eyebrow angles, and lip curvature.
-   **Smoothing**: Apply temporal smoothing to reduce noise in time-series data.
-   **Normalization**: Normalize landmark data for consistent analysis.

---

## Method Details

### 1. `calculate_movement`

**Description**: Calculates the displacement of each landmark between two frames.

**Mathematical Equation**:

$$
dx = x*{\text{current}} - x*{\text{previous}}, \quad dy = y*{\text{current}} - y*{\text{previous}}, \quad dz = z*{\text{current}} - z*{\text{previous}}
$$

---

### 2. `calculate_velocity`

**Description**: Computes the velocity of each landmark between two frames over a given time interval.

**Mathematical Equation**:

$$
v_x = \frac{dx}{dt}, \quad v_y = \frac{dy}{dt}, \quad v_z = \frac{dz}{dt}
$$

---

### 3. `calculate_finger_angles`

**Description**: Calculates the angles between finger joints for a single hand using the cosine rule.

**Mathematical Equation**:

$$
\cos(\theta) = \frac{\mathbf{v}\_1 \cdot \mathbf{v}\_2}{\|\mathbf{v}\_1\| \|\mathbf{v}\_2\|}, \quad \text{where } \mathbf{v}\_1 = \mathbf{p}\_2 - \mathbf{p}\_1, \quad \mathbf{v}\_2 = \mathbf{p}\_3 - \mathbf{p}\_2
$$

---

### 4. `calculate_facial_expression`

**Description**:

-   **Mouth Openness**: Distance between the upper lip and lower lip.

    $$
    \text{Mouth Openness} = \sqrt{(x*{\text{upper}} - x*{\text{lower}})^2 + (y*{\text{upper}} - y*{\text{lower}})^2 + (z*{\text{upper}} - z*{\text{lower}})^2}
    $$

-   **Lip Curvature**: Relative vertical position of lip corners to the lip center.

    $$
    \text{Lip Curvature} = \frac{y*{\text{left lip}} + y*{\text{right lip}}}{2} - y\_{\text{lip center}}
    $$

-   **Eyebrow Angles**: Relative angular position of the eyebrow inner and outer points to the top of the eye.
    $$
    \theta = \arctan\left(\frac{y*{\text{inner}} - y*{\text{eye top}}}{x*{\text{inner}} - x*{\text{eye top}}}\right) - \arctan\left(\frac{y*{\text{outer}} - y*{\text{eye top}}}{x*{\text{outer}} - x*{\text{eye top}}}\right)
    $$

---

### 5. `temporal_smoothing`

**Description**: Applies a moving average filter to reduce noise.

**Mathematical Equation**:

$$
\text{Smoothed Data}[i] = \frac{\sum\_{j=i}^{i+n-1} \text{Data}[j]}{n}
$$

where \(n\) is the window size.

---

### 6. `aggregate_features`

**Description**: Aggregates temporal features into statistical summaries.

**Example**:

-   **Mean**:
    $$
    \mu = \frac{\sum x_i}{N}
    $$
-   **Standard Deviation**:
    $$
    \sigma = \sqrt{\frac{\sum (x_i - \mu)^2}{N}}
    $$

---

### 7. `normalize_landmarks`

**Description**: Normalizes landmark coordinates either relative to a bounding box or a global reference point.

-   **Bounding Box**:

    $$
    x' = \frac{x - x*{\text{min}}}{x*{\text{max}} - x*{\text{min}}}, \quad y' = \frac{y - y*{\text{min}}}{y*{\text{max}} - y*{\text{min}}}, \quad z' = \frac{z - z*{\text{min}}}{z*{\text{max}} - z\_{\text{min}}}
    $$

-   **Global**:
    $$
    x' = x - x*{\text{reference}}, \quad y' = y - y*{\text{reference}}, \quad z' = z - z\_{\text{reference}}
    $$

---

## Usage

1. Import the utility:
    ```python
    from utils.sign_utils import SignUtils
    ```
2. Example for calculating movement:
    ```python
    movements = SignUtils.calculate_movement(current_landmarks, previous_landmarks)
    ```

---

## Mathematical Equations

If using a platform that supports rendering LaTeX (e.g., GitHub), the equations will render directly. Otherwise, you can replace them with images of the equations for better visualization.

---

This README provides a clear explanation of each utility, its purpose, and the underlying mathematical equations, making it easy for collaborators or users to understand and use the `SignUtils` class.
