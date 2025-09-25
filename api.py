from flask import Flask, request, redirect, url_for, render_template_string

app = Flask(__name__)

# Demo login credentials
USER = "admin"
PASS = "1234"

# ---------------- LOGIN PAGE ----------------
login_html = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Video Background Login</title>
  <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;500;700&display=swap" rel="stylesheet">
  <style>
    body, html {
      height: 100%;
      margin: 0;
      font-family: "Poppins", sans-serif;
      overflow: hidden;
    }
    .bg-video {
      position: fixed;
      right: 0;
      bottom: 0;
      min-width: 100%;
      min-height: 100%;
      object-fit: cover;
      z-index: -2;
    }
    .overlay {
      position: fixed;
      top: 0; left: 0;
      width: 100%; height: 100%;
      background: rgba(0, 0, 0, 0.6);
      z-index: -1;
    }
    .login-box {
      position: absolute;
      top: 50%; left: 50%;
      transform: translate(-50%, -50%);
      width: 380px;
      padding: 40px;
      background: rgba(255, 255, 255, 0.08);
      border-radius: 20px;
      backdrop-filter: blur(12px);
      color: #fff;
      animation: fadeIn 1.2s ease;
    }
    @keyframes fadeIn {
      from { opacity: 0; transform: translate(-50%, -40%); }
      to { opacity: 1; transform: translate(-50%, -50%); }
    }
    .login-box h2 {
      text-align: center;
      margin-bottom: 30px;
      font-size: 28px;
      font-weight: 700;
      color: #00eaff;
      text-shadow: 0 0 10px #00eaff;
    }
    .input-box {
      position: relative;
      margin-bottom: 25px;
    }
    .input-box input {
      width: 100%;
      padding: 14px 18px;
      background: transparent;
      border: 2px solid #00eaff;
      border-radius: 10px;
      font-size: 16px;
      color: #fff;
      outline: none;
      transition: 0.3s;
      box-shadow: 0 0 10px rgba(0,234,255,0.3);
    }
    .input-box input:focus {
      border-color: #00ffb3;
      box-shadow: 0 0 20px #00ffb3;
    }
    .input-box label {
      position: absolute;
      left: 18px;
      top: 50%;
      transform: translateY(-50%);
      color: #aaa;
      font-size: 15px;
      pointer-events: none;
      transition: 0.3s;
    }
    .input-box input:focus + label,
    .input-box input:valid + label {
      top: -8px;
      font-size: 12px;
      color: #00ffb3;
    }
    .btn {
      width: 100%;
      padding: 14px;
      background: linear-gradient(90deg, #00eaff, #00ffb3);
      border: none;
      border-radius: 10px;
      font-size: 16px;
      font-weight: bold;
      color: #000;
      cursor: pointer;
      transition: all 0.3s ease;
      box-shadow: 0 0 20px #00eaff;
    }
    .btn:hover {
      transform: scale(1.05);
      box-shadow: 0 0 35px #00ffb3, 0 0 50px #00eaff;
    }
    .error {
      text-align: center;
      margin-top: 10px;
      color: red;
    }
  </style>
</head>
<body>
  <video autoplay muted loop class="bg-video">
    <source src="static/bg.mp4" type="video/mp4">
  </video>
  <div class="overlay"></div>
  <div class="login-box">
    <h2>Login</h2>
    <form method="POST">
      <div class="input-box">
        <input type="text" name="username" required>
        <label>Username</label>
      </div>
      <div class="input-box">
        <input type="password" name="password" required>
        <label>Password</label>
      </div>
      <button type="submit" class="btn">Login</button>
      {% if error %}
        <p class="error">{{ error }}</p>
      {% endif %}
    </form>
  </div>
</body>
</html>
"""

# ---------------- WELCOME PAGE ----------------
welcome_html = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Welcome</title>
  <style>
    body {
      margin: 0;
      height: 100vh;
      display: flex;
      justify-content: center;
      align-items: center;
      background: linear-gradient(135deg, #1a1a2e, #16213e, #0f3460);
      color: #fff;
      overflow: hidden;
    }
    h1 {
      font-size: 50px;
      text-align: center;
      color: #00f0ff;
      text-shadow: 0 0 20px #00f0ff, 0 0 40px #00eaff;
      animation: glow 2s infinite alternate;
    }
    @keyframes glow {
      from { text-shadow: 0 0 10px #00f0ff, 0 0 20px #00eaff; }
      to   { text-shadow: 0 0 30px #00f0ff, 0 0 60px #00eaff; }
    }
    canvas {
      position: fixed;
      top: 0; left: 0;
      pointer-events: none;
    }
    .logout {
      position: absolute;
      bottom: 40px;
      padding: 12px 20px;
      background: #00f0ff;
      border: none;
      border-radius: 8px;
      font-weight: bold;
      cursor: pointer;
      color: #000;
      transition: 0.3s;
    }
    .logout:hover {
      background: #00ffb3;
      box-shadow: 0 0 20px #00ffb3;
      transform: scale(1.1);
    }
  </style>
</head>
<body>
  <h1>🎉 Welcome, {{ user }}! 🎉</h1>
  <canvas id="confetti"></canvas>
  <form action="{{ url_for('login') }}">
    <button class="logout">Logout</button>
  </form>
  <script>
    const canvas = document.getElementById("confetti");
    const ctx = canvas.getContext("2d");
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    const confetti = [];
    const colors = ["#00f0ff", "#ff00c8", "#f9ff00", "#00ff88", "#ff5733"];
    class Particle {
      constructor(x, y, color) {
        this.x = x;
        this.y = y;
        this.size = Math.random() * 8 + 4;
        this.color = color;
        this.speedY = Math.random() * 3 + 2;
        this.speedX = Math.random() * 2 - 1;
      }
      update() {
        this.y += this.speedY;
        this.x += this.speedX;
        if (this.y > canvas.height) this.y = 0;
      }
      draw() {
        ctx.fillStyle = this.color;
        ctx.fillRect(this.x, this.y, this.size, this.size);
      }
    }
    function init() {
      for (let i = 0; i < 150; i++) {
        let x = Math.random() * canvas.width;
        let y = Math.random() * canvas.height;
        let color = colors[Math.floor(Math.random() * colors.length)];
        confetti.push(new Particle(x, y, color));
      }
    }
    function animate() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      confetti.forEach((p) => { p.update(); p.draw(); });
      requestAnimationFrame(animate);
    }
    init();
    animate();
    window.addEventListener("resize", () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    });
  </script>
</body>
</html>
"""

# ---------------- ROUTES ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username == USER and password == PASS:
            return redirect(url_for("welcome", user=username))
        else:
            return render_template_string(login_html, error="Invalid username or password")
    return render_template_string(login_html)

@app.route("/welcome/<user>")
def welcome(user):
    return render_template_string(welcome_html, user=user)

if __name__ == "__main__":
    app.run(debug=True)
