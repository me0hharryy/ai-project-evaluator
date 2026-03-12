# 🚀 AI Open Source Project Evaluator

![hero banner](/Users/hharryy/Desktop/Code-Playground/ai-project-evaluator/evaluator_hero_banner.png)

A sleek, minimalistic, and highly analytical web application that evaluates open-source GitHub repositories using advanced metrics and custom AI-like heuristic algorithms. Built with a pristine Black & White aesthetic and subtle green accents, it delivers deep insights into any repository's health, codebase complexity, and community activity.

---

## ✨ Features

- **Granular Tech Stack Breakdown**: Fetches exact byte-level language compositions and visually represents them using a sleek monochromatic progress bar.
- **Advanced Developer Skill Score**: A dynamic SVG-animated score out of 100 calculated using community validation (stars/forks), language complexity weighting, and contributor activity.
- **Repository Health Grid**: A 4-block analytical grid detailing 30-day commit volume, count of active contributors, average issue resolution times, and current open issues.
- **AI Project Summary**: Employs a simulated typewriter effect to produce a natural-language analysis of the repo's purpose, momentum, and health.
- **12-Week Contribution Matrix**: A beautiful, interactive CSS-grid mimicking the classic GitHub contribution graph, stylized in dark, muted greens for professional cohesion.
- **Pixel-Perfect Minimal Design**: Zero reliance on CSS frameworks. Pure vanilla HTML/CSS crafted with glassmorphism, smooth micro-animations, and the `Inter` font.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.10+, Flask, Requests, Gunicorn
- **Frontend**: Vanilla HTML5, CSS3 (Custom Variables, Keyframe Animations), Vanilla JavaScript (ES6+ Fetch API, DOM Manipulation)
- **Data Source**: Official GitHub REST API v3

---

## 🚀 Getting Started

Follow these instructions to get a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites

You will need Python 3 installed on your machine.

- [Download Python](https://www.python.org/downloads/)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/ai-project-evaluator.git
   cd ai-project-evaluator
   ```

2. **Set up a virtual environment (Recommended)**
   ```bash
   python3 -m venv venv
   
   # For macOS/Linux
   source venv/bin/activate
   
   # For Windows
   .\venv\Scripts\activate
   ```

3. **Install the dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **(Optional) Add a GitHub Token**
   To avoid GitHub API rate limits, especially if evaluating many repositories in succession, it is highly recommended to use a Personal Access Token.
   - Create a `.env` file in the root directory.
   - Add your token: `GITHUB_TOKEN=your_personal_access_token_here`

5. **Run the Application**
   ```bash
   python3 app.py
   ```
   *The server will start on `http://127.0.0.1:5000`*

### Usage

1. Open a browser and navigate to `http://127.0.0.1:5000`.
2. Input any valid GitHub repository URL (e.g., `https://github.com/tiangolo/fastapi` or `https://github.com/facebook/react`).
3. Click **Analyze** and watch the minimal UI construct the metrics!

---

## 🎨 UI Preview

### Landing Page
A distraction-free search experience utilizing sleek gradients and responsive input fields.
*(Add an image of the landing page here)*

### Dashboard Analysis
An exhaustive breakdown of repository metrics, including the contribution graph and the advanced skill score component.
*(Add an image of the dashboard result page here)*

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check. 

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.

---


