# Lumina - Advanced Image Processor 🎨🤖

Lumina is a premium, full-stack advanced image processing application designed to bring powerful image manipulation and artificial intelligence analysis capabilities to the web. 

By utilizing modern web technologies for a seamless **glassmorphic** user interface and robust Python libraries for the backend, Lumina allows users to apply core adjustments, advanced computer vision filters, and deep-learning-based AI analysis directly to their images in real-time.

## 🚀 Features

### Core Adjustments (Powered by Pillow)
- **Brightness & Contrast:** Enhance the dynamic range and lighting of your images.
- **Saturation:** Boost or mute colors.
- **Blur:** Apply Gaussian blur for depth-of-field or softening effects.

### Advanced Filters (Powered by OpenCV)
- **Color Shifts:** Adjust hue dynamically.
- **Premium Stylization:** Apply cinematic, cyberpunk, vintage, and polaroid effects.
- **Vision Algorithms:** Apply Canny Edge Detection and Pencil Sketch effects.

### AI Engine (Powered by TensorFlow/Keras)
- **Object Recognition:** Uses the pre-trained `MobileNetV2` deep learning architecture.
- **Visual AI Overlay:** The AI infers the dominant objects in the image and overlays the predictions and confidence scores natively using OpenCV.

### Premium UI/UX
- **Glassmorphism:** Frosted glass panels and blur effects.
- **Dynamic Backgrounds:** Floating, animated CSS gradient meshes.
- **Compare Mode:** Click and hold to seamlessly switch between the original and edited image.

## 🛠️ Technologies Used

### Frontend (Client-Side)
- **HTML5 & CSS3:** For structuring and creating the glassmorphism and modern UI.
- **Vanilla JavaScript:** Fetches data from the backend asynchronously and manipulates the HTML5 Canvas to render the images without reloading the page.

### Backend (Server-Side)
- **Python (Flask):** Provides the lightweight, high-performance API server.
- **Pillow (PIL):** Python Imaging Library used for rapid, pixel-level standard adjustments.
- **OpenCV:** Open Source Computer Vision library used for matrix transformations and complex stylistic filters.
- **TensorFlow & Keras:** Deep Learning libraries used for the AI analysis inference engine.

## 💻 Running the Project Locally

### Prerequisites
Make sure you have Python installed. It's recommended to run this in a virtual environment.

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Backend Server
```bash
python app.py
```
*The server will start on `http://localhost:5000`.*

### 3. Open the Frontend
Simply double-click `index.html` to open the application in your browser and start processing images!

---
*Created by [Vaishnavi](https://github.com/Vaishnavi212121)*
